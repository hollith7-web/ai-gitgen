"""Generate Git commit messages and pull request drafts from pending changes."""

import argparse
import json
import os
import sys

from ai_api import APIError, request_draft, request_payload
from draft import DraftError, instructions, output_schema, render
from git_changes import GitError, build_context, excluded_path, read_status, sanitize


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Git 변경 사항을 바탕으로 커밋 메시지와 PR 초안을 만듭니다.")
    cli.add_argument("command", choices=("commit", "pr", "all"), help="생성할 초안, all은 두 초안을 한 번에 생성")
    cli.add_argument("-model", "--model", default="claude-sonnet-4", help="Codyssey 모델 ID (기본: claude-sonnet-4)")
    cli.add_argument("-temperature", "--temperature", type=float, default=0.2, help="샘플링 온도 0~1 (기본: 0.2)")
    cli.add_argument("-max-tokens", "--max-tokens", type=int, default=800, help="출력 토큰 상한 (기본: 800)")
    cli.add_argument("--scope", choices=("all", "staged"), default="all", help="변경 범위 (기본: all)")
    cli.add_argument("--context", default="", help="변경 이유, 요구사항, 실제 실행한 테스트를 1,200자 이내로 전달")
    cli.add_argument("--language", choices=("ko", "en"), default="ko", help="초안 언어 (기본: ko)")
    cli.add_argument("--convention", choices=("plain", "conventional"), default="plain", help="제목 형식 (기본: plain)")
    cli.add_argument("-safe-mode", "--safe-mode", action=argparse.BooleanOptionalAction, default=True,
                     help="이메일·전화 마스킹과 더 작은 전송 한도 사용 (기본: 켬)")
    cli.add_argument("--max-files", type=int, help="파일 수 상한 (안전 모드 10, 해제 시 25)")
    cli.add_argument("--max-lines", type=int, help="diff 전체 줄 수 상한 (안전 모드 200, 해제 시 600)")
    cli.add_argument("--preview", action="store_true", help="API를 호출하지 않고 실제 전송할 입력을 표시")
    return cli


def main(argv: list[str] | None = None) -> int:
    cli = parser()
    args = cli.parse_args(argv)
    files_limit, lines_limit = (10, 200) if args.safe_mode else (25, 600)
    max_files = files_limit if args.max_files is None else args.max_files
    max_lines = lines_limit if args.max_lines is None else args.max_lines
    if not 0 <= args.temperature <= 1:
        cli.error("--temperature는 0~1 사이여야 합니다.")
    if not 16 <= args.max_tokens <= 4096:
        cli.error("--max-tokens는 16~4096 사이여야 합니다.")
    if not 1 <= max_files <= files_limit or not 1 <= max_lines <= lines_limit:
        cli.error(f"현재 모드에서 --max-files는 1~{files_limit}, --max-lines는 1~{lines_limit} 사이여야 합니다.")
    if len(args.context) > 1200 or not args.model.strip():
        cli.error("--context는 최대 1,200자이고 --model은 비워 둘 수 없습니다.")

    api_key = os.environ.get("AI_API_KEY", "").strip()
    attempts = 0
    try:
        branch, changes = read_status()
        selected = changes if args.scope == "all" else [change for change in changes if change.staged]
        print(f"[INFO] 현재 브랜치: {sanitize(branch, api_key, args.safe_mode)}")
        print(f"[INFO] Git status 수집 완료: {len(changes)}개 변경, {len(selected)}개 선택 ({args.scope})")
        if not selected:
            print("[INFO] 선택한 범위에 변경 사항이 없습니다.")
            return 0
        for change in selected[:max_files]:
            path = "[전송 제외 경로]" if excluded_path(change.path) else sanitize(change.path, api_key, args.safe_mode)
            print(f"       {change.code} {path!r}")
        if len(selected) > max_files:
            print(f"       … 외 {len(selected) - max_files}개")
        context = build_context(branch, selected, args.scope, args.context, api_key,
                                args.safe_mode, max_files, max_lines)
        safe_mode = "ON" if args.safe_mode else "OFF"
        clipped = ", diff 일부 생략" if context.clipped_diff else ""
        print(f"[INFO] Git diff 수집 완료: 전송 대상 {len(context.data['files'])}개, diff {context.diff_lines}줄 "
              f"(안전 모드 {safe_mode}, 민감 경로/내용 제외 {context.excluded_files}개, "
              f"파일 한도 초과 {context.omitted_files}개{clipped})")
        if not context.data["files"]:
            print("[INFO] 전송할 수 있는 변경 파일이 없습니다.")
            return 0

        schema = output_schema(args.command, args.convention)
        prompt = instructions(args.command, args.convention, args.language, schema)
        payload = request_payload(model=args.model, temperature=args.temperature, max_tokens=args.max_tokens,
                                  instructions=prompt, context=context.data, schema=schema)
        if args.preview:
            print("\n--- 요청 입력 미리보기 ---")
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0
        if not api_key:
            raise APIError("AI_API_KEY 환경변수가 설정되지 않았습니다. 설정 방법은 README.md를 확인하세요.")
        if not api_key.isascii() or any(not 33 <= ord(char) <= 126 for char in api_key):
            raise APIError("AI_API_KEY에 공백이나 허용되지 않는 문자가 있습니다.")

        print("[INFO] Codyssey Anthropic Messages API 요청 중…", flush=True)
        attempts = 1
        response = request_draft(api_key, payload)
        result, long_commit = render(response, args.command, args.convention, api_key, args.safe_mode)
        print("[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.")
        if long_commit:
            print("[INFO] 커밋 제목이 권장 길이 50자를 넘습니다. 최대 길이는 72자입니다.")
        print("\n" + result)
        return 0
    except (GitError, APIError, DraftError, OSError) as exc:
        message = "Git 변경 파일에 접근할 수 없습니다." if isinstance(exc, OSError) else str(exc)
        print(f"[ERROR] {message}", file=sys.stderr, flush=True)
        return 1
    finally:
        print(f"[INFO] AI API 요청 시도: {attempts}회", flush=True)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace", line_buffering=True)
    raise SystemExit(main())
