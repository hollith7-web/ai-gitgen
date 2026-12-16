# 미션 검증 기록

검증 환경은 Windows, Python 3.12.10, Git 2.38.1이다. 최초 제출에서 로컬 자동 테스트 14개가 통과했고, Codyssey 실서비스에서 `claude-sonnet-4`로 초안을 3번 생성했다. 매 실행은 요청 시도 1회였다. 이후 과제 재검토에서 Git 범위와 마스킹 회귀 테스트 4개를 추가해 총 18개가 통과했다. 이번 재검토의 외부 AI 요청은 0회였다. [네 입력의 수정 전후 결과](../README.md#재검토에서-재현한-결함)

## 필수 요구사항

| 요구사항 | 구현 및 확인 방법 |
| --- | --- |
| 저장소 루트, `git status`, `git diff`, 변경 없음 | `git_changes.py`에서 루트를 검사하고 porcelain 상태와 파일별 diff를 읽는다. 로컬 테스트로 루트 밖 실행, 한글 파일명, 첫 커밋 전 스테이징, 미추적 파일, 삭제, 바이너리, 깨끗한 저장소를 확인했다. |
| 환경변수 키와 API 요청 | `AI_API_KEY`를 `x-api-key`에 사용한다. 로컬 HTTP 테스트에서 경로, 버전 헤더, 요청 본문의 모델/설정/컨텍스트, 키의 diff 마스킹을 확인했다. 실서비스 응답으로 초안 생성을 확인했다. |
| 오류 원인 및 옵션 | `--model`, `--temperature`, `--max-tokens`와 단일 하이픈 별칭을 제공한다. 키 누락, HTTP 401·429, 네트워크 오류, 토큰 부족, 잘못된 JSON을 로컬 테스트에서 확인했다. |
| 커밋과 PR | `commit`, `pr` 단독 실행을 각각 로컬 HTTP 1회로 확인했다. `all`은 변경 요약, 커밋 제목, PR 제목과 본문을 한 번에 생성한다. 커밋 본문은 선택 항목이므로 요약을 별도 구획으로 제공했다. |
| 제목 길이와 PR 템플릿 | 커밋 50자 권장·72자 상한과 PR 80자 상한, `Why`·`What`·`How to Test`의 고정 순서와 필수 불릿을 테스트했다. 누락된 절에는 오류를 표시한다. |
| 출력만 제공, 요청 횟수와 보안 | CLI가 Git 인덱스나 작업 파일을 바꾸지 않는지 테스트했다. 터미널에 요청 시도 횟수를 표시하며 안전 모드에서는 경로 제외, 마스킹, 입력 한도를 적용한다. |
| GitHub 제출과 문서 | [제출 저장소](https://github.com/hollith7-web/ai-gitgen), [구현 브랜치](https://github.com/hollith7-web/ai-gitgen/tree/feat/git-draft-generator), [사용 가이드](../README.md), [동료평가 설명 및 문답](PEER_REVIEW.md). |

## 기본 데모 실측 · 2026-12-16

`python demo.py`를 실행해 같은 임시 README와 배경, 온도 0.2로 Codyssey의 `claude-sonnet-4`에 두 번 요청했다. 800토큰에서는 커밋 제목 24자, PR 제목 31자, Why 2개·What 3개·How to Test 3개를 받았다. 64토큰에서는 출력 한도 도달로 CLI가 종료 코드 1을 반환했다. [첫 응답](PEER_RUBRIC.md#q1-1) · [상한 비교](PEER_RUBRIC.md#q1-6)

## 실제 Codyssey 요청

이전 미션의 `docs/reviewer-quick-check` 브랜치에서 `README.md`만 스테이징했다. `all --scope staged --max-files 1 --language en --convention conventional`을 실행하면서 변경 배경과 실제 검증 결과를 `--context`로 전달했다. 아래는 마지막 실호출 결과에서 핵심 줄을 발췌한 것이다.

```text
[INFO] 현재 브랜치: docs/reviewer-quick-check
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       M  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 24줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- Add a reviewer quick-check section to README.md with two shell commands and expected output descriptions.

--- Commit Message ---
docs: add reviewer quick-check guide to README

--- PR Title ---
docs: add reviewer quick-check section to README for T01 candidates

--- PR Body ---
## Why
- Reviewers had no single place to learn which commands to run and what output to expect when verifying the committed image candidates.

## What
- Link to reports/QUALITY_REPORT.md and reviews/review_records.json for failure root-cause and manual evaluation details.

## How to Test
- Run python -X utf8 scripts/validate_t01_package.py --style-min 6 and confirm it exits 1 with a message indicating 18 pending manual reviews, matching the documented expectation.
----------------------
[INFO] AI API 요청 시도: 1회
```

## 보너스 1. 이전 미션에 적용한 PR

`codyssey-a-n-01`의 `docs/reviewer-quick-check` 브랜치에서 동료평가자가 후보 규격과 검수 진행 상태를 바로 확인할 수 있도록 README를 개선했다. CLI가 만든 커밋 제목을 적용했고, 초안의 본문을 대조한 뒤 PR을 열었다. [실제 PR #1](https://github.com/hollith7-web/codyssey-a-n-01/pull/1) · [적용 커밋 `16c3a4d`](https://github.com/hollith7-web/codyssey-a-n-01/commit/16c3a4d)

### AI 초안에서 최종 PR로 바꾼 점

1. 첫 초안은 두 명령을 읽기 전용이라고 설명했다. 후보 검사 스크립트의 `write_json` 실행을 확인하고 README와 최종 PR에 `reports/spec_check.json`이 갱신된다고 밝혔다.
2. 해당 동작과 실제 종료 코드를 `--context`로 추가하고 수정된 README에서 초안을 한 번 더 생성했다.
3. PR 제목을 `docs: add T01 reviewer verification guide`로 줄여 대상과 변경 목적을 앞에 배치했다.
4. `Why`는 동료평가자가 커밋된 후보와 수동 검수 상태를 빠르게 확인해야 한다는 한 가지 목적으로 정리했다.
5. 규격 검사에 후보 18개, 통과 17개, `scene_02__prompt_v1`의 의도된 `size_mismatch` 1건, 종료 코드 `0`을 명시했다.
6. 패키지 검사는 수동 검수 미완료 18건 때문에 종료 코드 `1`을 반환했다. 이미 통과한 브리프·프롬프트·후보·보고서 항목과 구분해 기록했다.
7. 실행 명령과 파일 경로를 코드 서식으로 표시하고, 두 문서 링크가 저장소에 실제로 존재하는지 확인했다.

## 보너스 2. 컨벤션 적용 전후 비교

기존 저장소의 최근 세 커밋 제목은 `Implement …`, `Record …`, `Record …`으로 시작하는 영어 명령형이었다. 분석 시점에는 기존 PR과 PR 템플릿이 없었다. 도구에는 기본 제목 방식과 유형 접두사가 있는 방식을 제공했다. 초기 `plain` 실호출에서도 모델이 `docs:`를 붙인 사례를 확인해, 최종 후처리가 알려진 접두사를 먼저 정리하도록 했다.

아래는 마지막 실호출로 얻은 같은 제목을 두 모드로 다시 렌더링한 비교다. 비교 렌더링의 추가 API 요청은 0회다. 두 번째 모드에서 Python이 `docs:`를 한 번 붙인다.

| 모드 | 커밋 제목 | PR 제목 |
| --- | --- | --- |
| `plain` | `add reviewer quick-check guide to README` | `add reviewer quick-check section to README for T01 candidates` |
| `conventional` | `docs: add reviewer quick-check guide to README` | `docs: add reviewer quick-check section to README for T01 candidates` |

## 보너스 3. 안전 모드 ON/OFF 비교

별도 Git 저장소에서 가상 이메일, 가상 휴대전화, 더미 비밀번호가 있는 633줄짜리 `a.txt`, 제외 대상 `.env.example`, 추가 파일 `b.txt`를 만들었다. `all --max-files 1 --preview`를 안전 모드 ON/OFF로 실행했다. 값은 검증용이며 두 실행 모두 API 호출 횟수는 0회다.

| 관찰 항목 | ON | OFF |
| --- | --- | --- |
| 전송 대상과 diff | 1개, 200줄 | 1개, 600줄 |
| 제외/생략 파일 | 민감 경로 1개, 파일 한도 초과 1개 | 민감 경로 1개, 파일 한도 초과 1개 |
| 이메일 | `contact: [EMAIL]` | `contact: reviewer@example.invalid` |
| 전화 | `phone: [PHONE]` | `phone: 010-1234-5678` |
| 비밀번호 | `password = [REDACTED]` | `password = [REDACTED]` |

`--max-files`, `--max-lines`로 모드 기본값보다 한도를 낮출 수 있다. 안전 모드 정책의 숫자 기준과 기본 마스킹 종류는 [README](../README.md#전송-범위와-사용량)에 정리했다.
