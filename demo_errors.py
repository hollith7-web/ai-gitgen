"""Exercise CLI failures against temporary Git state and a loopback HTTP server."""

import io
import json
import os
import sys
import threading
import time
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

import ai_api
import main


class ErrorServer(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        server = self.server
        server.received += 1
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        key = self.headers.get("x-api-key")
        if key != "demo-valid":
            self.reply(401, "등록된 테스트 키와 불일치")
        elif data["model"] == "unknown-model":
            self.reply(404, "요청한 모델 ID가 서버 목록에 없음")
        elif data["model"] == "restricted-model":
            self.reply(403, "키 인증 성공, 해당 모델 사용 권한 없음")
        elif server.mode == "quota" and server.used >= server.limit:
            self.reply(429, f"인증 성공, 사용 {server.used}회 / 허용 {server.limit}회")
        elif server.mode == "unavailable":
            self.reply(503, "서비스 점검 상태")
        elif server.mode == "slow":
            server.observation = "요청 수신 후 1초 동안 응답 보류"
            time.sleep(1)
            self.close_connection = True
        elif server.mode == "broken":
            self.reply(200, "text 블록에 닫는 괄호가 빠진 JSON 전송",
                       {"stop_reason": "end_turn", "content": [{"type": "text", "text": "{"}]})
        elif server.mode == "cutoff":
            self.reply(200, "stop_reason=max_tokens 반환", {"stop_reason": "max_tokens"})
        else:
            self.reply(400, "시연 조건 불일치")

    def reply(self, status, reason, payload=None):
        self.server.observation = f"{reason} → HTTP {status}"
        body = json.dumps(payload or {"error": {"message": reason}}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def demonstrate_errors(pause):
    print("임시 저장소와 PC 내부 HTTP 서버 사용 | 테스트 키만 사용 | 외부 API 0회")
    print("각 사례에서 CLI가 실제로 거부한 이유, 요청 횟수, 종료 코드를 확인합니다.")
    with HTTPServer(("127.0.0.1", 0), ErrorServer) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/v1/messages"
            with patch.object(ai_api, "API_URL", url), patch.dict(os.environ, {"no_proxy": "*"}):
                run_cases(server, pause)
        finally:
            server.shutdown()
            thread.join()


def run_cases(server, pause):
    number = 0
    received = 0
    stages = {
        1: "옵션 검사 | 값의 자료형과 허용 범위를 확인합니다.",
        5: "실행 환경 | Git 위치와 키를 전송 전에 검사합니다.",
        8: "HTTP 오류 | 서버가 요청을 받고 거절한 이유를 비교합니다.",
        13: "응답 처리 | HTTP 200이어도 초안이 완성됐는지 확인합니다.",
        15: "시간 초과 | 서버가 요청을 받았지만 클라이언트가 먼저 대기를 끝냅니다.",
    }

    def check(cause, options, message, remedy, *, key="demo-valid", mode="", exit_code=1):
        nonlocal number, received
        if pause and number:
            input("\nEnter를 누르면 다음 오류 사례로 이동합니다.")
        number += 1
        if number in stages:
            print(f"\n▶ {stages[number]}")
        print(f"\n[{number:02}] {cause}")
        args = ["pr", *options]
        print("실행 조건  main.py", *args)
        server.mode = mode
        server.received = 0
        server.observation = "요청 수신 전 종료"
        stream = io.StringIO()
        timeout = 0.3 if mode == "slow" else ai_api.TIMEOUT
        with patch.dict(os.environ, {"AI_API_KEY": key}), patch.object(ai_api, "TIMEOUT", timeout), \
                patch.object(sys, "argv", ["main.py", *args]), redirect_stdout(stream), redirect_stderr(stream):
            try:
                code = main.main(args)
            except SystemExit as error:
                code = error.code
        log = stream.getvalue()
        print("서버 관찰 ", server.observation)
        print("CLI 출력 ", log.splitlines()[-1] if code == 2 else
              next((line for line in log.splitlines() if line.startswith("[ERROR]")), log.strip()))
        print(f"결과       종료 코드 {code} | 로컬 서버 수신 {server.received}회")
        if code != exit_code or message not in log or server.received != int(bool(mode)):
            raise RuntimeError(f"{number}번 오류 처리 검증 실패")
        received += server.received
        print("해결 방법 ", remedy)

    check("온도 범위 초과 · 허용 0~1에 1.2 입력", ["--temperature", "1.2"],
          "0~1", "예: --temperature 0.2", exit_code=2)
    check("토큰 상한에 정수 대신 문자열 입력", ["--max-tokens", "abc"],
          "abc", "예: --max-tokens 800", exit_code=2)
    check("토큰 상한이 최소 16보다 작은 8", ["--max-tokens", "8"],
          "16~4096", "16~4096 사이 정수를 선택합니다.", exit_code=2)
    check("안전 모드 파일 한도 10개 초과", ["--max-files", "11"],
          "1~10", "검토할 파일을 좁히고 --max-files 10 이하로 설정합니다.", exit_code=2)
    root = Path.cwd()
    (root / "nested").mkdir(exist_ok=True)
    try:
        os.chdir(root / "nested")
        check("Git 루트 아래 nested 폴더에서 실행", [], "루트 디렉터리",
              "저장소 최상위 폴더로 이동합니다.")
    finally:
        os.chdir(root)
    check("변경 파일은 있지만 키를 비워 둠", [], "환경변수가 설정되지",
          "현재 터미널에서 AI_API_KEY를 설정합니다.", key="")
    check("키 중간에 공백 삽입", [], "공백이나", "키의 복사 범위를 확인합니다.", key="demo invalid")
    check("형식은 맞지만 서버에 등록되지 않은 테스트 키 전송", [], "HTTP 401",
          "발급된 키가 유효한지 확인합니다.", key="demo-wrong", mode="auth")
    check("유효한 테스트 키로 권한이 없는 모델 요청", ["--model", "restricted-model"], "HTTP 403",
          "키의 모델 접근 권한을 확인합니다.", mode="permission")
    check("서버 목록에 없는 모델 이름 입력", ["--model", "unknown-model"], "HTTP 404",
          "콘솔의 모델 ID와 요청 경로를 확인합니다.", mode="model")
    server.used = server.limit = 1
    check("테스트 서버 한도를 1회로 정하고 이미 1회 사용한 상태에서 요청", [], "HTTP 429",
          "남은 사용량과 요청 빈도 제한을 확인한 뒤 재시도합니다.", mode="quota")
    check("테스트 서버를 점검 상태로 설정", [], "HTTP 503",
          "서비스 복구 후 다시 실행합니다.", mode="unavailable")
    check("HTTP는 성공했지만 초안 JSON이 불완전함", [], "구조화된 JSON",
          "응답 본문의 JSON 형식과 필수 필드를 확인합니다.", mode="broken")
    check("서버가 출력 상한 도달을 보고하도록 설정", ["--max-tokens", "64"], "출력 한도",
          "상한을 늘립니다. 실제 Sonnet 비교는 1-6에서 확인합니다.", mode="cutoff")
    check("시연용 대기 한도를 0.3초로 줄이고 서버 응답을 1초 지연", [], "시간이 초과",
          "서버 상태와 네트워크를 확인합니다. 실제 CLI 기본 대기 설정은 45초입니다.", mode="slow")
    print(f"\n[집계] 전송 전 종료 {number - received}건 | 로컬 HTTP 요청 {received}회")
    print(f"[검증 완료] 오류 사례 {number}개에서 오류 원인·종료 코드·수신 횟수 일치 | 외부 API 0회")
