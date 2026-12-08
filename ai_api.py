"""Perform one Codyssey request using the Anthropic Messages API format."""

import http.client
import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


API_URL = "https://copa.codyssey.kr/v1/messages"
API_VERSION = "2023-06-01"
TIMEOUT = 45


class APIError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def response_error(error: HTTPError) -> str:
    explanations = {
        400: "요청 형식 또는 모델·파라미터 조합을 확인하세요.",
        401: "인증 실패. AI_API_KEY가 유효한 Codyssey 가상 키인지 확인하세요.",
        403: "프로젝트 또는 모델에 접근할 권한이 없습니다.",
        404: "지정한 모델 또는 API 경로를 찾을 수 없습니다. 콘솔에서 모델 ID와 주소를 확인하세요.",
        429: "요청 빈도 제한 또는 API 사용 한도에 도달했습니다.",
    }
    if 300 <= error.code < 400:
        return "API가 다른 주소로 이동하도록 응답했습니다."
    if 500 <= error.code < 600:
        return "Codyssey API 서버에서 일시적으로 요청을 처리하지 못했습니다."
    return explanations.get(error.code, "API가 요청을 처리하지 못했습니다.")


def structured_output(raw: bytes) -> dict:
    try:
        response = json.loads(raw)
        stop_reason = response.get("stop_reason")
        if stop_reason == "max_tokens":
            raise APIError("응답이 출력 한도에서 끊겼습니다. --max-tokens를 늘려 다시 실행하세요.")
        if stop_reason == "refusal":
            raise APIError("모델이 초안 생성을 거부했습니다.")
        if stop_reason not in {None, "end_turn", "stop_sequence"}:
            raise APIError("API에서 완료된 응답을 반환하지 않았습니다.")
        content = "".join(block["text"] for block in response["content"] if block["type"] == "text").strip()
        lines = content.splitlines()
        if len(lines) > 2 and lines[0].lower() in {"```json", "```"} and lines[-1] == "```":
            content = "\n".join(lines[1:-1])
        output = json.loads(content)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        raise APIError("API 응답에서 구조화된 JSON 초안을 읽을 수 없습니다.") from exc
    if not isinstance(output, dict):
        raise APIError("API 응답의 초안이 JSON 객체 형식이 아닙니다.")
    return output


def request_payload(*, model: str, temperature: float, max_tokens: int, instructions: str,
                    context: dict, schema: dict) -> dict:
    return {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "system": f"{instructions}\nJSON schema: {json.dumps(schema)}",
        "messages": [
            {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
        ],
    }


def request_draft(api_key: str, payload: dict) -> dict:
    request = Request(
        API_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"x-api-key": api_key, "anthropic-version": API_VERSION, "Content-Type": "application/json",
                 "Accept": "application/json"},
        method="POST",
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=TIMEOUT) as response:
            raw = response.read()
    except HTTPError as exc:
        exc.close()
        raise APIError(f"API 요청 실패 (HTTP {exc.code}). {response_error(exc)}") from exc
    except TimeoutError as exc:
        raise APIError("API 응답 대기 시간이 초과됐습니다.") from exc
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise APIError("API 연결 시간이 초과됐습니다.") from exc
        raise APIError(f"API에 연결할 수 없습니다 ({type(exc.reason).__name__}).") from exc
    except (OSError, http.client.HTTPException) as exc:
        raise APIError(f"API 연결이 중단됐습니다 ({type(exc).__name__}).") from exc
    return structured_output(raw)
