import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import URLError
from unittest.mock import patch

import ai_api
import main
from draft import DraftError, render


@contextlib.contextmanager
def local_api(response: dict, status: int = 200):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((self.path, self.headers["x-api-key"], self.headers["anthropic-version"], data))
            body = json.dumps(response, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        try:
            address = f"http://127.0.0.1:{server.server_port}/v1/messages"
            with patch.object(ai_api, "API_URL", address):
                yield requests
        finally:
            server.shutdown()
            thread.join()


def completed(data: dict) -> dict:
    return {
        "stop_reason": "end_turn",
        "content": [{"type": "text", "text": json.dumps(data)}],
    }


class CLITest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("config", "user.name", "Gitgen Test")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=Path.cwd(), capture_output=True)
        if result.returncode:
            self.fail(f"git {args[0]}: {result.stderr.decode('utf-8', errors='replace')}")
        return result.stdout.decode("utf-8")

    def run_cli(self, *args: str, key: str = "") -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        previous_key = os.environ.get("AI_API_KEY")
        os.environ["AI_API_KEY"] = key
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = main.main(list(args))
        finally:
            if previous_key is None:
                os.environ.pop("AI_API_KEY", None)
            else:
                os.environ["AI_API_KEY"] = previous_key
        return code, stdout.getvalue(), stderr.getvalue()

    def preview(self, *args):
        code, out, err = self.run_cli("all", "--preview", *args)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("AI API 요청 시도: 0회", out)
        payload = json.loads(out.split("--- 요청 입력 미리보기 ---\n", 1)[1].rsplit("\n[INFO]", 1)[0])
        return json.loads(payload["messages"][0]["content"])

    def test_clean_repository_skips_api_without_a_key(self):
        with patch.object(main, "request_draft", side_effect=AssertionError("unexpected request")):
            code, out, err = self.run_cli("commit")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("변경 사항이 없습니다", out)
        self.assertIn("AI API 요청 시도: 0회", out)

    def test_subdirectory_is_rejected(self):
        Path("nested").mkdir()
        os.chdir("nested")
        code, out, err = self.run_cli("pr", "--preview")
        self.assertEqual(code, 1)
        self.assertIn("루트 디렉터리", err)
        self.assertIn("AI API 요청 시도: 0회", out)

    def test_non_repository_is_rejected(self):
        os.chdir("..")
        with tempfile.TemporaryDirectory() as independent:
            previous = Path.cwd()
            os.chdir(independent)
            try:
                code, _, err = self.run_cli("pr", "--preview")
            finally:
                os.chdir(previous)
        self.assertEqual(code, 1)
        self.assertIn("Git 작업 트리", err)

    def test_scopes_include_new_repository_and_non_ascii_filename(self):
        staged = Path("설정 [test].txt")
        staged.write_text("indexed value\n", encoding="utf-8")
        self.git("add", "--", "설정 [test].txt")
        staged.write_text("worktree value\n", encoding="utf-8")
        Path("new.txt").write_text("untracked value\n", encoding="utf-8")
        before = self.git("status", "--porcelain=v1")
        files = self.preview()["files"]
        self.assertEqual([patch["kind"] for patch in files[0]["patches"]], ["staged", "unstaged"])
        self.assertIn("+worktree value", files[0]["patches"][1]["text"])
        self.assertEqual(files[1]["patches"][0]["kind"], "untracked")
        self.assertIn("+untracked value", files[1]["patches"][0]["text"])
        files = self.preview("--scope", "staged")["files"]
        self.assertEqual([entry["path"] for entry in files], ["설정 [test].txt"])
        self.assertIn("+indexed value", files[0]["patches"][0]["text"])
        self.assertNotIn("worktree value", json.dumps(files))
        self.assertEqual(self.git("status", "--porcelain=v1"), before)

    def test_staged_payload_describes_only_the_index(self):
        path = Path("indexed.txt")
        path.write_text("selected\n", encoding="utf-8")
        self.git("add", "indexed.txt")
        path.unlink()
        self.assertEqual(self.preview()["files"][0]["status"], "AD")
        entry = self.preview("--scope", "staged")["files"][0]
        self.assertEqual(entry["status"], "A ")
        self.assertEqual([patch["kind"] for patch in entry["patches"]], ["staged"])

    def test_staged_scope_skips_unresolved_merge(self):
        path = Path("shared.txt")
        path.write_text("base\n", encoding="utf-8")
        self.git("add", "shared.txt")
        self.git("commit", "-qm", "base")
        self.git("checkout", "-qb", "side")
        path.write_text("side\n", encoding="utf-8")
        self.git("commit", "-qam", "side")
        self.git("checkout", "-q", "main")
        path.write_text("main\n", encoding="utf-8")
        self.git("commit", "-qam", "main")
        result = subprocess.run(["git", "merge", "side"], capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.preview()["files"][0]["status"], "UU")
        code, out, err = self.run_cli("commit", "--scope", "staged")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("0개 선택", out)
        self.assertIn("AI API 요청 시도: 0회", out)

    def test_content_exclusion_preserves_slot_for_next_file(self):
        Path("a.txt").write_text("-----BEGIN PRIVATE KEY-----\nfixture only\n", encoding="utf-8")
        Path("b.txt").write_text("review this change\n", encoding="utf-8")
        Path("c.txt").write_text("over the limit\n", encoding="utf-8")
        data = self.preview("--max-files", "1")
        self.assertEqual([entry["path"] for entry in data["files"]], ["b.txt"])
        self.assertEqual((data["excluded_files"], data["omitted_files"]), (1, 1))

    def test_quoted_credentials_are_masked_through_escaped_delimiters(self):
        Path("sample.json").write_text(json.dumps({"password": 'example"private-tail'}), encoding="utf-8")
        for mode in ("--safe-mode", "--no-safe-mode"):
            with self.subTest(mode=mode):
                text = self.preview(mode)["files"][0]["patches"][0]["text"]
                self.assertIn("[REDACTED]", text)
                self.assertNotIn("private-tail", text)

    def test_staged_deletion_and_new_binary(self):
        Path("gone.txt").write_text("removed\n", encoding="utf-8")
        self.git("add", "gone.txt")
        self.git("commit", "-qm", "Initial fixture")
        self.git("rm", "-q", "gone.txt")
        Path("sample.bin").write_bytes(b"\x00\x01\x02")
        entries = self.preview()["files"]
        self.assertIn("-removed", entries[0]["patches"][0]["text"])
        self.assertIn("Binary files", entries[1]["patches"][0]["text"])

    def test_safety_modes_and_limits(self):
        Path(".env.local").write_text("FIXTURE_ONLY_FILE_CONTENT", encoding="utf-8")
        Path("a.txt").write_text(
            "contact: reviewer@example.invalid\nphone: 010-1234-5678\npassword = EXAMPLE_VALUE\n"
            "postgresql://example:demo_value@db.invalid\n" + "line\n" * 630,
            encoding="utf-8",
        )
        Path("b.txt").write_text("content\n", encoding="utf-8")
        for mode, limit in (("--safe-mode", 200), ("--no-safe-mode", 600)):
            data = self.preview(mode, "--max-files", "1")
            text = data["files"][0]["patches"][0]["text"]
            self.assertEqual(len(text.splitlines()), limit)
            self.assertEqual((data["excluded_files"], data["omitted_files"], data["diff_truncated"]), (1, 1, True))
            self.assertNotIn(".env.local", json.dumps(data))
            self.assertNotIn("EXAMPLE_VALUE", text)
            self.assertNotIn("demo_value", text)
            self.assertIn("[REDACTED]", text)
            if mode == "--safe-mode":
                self.assertIn("contact: [EMAIL]", text)
                self.assertIn("phone: [PHONE]", text)
            else:
                self.assertIn("reviewer@example.invalid", text)
                self.assertIn("010-1234-5678", text)

    def test_all_sensitive_paths_skip_api(self):
        Path(".env.test").write_text("deliberately fake credential\n", encoding="utf-8")
        with patch.object(main, "request_draft", side_effect=AssertionError("unexpected request")):
            code, out, err = self.run_cli("all")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("전송할 수 있는 변경 파일이 없습니다", out)
        self.assertNotIn(".env.test", out)

    def test_missing_api_key_does_not_send_request(self):
        Path("new.txt").write_text("new content", encoding="utf-8")
        with patch.object(main, "request_draft", side_effect=AssertionError("unexpected request")):
            code, out, err = self.run_cli("commit")
        self.assertEqual(code, 1)
        self.assertIn("AI_API_KEY 환경변수가 설정되지 않았습니다", err)
        self.assertIn("AI API 요청 시도: 0회", out)

    def test_real_http_serialization_and_all_output_with_one_local_request(self):
        Path("README.md").write_text("review checklist\nnot for output: local-fixture-auth\n", encoding="utf-8")
        model_data = {"summary": ["검수 체크리스트를 정리함"], "commit_title": "검수 절차 정리",
                      "pr_title": "검수 절차 안내", "why": ["검수 과정을 빠르게 찾기 위해"],
                      "what": ["체크리스트 문구를 추가함"], "how_to_test": ["README를 열어 항목을 확인"],
                      "change_type": "docs"}
        with local_api(completed(model_data)) as requests:
            code, out, err = self.run_cli("all", "-model", "fixture-model", "-temperature", "0.3", "-max-tokens",
                                          "500", "--convention", "conventional", "--context", "검수 과정 찾기",
                                          key="local-fixture-auth")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(len(requests), 1)
        path, key, version, payload = requests[0]
        self.assertEqual((path, key, version), ("/v1/messages", "local-fixture-auth", "2023-06-01"))
        self.assertEqual((payload["model"], payload["temperature"], payload["max_tokens"]), ("fixture-model", 0.3, 500))
        self.assertIn("JSON schema:", payload["system"])
        self.assertEqual([message["role"] for message in payload["messages"]], ["user"])
        self.assertEqual(json.loads(payload["messages"][0]["content"])["background"], "검수 과정 찾기")
        self.assertNotIn("local-fixture-auth", payload["messages"][0]["content"])
        self.assertIn("AI API 요청 시도: 1회", out)
        self.assertIn("--- Commit Message ---\ndocs: 검수 절차 정리", out)
        self.assertIn("--- PR Title ---\ndocs: 검수 절차 안내", out)
        for section in ("Why", "What", "How to Test"):
            self.assertIn(f"## {section}\n- ", out)

    def test_commit_and_pr_each_perform_one_request(self):
        Path("README.md").write_text("review checklist\n", encoding="utf-8")
        commit_data = {"summary": ["Add a checklist"], "commit_title": "docs: Add review checklist"}
        pr_data = {"summary": ["Add a checklist"], "pr_title": "Document the review checklist",
                   "why": ["Make review repeatable"], "what": ["List review steps"], "how_to_test": ["Read the checklist"]}
        for command, draft, section in (("commit", commit_data, "Commit Message"), ("pr", pr_data, "PR Body")):
            with self.subTest(command=command), local_api(completed(draft)) as requests:
                code, out, err = self.run_cli(command, "--language", "en", key="local-test")
                self.assertEqual((code, err), (0, ""))
                self.assertIn(f"--- {section} ---", out)
                if command == "commit":
                    self.assertIn("--- Commit Message ---\nAdd review checklist", out)
                self.assertEqual(len(requests), 1)
                system = requests[0][3]["system"]
                self.assertEqual(set(json.loads(system.split("\nJSON schema: ", 1)[1])["required"]), set(draft))

    def test_http_failures_and_incomplete_response_are_actionable(self):
        Path("new.txt").write_text("new content", encoding="utf-8")
        examples = (
            (401, {"error": {"message": "DO_NOT_LOG_THIS"}}, "인증 실패"),
            (429, {"error": {"message": "DO_NOT_LOG_THIS"}}, "요청 빈도 제한"),
            (200, {"stop_reason": "max_tokens", "content": [{"type": "text", "text": "{partial"}]}, "--max-tokens"),
        )
        for status, response, message in examples:
            with self.subTest(status=status), local_api(response, status) as requests:
                code, out, err = self.run_cli("pr", key="local-test")
                self.assertEqual(code, 1)
                self.assertEqual(len(requests), 1)
                self.assertIn(message, err)
                self.assertNotIn("DO_NOT_LOG_THIS", out + err)

    def test_network_error_counts_one_attempt_and_hides_details(self):
        Path("new.txt").write_text("new content", encoding="utf-8")
        with patch.object(ai_api, "build_opener") as opener:
            opener.return_value.open.side_effect = URLError("internal detail")
            code, out, err = self.run_cli("commit", key="local-test")
        self.assertEqual(code, 1)
        self.assertIn("연결할 수 없습니다", err)
        self.assertNotIn("internal detail", err)
        self.assertIn("AI API 요청 시도: 1회", out)

    def test_code_fences_are_removed_and_invalid_json_is_reported(self):
        output = {"summary": ["확인"]}
        fenced = {"content": [{"type": "text", "text": "```json\r\n" + json.dumps(output) + "\r\n```"}]}
        self.assertEqual(ai_api.structured_output(json.dumps(fenced).encode()), output)
        with self.assertRaisesRegex(ai_api.APIError, "JSON"):
            ai_api.structured_output(b'{"content":[{"type":"text","text":"invalid"}]}')

    def test_render_enforces_titles_and_markdown_structure(self):
        data = {"summary": ["- 요약"], "change_type": "fix", "commit_title": "fix: " + "가" * 100,
                "pr_title": "가\n" + "가" * 100, "why": ["### 제목처럼 보이는 문장"],
                "what": ["* 변경"], "how_to_test": ["--help 안내를 확인"]}
        output, long_commit = render(data, "all", "conventional", "", True)
        titles = [output.split(f"--- {label} ---\n")[1].splitlines()[0] for label in ("Commit Message", "PR Title")]
        self.assertEqual([len(value) for value in titles], [72, 80])
        self.assertTrue(all(value.startswith("fix: ") and value.endswith("…") for value in titles))
        self.assertTrue(long_commit)
        self.assertIn("## Why\n- 제목처럼 보이는 문장", output)
        self.assertIn("## How to Test\n- --help 안내를 확인", output)
        data["why"] = [" ", "-"]
        with self.assertRaisesRegex(DraftError, "Why"):
            render(data, "pr", "conventional", "", True)


if __name__ == "__main__":
    unittest.main()
