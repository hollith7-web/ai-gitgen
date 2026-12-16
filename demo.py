"""Peer demo using real Codyssey drafts in an isolated Git repository."""

import argparse
import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.error import HTTPError

from ai_api import response_error
from draft import DraftError, bullets, title

ROOT = Path(__file__).resolve().parent
TOPICS = {
    "1-1": "커밋 제목", "1-2": "PR 제목과 본문", "1-3": "API 키 누락",
    "1-4": "변경 없음", "1-5": "PR 필수 불릿", "1-6": "출력 토큰 상한 비교",
    "1-7": "제목 길이 제한", "2-4": "인증 실패와 사용 한도", "4-2": "민감정보 마스킹",
}
GENERATE = {"1-1": "commit", "1-2": "pr", "1-5": "pr", "1-6": "pr", "1-7": "all"}


def run_cli(args, key="", *, expected=0, allow_limit=False):
    env = os.environ.copy()
    if key:
        env["AI_API_KEY"] = key
    print("> main.py", *args)
    result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "main.py"), *args],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", env=env)
    if "--preview" not in args or result.returncode:
        print(result.stdout.rstrip())
    print(f"[시연] CLI 종료 코드 {result.returncode}")
    if allow_limit and result.returncode == 1 and "응답이 출력 한도에서 끊겼습니다" in result.stdout:
        return result.stdout
    if result.returncode != expected:
        raise SystemExit(result.returncode or 1)
    return result.stdout


def generate(command, budget, key):
    print(f"[실제 요청] Codyssey · claude-sonnet-4 · temperature 0.2 · max_tokens {budget}")
    return run_cli([command, "--model", "claude-sonnet-4", "--temperature", "0.2",
                    "--max-tokens", str(budget), "--scope", "staged",
                    "--context", "동료가 테스트 명령을 찾기 쉽게 README에 추가함"],
                   key, allow_limit=budget == 64)


def show_topic(topic, command, key, draft):
    print(f"\n=== {topic}  {TOPICS[topic]} ===")
    if topic in GENERATE:
        if draft is None:
            draft = generate(command, 800, key)
        else:
            print("[같은 실행에서 받은 Sonnet 응답 재사용 · 추가 요청 0회]")
        if topic == "1-2" and command == "all":
            print("--- PR Title ---" + draft.split("--- PR Title ---", 1)[1].split("[INFO]")[0])
        if topic == "1-5":
            for heading in ("Why", "What", "How to Test"):
                section = draft.split(f"## {heading}\n", 1)[1].split("\n\n", 1)[0]
                count = sum(line.startswith("- ") for line in section.splitlines())
                print(f"{heading} 불릿 {count}개")
            invalid_why = [" ", "-"]
            print(f"[검증용 입력] Why = {json.dumps(invalid_why)}")
            try:
                bullets(invalid_why, "Why", "", True)
            except DraftError as exc:
                print(f"[검증 거부] {type(exc).__name__}: {exc}")
            else:
                raise RuntimeError("빈 Why 검증 실패")
        elif topic == "1-6":
            print("800 토큰 요청 결과를 기준으로 같은 입력의 상한만 64로 변경합니다.")
            print(draft.split("--- PR Title ---", 1)[1].split("[INFO]")[0])
            generate(command, 64, key)
        elif topic == "1-7":
            for label, limit in (("Commit Message", 72), ("PR Title", 80)):
                value = draft.split(f"--- {label} ---\n", 1)[1].splitlines()[0]
                print(f"{label}  {value}  ({len(value)}/{limit}자)")
                boundary = title("가" * 100, limit, "docs: ", "", True)
                print(f"[별도 경계 검사] 100자 입력 → {len(boundary)}자")
    elif topic == "1-3":
        run_cli(["commit"], expected=1)
    elif topic == "1-4":
        run_cli(["commit"])
    elif topic == "2-4":
        print("[오류 처리 함수 검사] 상태 코드만 입력 · 외부 요청 0회")
        for status in (401, 429):
            print(f"HTTP {status}", response_error(HTTPError("", status, "", {}, None)))
    elif topic == "4-2":
        Path(".env.example").write_text("DUMMY_PATH_MARKER\n", encoding="utf-8")
        Path("README.md").write_text("reviewer@example.invalid\n010-1234-5678\npassword = EXAMPLE_VALUE\n",
                                     encoding="utf-8")
        for mode in ("--safe-mode", "--no-safe-mode"):
            log = run_cli(["all", "--preview", mode])
            payload = json.loads(log.split("--- 요청 입력 미리보기 ---\n")[1].rsplit("\n[INFO]", 1)[0])
            context = json.loads(payload["messages"][0]["content"])
            patch = context["files"][0]["patches"][-1]["text"]
            print(patch)
            print("제외 파일 수", context["excluded_files"])
            masked = mode == "--safe-mode"
            if (("[EMAIL]" if masked else "reviewer@example.invalid") not in patch or
                    ("[PHONE]" if masked else "010-1234-5678") not in patch or
                    "[REDACTED]" not in patch or "EXAMPLE_VALUE" in log or context["excluded_files"] != 1):
                raise RuntimeError("마스킹 또는 경로 제외 확인 실패")
    return draft


def start():
    parser = argparse.ArgumentParser(description="동료평가 시연 · 생성 문항은 Codyssey 실제 호출")
    parser.add_argument("topic", nargs="?", default="all", choices=["all", *TOPICS])
    parser.add_argument("--live", action="store_true", help="기존 단일 생성 명령과 호환")
    parser.add_argument("--pause", action="store_true")
    args = parser.parse_args()
    topics = list(TOPICS) if args.topic == "all" else [args.topic]
    if args.live and args.topic == "all":
        topics = ["1-1"]
    command = GENERATE.get(args.topic, "all")
    key = os.environ.pop("AI_API_KEY", "").strip()
    if any(topic in GENERATE for topic in topics):
        print(f"실제 Sonnet 4 생성 · 최대 {1 + int('1-6' in topics)}회 · 임시 README만 전송")
        if not key and sys.stdin.isatty():
            key = getpass.getpass("Codyssey API Key (입력 숨김): ").strip()
        if not key:
            raise SystemExit("AI_API_KEY를 설정한 뒤 다시 실행하세요.")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY"):
        os.environ.pop(name, None)
    original = Path.cwd()
    draft = None
    for index, topic in enumerate(topics):
        if index and args.pause:
            input("\nEnter를 누르면 다음 문항으로 이동합니다.")
        with tempfile.TemporaryDirectory(prefix="gitgen-demo-") as folder:
            try:
                os.chdir(folder)
                subprocess.run(["git", "init", "-q", "--initial-branch=main"], check=True)
                if topic != "1-4":
                    Path("README.md").write_text("# 테스트\npython -m unittest discover -s tests\n", encoding="utf-8")
                    subprocess.run(["git", "add", "--", "README.md"], check=True)
                draft = show_topic(topic, command, key, draft)
            finally:
                os.chdir(original)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    raise SystemExit(start())
