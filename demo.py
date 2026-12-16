"""PowerShell peer demonstrations in an isolated Git repository."""

import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import main

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tests"))
from test_cli import completed, local_api

TOPICS = {
    "1-1": "커밋 제목", "1-2": "PR 제목과 본문", "1-3": "API 키 누락",
    "1-4": "변경 없음", "1-5": "PR 필수 불릿", "1-6": "출력 토큰 상한 비교",
    "1-7": "제목 길이 제한", "2-4": "인증 실패와 사용 한도", "4-2": "민감정보 마스킹",
}
DRAFT = {
    "summary": ["README에 테스트 실행 명령 추가"],
    "commit_title": "README에 테스트 실행 명령 추가",
    "pr_title": "README에서 테스트 절차 안내",
    "why": ["동료가 테스트 명령을 바로 찾도록 돕습니다."],
    "what": ["README에 unittest 실행 예시를 추가했습니다."],
    "how_to_test": ["README의 명령이 tests 디렉터리를 지정하는지 확인합니다."],
}


def run_cli(args, response=None, status=200, expected=0):
    """Run the real CLI entry point with a loopback-only HTTP endpoint."""
    print("\n> main.py", *args, "  [로컬 시연]")
    output = io.StringIO()
    with local_api(response or {}, status) as requests:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = main.main(args)
    log = output.getvalue()
    if "--preview" in args:
        payload = json.loads(log.split("--- 요청 입력 미리보기 ---\n")[1].rsplit("\n[INFO]", 1)[0])
        context = json.loads(payload["messages"][0]["content"])
        patch = context["files"][0]["patches"][-1]["text"]
        print(patch)
        print("제외 파일 수", context["excluded_files"])
        masked = "--safe-mode" in args
        expected_contact = "[EMAIL]" if masked else "reviewer@example.invalid"
        expected_phone = "[PHONE]" if masked else "010-1234-5678"
        if (expected_contact not in patch or expected_phone not in patch or
                "[REDACTED]" not in patch or "EXAMPLE_VALUE" in log or context["excluded_files"] != 1):
            raise RuntimeError("마스킹 또는 경로 제외 확인 실패")
    else:
        print(log.rstrip())
    print(f"[시연] 종료 코드 {code} (예상 {expected}) | 로컬 HTTP {len(requests)}회 | 외부 AI 0회")
    if code != expected or len(requests) != int(response is not None):
        raise RuntimeError("예상한 종료 코드 또는 요청 횟수와 다릅니다.")
    return log, requests


def show(topic):
    print(f"\n=== {topic}  {TOPICS[topic]} ===")
    os.environ["AI_API_KEY"] = "offline-fixture"
    if topic == "1-4":
        run_cli(["commit"])
        return
    Path("README.md").write_text("# 테스트\npython -m unittest discover -s tests\n", encoding="utf-8")
    subprocess.run(["git", "add", "--", "README.md"], check=True)
    if topic in ("1-1", "1-2"):
        command = "commit" if topic == "1-1" else "pr"
        fields = ("summary", "commit_title") if command == "commit" else (
            "summary", "pr_title", "why", "what", "how_to_test")
        run_cli([command], completed({key: DRAFT[key] for key in fields}))
    elif topic == "1-3":
        os.environ.pop("AI_API_KEY")
        run_cli(["commit"], expected=1)
    elif topic == "1-5":
        print("정상 응답과 Why가 빈 응답을 순서대로 검사합니다.")
        run_cli(["pr"], completed(DRAFT))
        run_cli(["pr"], completed(dict(DRAFT, why=[" ", "-"])), expected=1)
    elif topic == "1-6":
        print("고정 모의 응답으로 한도 도달과 정상 완료를 재현합니다. 실제 모델 길이 측정은 -Live를 사용하세요.")
        for budget in (64, 800):
            response = {"stop_reason": "max_tokens"} if budget == 64 else completed(DRAFT)
            _, requests = run_cli(["pr", "-temperature", "0.2", "-max-tokens", str(budget)],
                                  response, expected=int(budget == 64))
            body = requests[0][3]
            print(f"서버 수신값  temperature={body['temperature']}  max_tokens={body['max_tokens']}")
    elif topic == "1-7":
        print("입력 제목은 각각 100자입니다. 접두사와 말줄임표를 포함해 계산합니다.")
        data = dict(DRAFT, commit_title="가" * 100, pr_title="나" * 100, change_type="docs")
        log, _ = run_cli(["all", "--convention", "conventional"], completed(data))
        for label, limit in (("Commit Message", 72), ("PR Title", 80)):
            length = len(log.split(f"--- {label} ---\n")[1].splitlines()[0])
            print(f"{label}  {length}자 / 최대 {limit}자")
            if length != limit:
                raise RuntimeError("제목 길이 확인 실패")
    elif topic == "2-4":
        for status in (401, 429):
            run_cli(["pr"], {"error": {"message": "fixture"}}, status, expected=1)
    elif topic == "4-2":
        Path(".env.example").write_text("DUMMY_PATH_MARKER\n", encoding="utf-8")
        Path("README.md").write_text("reviewer@example.invalid\n010-1234-5678\npassword = EXAMPLE_VALUE\n",
                                     encoding="utf-8")
        for mode in ("--safe-mode", "--no-safe-mode"):
            run_cli(["all", "--preview", mode])


def live(topic):
    if not os.environ.get("AI_API_KEY", "").strip():
        raise SystemExit("실시간 생성에는 AI_API_KEY가 필요합니다.")
    Path("README.md").write_text("# 테스트\npython -m unittest discover -s tests\n", encoding="utf-8")
    command = {"1-1": "commit", "1-2": "pr", "1-6": "pr", "all": "all"}[topic]
    budgets = (64, 800) if topic == "1-6" else (800,)
    print(f"Codyssey 실제 생성 | 최대 {len(budgets)}회 | 임시 README 한 개만 사용")
    for budget in budgets:
        args = [command, "--scope", "all", "--max-tokens", str(budget),
                "--context", "동료가 테스트 명령을 찾기 쉽게 문서에 추가함"]
        print("> main.py", *args)
        result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "main.py"), *args],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        print(result.stdout.rstrip())
        code = result.returncode
        print("종료 코드", code)
        if code and budget == 64 and "응답이 출력 한도에서 끊겼습니다" in result.stdout:
            continue
        if code:
            return code
    return 0


def start():
    parser = argparse.ArgumentParser(description="동료평가 시연")
    parser.add_argument("topic", nargs="?", default="all", choices=["all", *TOPICS])
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--pause", action="store_true")
    args = parser.parse_args()
    if args.live and args.topic not in ("all", "1-1", "1-2", "1-6"):
        parser.error("실시간 생성은 all, 1-1, 1-2, 1-6에서 지원합니다.")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY"):
        os.environ.pop(name, None)
    if not args.live:
        os.environ.pop("AI_API_KEY", None)
        os.environ["NO_PROXY"] = "127.0.0.1,localhost"
        print("오프라인 시연 | 실제 Git과 CLI 실행 | 모델 응답은 로컬 예시 | 외부 AI 요청 0회")
    topics = list(TOPICS) if args.topic == "all" and not args.live else [args.topic]
    original = Path.cwd()
    for index, topic in enumerate(topics):
        if index and args.pause:
            input("\nEnter를 누르면 다음 문항으로 이동합니다.")
        with tempfile.TemporaryDirectory(prefix="gitgen-demo-") as folder:
            try:
                os.chdir(folder)
                git_env = os.environ.copy()
                git_env.pop("AI_API_KEY", None)
                subprocess.run(["git", "init", "-q", "--initial-branch=main"], check=True, env=git_env)
                if args.live:
                    return live(topic)
                show(topic)
            finally:
                os.chdir(original)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    raise SystemExit(start())
