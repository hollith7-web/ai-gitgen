# AI Git 초안 생성기

Git 작업 트리의 변경 사항을 Codyssey AI에 보내 변경 요약, 커밋 제목, PR 초안을 만드는 Python CLI다. CLI는 결과를 터미널에 표시한다. 커밋과 PR 등록은 초안을 검토한 사람이 수행한다.

## 설치 및 첫 실행

Python 3.10 이상과 Git이 필요하다. 외부 Python 패키지는 필요 없다.

```sh
git clone https://github.com/hollith7-web/ai-gitgen.git
cd ai-gitgen
python -X utf8 main.py --help
```

키 없이 동작을 확인하려면 저장소 루트에서 검토 가능한 작은 변경을 만든 뒤 `python -X utf8 main.py all --preview`를 실행한다. `--preview`는 요청 본문만 표시하며 API 호출 횟수는 0회다. 소스가 다른 프로젝트에 있다면 그 Git 저장소의 **루트**에서 `python -X utf8 <ai-gitgen 경로>/main.py all`처럼 스크립트 경로를 지정한다.

## 키 설정 및 실행

Codyssey 콘솔에서 발급한 가상 키를 현재 셸의 `AI_API_KEY`에 입력한다. 이 프로젝트는 Codyssey의 Anthropic Messages 규격인 `https://copa.codyssey.kr/v1/messages`를 사용한다. [Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console)

Windows PowerShell

```powershell
$env:AI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Codyssey API Key' -AsSecureString)).Password
python -X utf8 main.py all --context '동료가 검수 절차를 빠르게 찾도록 README를 개선함'
Remove-Item Env:AI_API_KEY
```

Bash

```bash
read -rs -p 'Codyssey API Key: ' AI_API_KEY; echo
export AI_API_KEY
python -X utf8 main.py all --context '동료가 검수 절차를 빠르게 찾도록 README를 개선함'
unset AI_API_KEY
```

```sh
python -X utf8 main.py commit --scope staged
python -X utf8 main.py pr --context '변경 배경이나 실제 확인한 테스트 결과'
python -X utf8 main.py all --model claude-sonnet-4 --temperature 0.2 --max-tokens 800
```

같은 내용을 커밋과 PR에 쓰려면 변경이 남아 있을 때 `all`을 한 번 실행한다. 커밋 후 작업 트리가 깨끗하면 새로 요약할 변경이 없다. `--scope staged`는 `git add`한 버전의 내용을 사용하므로, 같은 파일을 스테이징하고 다시 편집한 때도 스테이징 이후 수정은 초안에서 제외된다.

| 옵션 | 기본값과 동작 |
| --- | --- |
| `commit` / `pr` / `all` | 각각 커밋, PR, 두 초안을 생성한다. 모두 변경 요약을 보여준다. |
| `--model` | `claude-sonnet-4`. Codyssey 콘솔의 사용 가능한 Anthropic 모델 ID로 바꿀 수 있다. |
| `--temperature` | `0.2`, 범위 `0`~`1`. 낮을수록 표현의 변동을 줄인다. |
| `--max-tokens` | `800`, 범위 `16`~`4096`. API 응답 토큰 상한이다. |
| `--scope` | `all`은 스테이징, 미스테이징, Git이 표시하는 미추적 파일을 본다. `staged`는 스테이징 범위만 본다. |
| `--context` | 변경 이유, 요구사항, 실제 실행한 테스트를 최대 1,200자로 전달한다. |
| `--language` / `--convention` | 기본은 `ko` / `plain`. `en` / `conventional`로 바꿀 수 있다. |
| `--safe-mode` / `--no-safe-mode` | 기본은 켬. `--max-files`와 `--max-lines`로 모드별 한도를 더 낮출 수 있다. |
| `--preview` | 요청 본문 JSON을 확인한다. 인증 헤더는 표시하지 않는다. |

과제에 제시된 `-model`, `-temperature`, `-max-tokens`, `-safe-mode` 형태도 지원한다.

## 출력 예시

아래는 README를 개선했을 때의 출력 형식 예시다. 커밋 메시지는 제목 한 줄을 복사한다. PR은 제목과 `PR Body` 구획의 Markdown을 각각 복사한다. 커밋 제목은 50자 권장·72자 상한, PR 제목은 80자 상한이다.

```text
[INFO] 현재 브랜치: docs/reviewer-quick-check
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       M  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 24줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README에 동료평가용 빠른 검증 절차를 추가했습니다.

--- Commit Message ---
동료평가용 빠른 검증 절차 문서화

--- PR Title ---
README에 동료평가용 빠른 검증 안내 추가

--- PR Body ---
## Why
- 평가자가 후보 생성 작업을 반복하지 않고 검수를 시작할 수 있도록 했습니다.

## What
- 규격 검사 및 패키지 검증 명령과 결과 판독 기준을 추가했습니다.

## How to Test
- `python -X utf8 scripts/check_t01_candidates.py`를 실행해 후보 18개와 의도된 규격 탈락 1건을 확인합니다.
----------------------
[INFO] AI API 요청 시도: 1회
```

## 팀 컨벤션

이전 미션 `codyssey-a-n-01`의 최근 커밋은 `Implement scene card workflow and record generated candidates`처럼 영어 동사로 시작하고 유형 접두사는 쓰지 않았다. 작업 당시 PR 이력과 `.github` 템플릿은 없었다. 이 프로젝트는 `--language en --convention plain`으로 기존 제목 스타일을 따를 수 있고, 보너스 작업에서는 변경 유형을 빨리 식별할 수 있도록 `--convention conventional`을 추가로 실험했다.

`conventional`에는 `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`, `revert`가 있다. 모델이 응답의 `change_type`에 유형 하나를 고르면 Python이 검증하고 `docs: 제목` 형식의 접두사를 붙인다. 접두사는 제목 길이 계산에 포함한다. PR 본문은 `Why`, `What`, `How to Test` 순서로 유지한다. `--language en`에서는 영어 명령형 제목을 사용한다. [실제 비교 및 보너스 증빙](docs/VERIFICATION.md)

## 전송 범위와 사용량

| 정책 | 안전 모드 ON | 안전 모드 OFF |
| --- | --- | --- |
| 변경 파일 수 상한 | 10개 | 25개 |
| diff 전체 줄 수 상한 | 200줄 | 600줄 |
| diff 전체 문자 예산 | 24,000자 | 60,000자 |
| 이메일·한국 휴대전화 형태 | `[EMAIL]`, `[PHONE]` | 원문 |
| 지정 민감 경로, 개인 키 블록이 감지된 파일 | 전송 제외 | 전송 제외 |
| 실행 키, 알려진 토큰·비밀번호 패턴 | `[REDACTED]` | `[REDACTED]` |

예를 들어 `--safe-mode --max-files 3 --max-lines 80`은 파일 3개와 diff 80줄까지만 사용한다. 줄 예산에는 diff 헤더와 컨텍스트 줄도 포함된다. 긴 줄은 중간을 잘라 보내지 않고 생략한다. 예산이 먼저 소진된 파일은 변경 상태와 파일 이름만 남을 수 있다. `.env*`, `.ssh/` 아래 파일, 일부 자격 증명 파일과 `.pem` 등을 기본 제외한다. 인식 가능한 패턴을 사용하므로 조직 내부 식별자, 변형된 비밀값, 코드에만 담긴 비공개 정보는 미리보기에서 직접 확인한다. 공유 전에 미리보기 화면에도 민감정보가 없는지 확인한다.

유효한 변경이 있을 때 각 명령은 HTTPS POST를 한 번만 시도한다. 오류 시 자동 재시도나 다른 서비스로의 전환은 없다. Codyssey에서 실제 사용량과 남은 한도를 확인할 수 있다. `--max-tokens`는 출력 상한이고 입력 diff는 별도 한도로 줄인다. 변경 없음, 키 누락, 미리보기, 전송 가능 파일 없음은 0회다. [Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console)

## 오류와 검증

- `AI_API_KEY` 설정 오류는 같은 터미널에서 환경변수를 다시 설정한다.
- HTTP `401`은 키의 유효성을, `403`은 키 정책과 모델 권한을 확인한다. `429`는 월 사용량과 요청 제한을 콘솔에서 확인한다.
- `--max-tokens` 안내가 나오면 응답이 토큰 한도에서 끝났다. 한도를 올리고 필요할 경우 다시 실행한다.
- `Why` 등 필수 항목이 비어 있으면 형식 오류로 종료한다. 길이 초과는 제목이 들어갈 수 있는 한도까지 잘라 표시한다.
- 변경 없음과 미리보기는 종료 코드 `0`, Git·API·출력 검증 실패는 `1`, 잘못된 CLI 옵션은 `2`다.

```sh
python -X utf8 -m unittest discover -s tests -v
```

테스트의 HTTP 서버는 로컬에서 동작하며 API 키나 Codyssey 사용량이 필요 없다. [동료평가용 개념 설명과 예시 문답](docs/PEER_REVIEW.md) · [요구사항 매핑 및 실행 증빙](docs/VERIFICATION.md)
