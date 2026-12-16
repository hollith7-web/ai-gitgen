# AI Git 초안 생성기

**Codyssey 미션 「내가 고친 코드 설명을 AI가 대신 써주는 도우미 만들기」 제출물.** Git 저장소의 커밋 전 변경을 읽고, Codyssey의 Claude 모델로 변경 요약·커밋 제목·PR 초안을 생성하는 Python CLI다. 사용자는 터미널에서 결과를 검토하고 선택한 문구를 커밋과 PR에 반영한다.

| 평가할 내용 | 증빙 |
| --- | --- |
| 필수 과제 | Git 수집부터 출력까지 `all` 한 번으로 확인. Codyssey 실호출 3회 성공, 최초 제출 당시 각 실행 API 요청 시도 1회. [실제 출력](#실제-codyssey-실행-결과) |
| API 키 없이 검증 | Windows에서 자동 테스트 18개 통과. 임시 Git 저장소에서 수집·마스킹을, 로컬 HTTP 서버에서 요청·응답 처리를 재현한다. [설치와 실행](#설치와-실행) · [검증 결과](#검증-결과) |
| 보너스 | 이전 미션 A-N-01의 [실제 PR #1](https://github.com/hollith7-web/codyssey-a-n-01/pull/1) 작성, 컨벤션 비교, 안전 모드 수치 검증. [보너스 증빙](#보너스-증빙) |
| 제출 이력 | `feat/git-draft-generator`에서 구현·문서를 별도 커밋하고 `main`에 병합. [개발 이력](#개발-이력) |

**목차**　[미션 범위](#미션-범위) · [설치와 실행](#설치와-실행) · [구현과 설계](#구현과-설계) · [실제 출력](#실제-codyssey-실행-결과) · [검증 결과](#검증-결과) · [보너스 증빙](#보너스-증빙) · [개발 이력](#개발-이력) · [동료평가 질문](#동료평가-질문)

### PowerShell 문항별 시연

저장소 루트에서 아래 명령 중 하나를 실행한다. Python과 Git이 필요하다. [PowerShell 실행 파일](demo.ps1) · [시연 코드](demo.py) · [문항별 답변](docs/PEER_RUBRIC.md)

```powershell
.\demo.ps1 1-1    # 커밋 제목
.\demo.ps1 1-2    # PR 제목과 본문
.\demo.ps1 1-3    # 키 누락 오류, 종료 1, 요청 0회
.\demo.ps1 1-4    # 변경 없음, 종료 0
.\demo.ps1 1-5    # 정상 PR과 빈 Why 거부
.\demo.ps1 1-6    # Sonnet 4로 800과 64 실제 비교
.\demo.ps1 1-7    # 커밋 72자와 PR 80자 확인
.\demo.ps1 2-4 -Pause # 오류 15건을 한 건씩 확인
.\demo.ps1 4-2    # 안전 모드 ON/OFF 비교
.\demo.ps1 -Pause # Enter로 다음 문항 진행
```

**기본 데모는 Codyssey의 Claude Sonnet 4를 실제 호출한다.** 현재 PowerShell에 `AI_API_KEY`가 없으면 실행 시 키를 묻는다. 입력은 화면에 표시되지 않는다. 임시 Git 저장소의 예제 README와 변경 배경을 전송하며 API 사용량이 발생한다. 인증이나 통신이 실패하면 오류를 표시하고 중단한다.

- **전체 시연**은 최대 2회다. 1-1에서 `all`로 두 초안을 함께 생성하고 1-2·1-5·1-7에서 같은 응답을 다시 보여준다. 1-6에서 같은 입력의 상한을 800에서 64로 바꿔 한 번 더 요청한다. 다음 실행 때는 새로 생성한다.
- **개별 실행**은 1-1·1-2·1-5·1-7 각각 1회, 1-6은 최대 2회다. 1-3·1-4·2-4·4-2는 키 누락, 빈 저장소, 오류 메시지, 전송 전 마스킹을 확인하므로 외부 호출이 없다.
- **[2-4 오류 시연과 전체 출력](docs/PEER_RUBRIC.md#q2-4)**　옵션·Git·키 오류 7건은 전송 전에 종료했다. [로컬 서버](demo_errors.py)는 8건을 받아 인증·권한·모델·한도·점검 오류, 잘못된 초안, 출력 중단, 시간 초과를 재현했다. 각 입력과 서버 관찰, CLI 오류, 종료 코드, 해결 방법을 Enter로 넘기며 비교한다.
- **실측 결과**　2026-12-16 전체 시연에서 800토큰으로 커밋 제목 24자, PR 제목 31자, Why 2개·What 3개·How to Test 3개가 나왔다. 64토큰에서는 출력 한도로 중단됐다. 생성 문구와 길이는 실행마다 달라질 수 있다.

[실제 터미널 기록과 해설](docs/PEER_RUBRIC.md#q1-1)

### 동료평가 진행 순서

평가표에는 실행 결과를 확인하는 질문과 설계 이유를 설명하는 질문이 함께 있다. 아래 표에서 해당 항목을 찾으면 답변과 증거로 바로 이동할 수 있다. [평가표 순서 그대로 보는 18문항 상세 답변과 보너스 증빙](docs/PEER_RUBRIC.md)

| 평가표 항목 | README에서 확인할 답 | 시연·상세 문답 |
| --- | --- | --- |
| 1. 실행과 출력 · 7문항 | `commit`은 한 줄 제목, `pr`은 제목과 세 절의 불릿을 출력한다. 키 누락은 종료 1, 변경 없음은 종료 0이며 둘 다 요청 0회다. 옵션 전달은 미리보기로 확인한다. 온도·토큰 변경에 따른 실제 문장 차이를 확인하려면 같은 diff에서 한 변수만 바꿔 생성 결과를 비교해야 한다. | [명령·예상 결과·파라미터 비교 절차](docs/PEER_RUBRIC.md#항목-1--실행-결과와-출력-규칙) |
| 2. 설계와 오류 · 4문항 | Git 수집, HTTP 요청, 프롬프트 작성, 응답 검증을 나누어 각각 독립적으로 시험한다. CLI 옵션은 실험 조건을 기록하게 하고 오류 메시지는 사용자가 다음에 확인할 대상을 알려준다. | [코드 경계와 설계 이유](docs/PEER_RUBRIC.md#항목-2--설계와-오류-처리) |
| 3. AI 활용 · 4문항 | 온도는 표현의 변동성, 토큰 상한은 응답 공간에 영향을 준다. diff와 배경을 근거로 초안을 생성하고, 제목 길이와 목록 표기는 추가 호출 없이 로컬에서 처리한다. | [파라미터·프롬프트·후처리 답변](docs/PEER_RUBRIC.md#항목-3--ai-파라미터와-프롬프트) |
| 4. 검토와 개선 · 3문항 | 실제 PR의 잘못된 `read-only` 설명은 스크립트로 대조해 수정했다. 전송 전에는 삭제된 줄도 마스킹 대상이다. 팀 적용 시 첫 개선 후보는 커밋 후에도 기준 브랜치 대비 PR 전체 변경을 읽는 기능이다. | [사실 검토·보안·개선 우선순위](docs/PEER_RUBRIC.md#항목-4--사람의-검토와-팀-적용) |
| 5. 보너스 크레딧 | 이전 미션의 실제 PR, 같은 초안의 컨벤션 적용 전후, 안전 모드 ON/OFF의 200줄·600줄 비교를 확인할 수 있다. | [보너스별 답변과 증거](docs/PEER_RUBRIC.md#항목-5--보너스-크레딧의-판단-자료) |

| 순서 | 평가자가 할 일 | 확인할 결과 |
| --- | --- | --- |
| 1. Git 입력 확인 | [키 없이 재현](#키-없이-재현)의 PowerShell 또는 Bash 예제를 실행한다. | 첫 실행은 변경 없음으로 종료한다. 다음 두 실행의 JSON에는 선택한 파일과 패치가 보이고, 요청 시도는 세 번 모두 0회다. |
| 2. 초안 품질 판정 | [실제 터미널 출력](#실제-codyssey-실행-결과)의 커밋 제목과 PR 본문을 [최종 PR](https://github.com/hollith7-web/codyssey-a-n-01/pull/1)과 비교한다. | 커밋 제목은 그대로 채택했다. PR에는 보고서 갱신과 두 검사의 서로 다른 종료 코드를 명시했다. |
| 3. 결함과 수정 확인 | [재검토 결과](#재검토에서-재현한-결함)의 입력과 기대값을 읽고 전체 테스트를 실행한다. | 마지막 줄은 `OK`, 그 위는 `Ran 18 tests`다. 응답 검증에는 로컬 HTTP 서버를 사용한다. |
| 4. 설계 설명 | `--context`를 빼면 초안에서 무엇을 알기 어려운지 설명한다. | diff로는 바뀐 줄을 알 수 있다. 변경 동기와 실제 테스트 성공 여부는 작성자가 근거를 제공해야 한다. |

## 미션 범위

`git status`에서는 어떤 파일이 바뀌었는지, `git diff`에서는 실제로 무엇이 바뀌었는지 읽을 수 있다. 개발자가 알고 있는 변경 이유와 테스트 결과를 `--context`에 추가하면 PR의 배경과 확인 절차까지 더 정확히 설명할 수 있다. 모델은 초안의 **내용**을 작성하고, Python은 제목 길이·필수 섹션·불릿의 **형식**을 검사한다.

| 과제 요구사항 | 구현 | README에서 확인할 증빙 |
| --- | --- | --- |
| Git 상태와 diff 수집 | Git 루트에서 스테이징, 미스테이징, 미추적 파일을 구분한다. 선택한 범위에 변경이 없으면 `0`으로 종료한다. | [Git 입력의 범위](#git-입력의-범위) · [키 없이 재현](#키-없이-재현) |
| REST API 호출과 설정 | `AI_API_KEY`로 인증한다. 모델·온도·출력 토큰을 CLI에서 설정하고 HTTP·네트워크·응답 처리 오류를 표시한다. | [Anthropic 요청과 응답](#anthropic-요청과-응답) · [오류 확인](#오류-확인) |
| 커밋 메시지 | `commit`이 변경 요약과 커밋 제목을 출력한다. 선택 항목인 커밋 본문 대신 요약은 별도 구획으로 제공한다. | [출력 규칙](#출력-규칙) |
| PR 제목과 본문 | `pr`이 PR 제목과 `Why`, `What`, `How to Test`를 생성한다. 각 섹션에는 내용이 있는 불릿이 최소 한 개 필요하다. | [실제 Codyssey 실행 결과](#실제-codyssey-실행-결과) |
| 출력 길이와 표현 | 커밋 제목은 50자 권장·72자 상한, PR 제목은 80자 상한이다. 제목은 한 줄이며 요약·제목·본문은 구획으로 표시한다. | [출력 규칙](#출력-규칙) · [검증 결과](#검증-결과) |
| 호출 제한과 민감정보 처리 | 명령당 최대 한 번 POST하고 요청 시도 횟수를 기록한다. 안전 모드가 기본이다. | [전송 범위와 사용량](#전송-범위와-사용량) · [안전 모드 비교](#3-안전-모드-비교) |
| GitHub 제출과 사용 가이드 | Python CLI, 테스트, 사용법·검증 기록·동료평가 문서를 `main`에 올렸다. | [개발 이력](#개발-이력) |

## 설치와 실행

**필요 환경**　Python 3.10 이상, Git, 터미널. Python 표준 라이브러리를 사용하므로 `pip install`은 필요 없다. 검증 환경은 Windows, Python 3.12.10, Git 2.38.1이다. 이 제출 저장소는 로그인 없이 열람하거나 클론할 수 있다. 별도 저장소에 있는 보너스 PR을 열려면 해당 저장소의 읽기 권한이 필요하다.

```sh
git clone https://github.com/hollith7-web/ai-gitgen.git
cd ai-gitgen
python -X utf8 main.py --help
python -X utf8 -m unittest discover -s tests -v
```

다른 프로젝트에 적용할 때는 **변경을 읽을 프로젝트의 Git 루트**로 이동한 뒤 이 도구의 `main.py`를 절대 경로로 지정한다. `-X utf8`은 터미널의 한글 인코딩 차이를 줄인다.

### 키 없이 재현

복제한 `ai-gitgen`의 루트에서 아래 예제 중 하나를 실행한다. 임시 Git 저장소에 가상 연락처·더미 비밀번호·제외 대상 경로를 만들므로 제출 저장소의 파일은 건드리지 않는다. 첫 실행은 변경 없음, 다음 두 실행은 안전 모드 ON/OFF의 요청 본문을 보여준다.

<details>
<summary>Windows PowerShell에서 그대로 실행</summary>

```powershell
$gitgen = (Resolve-Path ./main.py).Path
$demo = New-Item -ItemType Directory -Path (Join-Path ([System.IO.Path]::GetTempPath()) ("ai-gitgen-review-" + [guid]::NewGuid().ToString("N")))
Push-Location -LiteralPath $demo.FullName
try {
    git init -q --initial-branch=main
    python -X utf8 $gitgen all --preview
    $sample = @('contact: reviewer@example.invalid', 'phone: 010-1234-5678', 'password = EXAMPLE_VALUE') + (@('sample') * 630)
    Set-Content -LiteralPath a.txt -Value $sample -Encoding utf8
    Set-Content -LiteralPath .env.example -Value 'DUMMY_PATH_MARKER'
    Set-Content -LiteralPath b.txt -Value 'omitted by file limit'
    python -X utf8 $gitgen all --max-files 1 --preview
    python -X utf8 $gitgen all --max-files 1 --no-safe-mode --preview
} finally {
    Pop-Location
}
```

</details>

<details>
<summary>Bash에서 그대로 실행</summary>

```bash
gitgen="$PWD/main.py"
demo="$(mktemp -d)"
(
    cd "$demo" || exit
    git init -q --initial-branch=main
    python -X utf8 "$gitgen" all --preview
    {
        printf '%s\n' 'contact: reviewer@example.invalid' 'phone: 010-1234-5678' 'password = EXAMPLE_VALUE'
        for ((i = 0; i < 630; i++)); do printf 'sample\n'; done
    } > a.txt
    printf 'DUMMY_PATH_MARKER\n' > .env.example
    printf 'omitted by file limit\n' > b.txt
    python -X utf8 "$gitgen" all --max-files 1 --preview
    python -X utf8 "$gitgen" all --max-files 1 --no-safe-mode --preview
)
```

</details>

세 실행에서 `AI API 요청 시도: 0회`를 확인한다. 테스트 데이터 기준으로 안전 모드 ON은 diff 200줄, OFF는 600줄에서 잘린다. `.env.example`은 민감 경로로 제외되고 `b.txt`는 파일 수 상한으로 생략된다. [비교 결과](#3-안전-모드-비교)

### Codyssey 키 설정과 명령

[Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console)에서 발급한 가상 키를 현재 셸의 `AI_API_KEY`로 설정한다. 아래 실행 전 **대상 프로젝트에 커밋하지 않은 변경이 있는지** `git status --short`로 확인한다. 다른 프로젝트에서 실행한다면 `main.py`에 이 도구의 절대 경로를 지정한다.

**Windows PowerShell**

```powershell
$env:AI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Codyssey API Key' -AsSecureString)).Password
python -X utf8 main.py all --context '동료가 검수 절차를 빠르게 찾도록 README를 개선함'
Remove-Item Env:AI_API_KEY
```

**Bash**

```bash
read -rs -p 'Codyssey API Key: ' AI_API_KEY
echo
export AI_API_KEY
python -X utf8 main.py all --context '동료가 검수 절차를 빠르게 찾도록 README를 개선함'
unset AI_API_KEY
```

```sh
python -X utf8 main.py commit --scope staged
python -X utf8 main.py pr --context '검수자가 후보 규격과 미완료 건수를 확인할 수 있게 README를 수정함'
python -X utf8 main.py all --model claude-sonnet-4 --temperature 0.2 --max-tokens 800
```

| 옵션 | 기본값과 의미 |
| --- | --- |
| `commit` / `pr` / `all` | 변경 요약과 함께 각각 커밋 제목, PR 제목·본문, 양쪽 초안을 출력한다. 같은 변경으로 두 초안이 필요하면 커밋 전에 `all`을 실행한다. |
| `--scope {all,staged}` | `all`. 인덱스·작업 트리·미추적 파일을 본다. `staged`는 `git add`로 올린 버전만 사용한다. |
| `--context` | 기본은 빈 문자열. 변경 이유·요구사항·실제로 실행한 테스트를 최대 1,200자로 전달한다. |
| `--model` | `claude-sonnet-4`. Codyssey 콘솔에 표시되는 Anthropic 모델 ID를 지정한다. |
| `--temperature` | `0.2`, 범위 `0`–`1`. 낮을수록 문구 변동이 줄어드는 경향이 있다. |
| `--max-tokens` | `800`, 범위 `16`–`4096`. API가 생성할 응답 토큰 상한이다. |
| `--language` / `--convention` | `ko` / `plain`. `en` / `conventional` 선택 가능. |
| `--safe-mode` / `--no-safe-mode` | 기본 ON. 개인정보 패턴 및 diff 상한을 적용한다. |
| `--max-files` / `--max-lines` | 모드별 기본 상한보다 작은 값으로 입력을 제한한다. |
| `--preview` | 인증 헤더 없이 요청 본문 JSON을 보여주고 종료한다. |

**[온도 0.2와 1.0의 실제 Sonnet 응답 비교](docs/PEER_RUBRIC.md#q3-1)**　같은 README 변경을 각 3회 요청했다. 0.2는 “README 추가: 테스트 실행 방법 문서화”, 1.0은 “README에 테스트 명령어 추가”를 반환했다. 조건별로 3회 모두 같은 출력이었다. 이번에는 높은 온도에서 제목이 더 짧았고, 낮은 온도의 PR 제목에는 원문에 없는 ‘프로젝트 개요’가 들어갔다. 온도로 길이나 사실성을 보장할 수 없다.

과제 예시에 나온 `-model`, `-temperature`, `-max-tokens`, `-safe-mode`도 지원한다.

## 구현과 설계

```mermaid
flowchart LR
    A["Git status와 diff"] --> B["경로 제외 · 마스킹 · 분량 제한"]
    B --> C["작성 규칙과 변경 데이터로 JSON 구성"]
    C --> D{"미리보기 모드인가?"}
    D -- "예" --> E["요청 본문 출력 · 0회"]
    D -- "아니요" --> F["Codyssey Messages API · 최대 1회"]
    F --> G["응답 파싱 · 길이 · 섹션 검증"]
    G --> H["터미널에 초안 출력"]
```

| 파일 | 주요 책임 |
| --- | --- |
| [main.py](main.py) | CLI 옵션 파싱, 변경 범위 선택, 조기 종료, 요청 시도 횟수와 터미널 출력. |
| [git_changes.py](git_changes.py) | Git 루트·브랜치·상태 확인, 파일별 패치 수집, 민감정보 마스킹과 전송량 제한. |
| [ai_api.py](ai_api.py) | Stdlib `urllib`로 HTTPS POST, 헤더·JSON 직렬화, 연결·HTTP·응답 오류 분류. |
| [draft.py](draft.py) | 생성 항목의 JSON 스키마와 프롬프트 작성, 제목·컨벤션·불릿 후처리. |
| [tests/test_cli.py](tests/test_cli.py) | 임시 Git 저장소와 로컬 HTTP 서버에서 성공·실패·보안 동작 검증. |

### Git 입력의 범위

| Git 명령 | 읽는 내용 | 사용 조건 |
| --- | --- | --- |
| `git rev-parse --show-toplevel` | 저장소 루트 | 현재 실행 위치가 루트인지 확인한다. |
| `git status --porcelain=v1 --branch -z` | 브랜치, 2자리 상태 코드, 파일 경로 | NUL 구분자로 공백·한글이 들어간 파일명을 처리한다. |
| `git diff --cached` | 마지막 커밋과 인덱스 사이의 변경 | `staged` 및 `all`의 스테이징된 패치. 첫 커밋 전 추가도 읽을 수 있다. |
| `git diff` | 인덱스와 작업 트리 사이의 변경 | `all`의 미스테이징 패치. |
| `git diff --no-index` | 빈 파일과 미추적 파일 사이의 변경 | `all`의 미추적 일반 파일. 차이가 있으면 Git의 종료 코드 `1`을 정상으로 처리한다. |

예를 들어 `print("hello")`를 스테이징한 뒤 `print("hello again")`으로 바꾸면 `staged`는 `hello`를, `all`은 `staged`와 `unstaged`를 구분한 두 패치를 보낸다. 상태 로그에는 Git의 원래 두 자리 상태 코드가 표시된다. 이미 커밋한 브랜치 전체의 비교가 필요한 경우에는 별도로 기준 브랜치와 커밋 범위를 확인한다. CLI의 초안 입력은 실행 시점의 미커밋 변경이다.

Git은 인자 배열로 호출해 파일명을 셸 명령으로 해석하지 않는다. Git 하위 프로세스의 환경에서는 `AI_API_KEY`를 제거한다. 저장소 파일이나 인덱스를 수정하는 Git 동작은 사용자가 초안을 확인한 뒤 수행한다.

### Anthropic 요청과 응답

- **요청**은 `POST https://copa.codyssey.kr/v1/messages`다. `x-api-key`, `anthropic-version: 2023-06-01`, `Content-Type: application/json`을 보낸다. 기본 본문 설정은 `model=claude-sonnet-4`, `temperature=0.2`, `max_tokens=800`이다. [Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console) · [Anthropic Messages 규격](https://platform.claude.com/docs/en/api/messages/create)
- **프롬프트**의 `system`에는 명령에 필요한 필드, 언어, 제목 길이, 테스트를 지어내지 않는 규칙을 둔다. `messages[0].content`에는 브랜치, 선택 범위, 사용자가 제공한 배경, 파일별 상태·패치, 생략 여부를 JSON으로 넣는다. `Why`는 배경 입력, `What`은 실제 diff를 주요 근거로 사용한다.
- **응답**의 바깥 JSON에서 `content` 배열의 텍스트 블록을 모아 내부 JSON을 파싱한다. `stop_reason=max_tokens`라면 잘린 응답으로 처리하고 출력 상한을 안내한다. 모델이 JSON 코드 펜스를 덧붙이면 감싼 펜스만 제거한다.
- **예외 처리**는 45초 소켓 타임아웃, HTTP 상태별 안내, 리디렉션 거부로 구성한다. 모델 응답에 형식이나 필드가 부족하면 오류를 표시하고 사용자가 판단할 수 있도록 끝낸다.

예를 들어 `What`에는 `“README에 검증 명령 두 개 추가”`가 diff의 사실로 들어갈 수 있다. `“동료평가 시간을 줄이려 했다”`라는 의도는 `--context`에 알려줬을 때 더 정확하게 쓸 수 있다. 낮은 `temperature`가 사실성을 보장하진 않으므로 사용자가 원문을 확인한다.

### 출력 규칙

| 출력 | 형식 검증 |
| --- | --- |
| 변경 요약 | `summary`의 문자열 목록을 1~3개 불릿으로 보여준다. |
| 커밋 제목 | 공백·개행을 정리해 한 줄로 출력한다. 50자 초과 안내, 최대 72자. |
| PR 제목 | 한 줄, 최대 80자. |
| PR 본문 | `Why`, `What`, `How to Test` 순서로 1~3개 불릿을 표시한다. 각 섹션에 내용 있는 불릿이 필요하다. |
| 컨벤션과 제목 자르기 | 기존 유형 접두사를 정리한 다음 모드에 맞게 붙인다. 접두사와 말줄임표는 제목 상한에 포함한다. |

터미널의 `Commit Message` 한 줄을 복사해 커밋 제목으로 사용한다. `PR Title`과 `PR Body`는 GitHub PR의 제목과 본문에 각각 붙인다. `How to Test`는 실제로 재현할 명령과 기대값을 점검한 뒤 반영한다.

### 재생성과 후처리 선택 근거

**이 도구는 첫 응답의 형식을 Python에서 후처리한다.** 제목 길이, 접두사, PR 섹션 순서는 입력과 규칙만으로 정답을 계산할 수 있다. 반면 모델이 변경 이유나 테스트 결과를 잘못 설명했다면 작성자가 먼저 diff와 실행 결과를 대조한다. 확인한 사실을 직접 고치거나, 여러 문단을 다시 작성해야 할 때 그 근거를 `--context`에 넣고 재생성한다.

| 판단 기준 | 로컬 후처리를 선택할 때 | 재생성을 선택할 때 |
| --- | --- | --- |
| 정확도 | 내용이 맞고 형식만 어긋났다. 예를 들어 기본 스타일에서 불필요한 `docs:`를 제거한다. 긴 제목을 자르면 핵심 단어도 잘릴 수 있어 최종 표현은 사람이 읽어 본다. | 수정된 diff나 새로 확인한 실행 결과가 초안의 결론을 바꾼다. 같은 입력만 반복하면 같은 사실 오류가 남을 수 있으므로 근거부터 보강한다. |
| 제어성 | 같은 응답과 옵션이면 같은 결과가 나온다. 커밋 72자·PR 80자 상한과 섹션 순서를 코드로 보장한다. 빈 `Why`는 오류로 돌려줘 배경을 지어내지 않는다. | 새 근거에 맞춰 요약·제목·본문을 함께 다시 쓸 수 있다. 이미 맞던 문장도 바뀔 수 있으므로 새 응답 역시 같은 형식 검사와 사실 검토를 거친다. |
| 비용·효율성 | `all` 최초 생성 1회 + 로컬 수정 0회 = **총 1회**. 형식 위반 때문에 diff를 다시 전송하거나 모델 응답을 기다릴 필요가 없다. | 최초 생성 1회 + 사용자가 다시 실행한 생성 1회 = **두 실행에서 총 2회**. 두 번째 요청에는 입력과 출력 토큰 사용이 추가된다. 실제 요금과 대기 시간은 이 비교에서 측정하지 않았다. |

**실제 선택 사례.** 보너스 PR의 첫 두 초안은 모두 검사 명령을 `read-only`라고 설명했다. 제목을 규정 길이로 줄여도 이 설명은 틀리다. 스크립트가 `reports/spec_check.json`을 갱신하는 것을 확인한 뒤 README와 `--context`에 반영해 세 번째 초안을 생성했다. 반면 같은 초안의 제목 앞에 `docs:`를 붙일지 결정하는 데는 추가 호출이 필요하지 않았다. [세 번의 실제 출력](#실제-codyssey-실행-결과) · [같은 초안의 컨벤션 적용 전후](#2-팀-컨벤션-비교)

**키 없이 확인하는 방법.** 아래 테스트는 100자가 넘는 제목 두 개를 후처리하고 최종 길이가 각각 **72자와 80자**인지 검사한다. 이어서 `Why`에 공백과 목록 기호만 넣어 초안이 거부되는지 확인한다. 두 검사는 모델 호출 없이 실행된다. [후처리 구현](draft.py) · [테스트 입력과 기대값](tests/test_cli.py)

```sh
python -X utf8 -m unittest discover -s tests -k render_enforces_titles -v
```

## 실제 Codyssey 실행 결과

보너스 PR용 이전 저장소 `codyssey-a-n-01`에서 `README.md`만 스테이징했다. 검증에는 `claude-sonnet-4`, `temperature=0.2`, `max_tokens=800`을 사용했다. 아래 세 실행은 모두 요청 시도 1회로 초안을 반환했다.

| 실행 | 입력과 확인 내용 |
| --- | --- |
| 1차 `plain` | 스테이징된 README에서 기본 스타일을 확인했다. 모델이 접두사를 붙였고 규격 검사를 읽기 전용이라고 설명해 두 부분을 점검했다. |
| 2차 `conventional` | 같은 diff에서 모델이 `docs` 유형을 선택하고 후처리가 커밋·PR 제목에 `docs:`를 적용하는 것을 확인했다. |
| 3차 `conventional` | 보고서가 갱신된다는 내용을 README에 반영하고 두 명령의 실제 종료 코드를 `--context`로 넘겼다. 이때 나온 커밋 제목을 실제 커밋에 사용했다. |

```sh
python -X utf8 /path/to/ai-gitgen/main.py all --scope staged --max-files 1 --language en --convention conventional --context 'Help reviewers verify the committed image candidates with a short README guide. Observed check_t01_candidates.py exits 0 with 18 candidates, 17 passed and one intentional rejection, and updates reports/spec_check.json. validate_t01_package.py --style-min 6 exits 1 on the committed fixtures because 18 manual reviews are pending.'
```

처음 두 실행의 터미널 기록에는 아래 제목이 실제로 남았다. 1차에서 기본 스타일을 요청해도 접두사가 생긴 것이 제목 후처리를 보강한 근거다. 두 초안 모두 PR 제목에 쓴 `read-only`는 실제 스크립트 동작과 어긋났다.

| 당시 실행 | 실제 커밋 제목 | 실제 PR 제목 |
| --- | --- | --- |
| 1차 `plain` | `docs: add reviewer quick-check section` | `docs: add read-only reviewer verification path to README` |
| 2차 `conventional` | `docs: add reviewer quick-check section to README` | `docs: add read-only reviewer verification path to README` |

아래는 3차 성공 실행의 터미널 기록에서 요약과 각 PR 절의 첫 불릿을 발췌한 결과다. 영문 제목은 이전 저장소 컨벤션을 적용한 결과다.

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
- Insert a new subsection 동료평가 빠른 검증 under 검증 결과 in README.md with two shell commands and three bullet explanations of expected outcomes.

## How to Test
- Run python -X utf8 scripts/check_t01_candidates.py from the repo root and confirm it exits 0, prints the size_mismatch for scene_02__prompt_v1, and shows the 18/17/1 aggregate; then verify reports/spec_check.json is updated.
----------------------
[INFO] AI API 요청 시도: 1회
```

## 전송 범위와 사용량

| 정책 | 안전 모드 ON | 안전 모드 OFF |
| --- | --- | --- |
| 변경 파일 상한 | 10개 | 25개 |
| diff 전체 줄 상한 | 200줄 | 600줄 |
| diff 전체 문자 예산 | 24,000자 | 60,000자 |
| 이메일·한국 휴대전화 형태 | `[EMAIL]`, `[PHONE]` | 원문 |
| `.env*`, `.ssh/` 아래 파일·일부 자격 증명 경로·개인 키 블록이 발견된 파일 | 전송 제외 | 전송 제외 |
| 실행 키, 인식 가능한 API 토큰·비밀번호 값·URL 내 인증값 | `[REDACTED]` | `[REDACTED]` |

예를 들어 `--safe-mode --max-files 3 --max-lines 80`은 파일 3개와 diff 80줄까지 사용한다. 줄 수에는 diff 헤더와 컨텍스트도 포함된다. 남은 문자 예산에 들어가지 않는 줄은 중간에서 자르지 않고 해당 패치의 나머지 줄을 생략한다. 로그의 `diff 일부 생략`과 요청의 `diff_truncated`로 이를 확인할 수 있다. 뒤쪽 파일에는 변경 상태와 이름만 남을 수 있다.

**검토 순서**는 변경 파일을 좁힌 뒤 `--preview`로 내용을 보고, 외부 전송 가능한 정보인지 확인한 다음 실제 실행하는 것이다. 마스킹은 알려진 경로와 값의 패턴을 기준으로 하므로 사내 식별자나 비표준 비밀값을 놓칠 수 있다. `--no-safe-mode` 미리보기에도 원문 개인정보가 보일 수 있으므로 화면을 공유하기 전에 확인한다.

`commit`, `pr`, `all`의 자동 재시도는 없다. 변경 없음, 전송 가능한 파일 없음, 미리보기, 키 누락은 요청 시도 `0`회다. 변경이 유효하고 키를 사용할 수 있으면 API 호출 시도는 `1`회다. `--max-tokens`는 출력 제한이며 입력은 파일·줄·문자 수 한도로 따로 관리한다. 실제 사용량과 남은 한도는 [Codyssey API 콘솔](https://usr.codyssey.kr/public-api-console)에서 확인한다.

## 검증 결과

```sh
python -X utf8 -m unittest discover -s tests -v
```

| 검증 영역 | 확인한 사항 |
| --- | --- |
| Git 입력 | 깨끗한 저장소, Git 루트 밖 실행, 비저장소, 첫 커밋 전 스테이징, 한글·공백·대괄호 파일명, 스테이징 후 재수정, 삭제, 바이너리. |
| HTTP 계약 | 로컬 서버에서 `/v1/messages`, 헤더, 모델·온도·토큰·규칙·변경 데이터, 커밋과 PR 단독 실행 각 1회 및 `all` 1회 확인. Codyssey 실서비스 결과는 위 터미널 기록 참조. |
| 오류와 형식 | 키 누락, 401, 429, 연결 오류, 출력 토큰 부족, 비정상 JSON, 코드 펜스, 제목 72/80자 상한과 필수 PR 불릿. |
| 안전 모드 | 알려진 비밀번호와 실행 키 제거, 민감 경로만 있는 경우 0회, 이메일·전화 형태 ON/OFF 차이, 파일·diff 줄 제한. |

처음 제출한 `main`을 새 디렉터리에 클론해 **자동 테스트 14개 통과**와 변경 없는 `all`의 요청 시도 `0`회를 확인했다. 자동 테스트는 임시 Git 저장소와 로컬 HTTP 서버를 사용하므로 API 키와 Codyssey 사용량이 필요 없다. 실서비스 성공과 인위적으로 만든 실패 시나리오는 서로 다른 검증이다.

### 재검토에서 재현한 결함

과제 원문의 세 기준인 **선택한 Git 변경을 정확히 전달하는가**, **민감정보를 제거하는가**, **입력 제한 안에서 의미 있는 변경을 남기는가**를 기존 구현에 다시 적용했다. 아래 네 사례는 수정 전 코드에서 각각 실패하는 것을 확인한 뒤 같은 입력으로 재실행했다.

| 재현 입력 | 수정 전 관찰 | 수정 후 기대값과 결과 |
| --- | --- | --- |
| 새 파일을 `git add`한 뒤 디스크에서만 삭제하고 `--scope staged` 실행 | 패치는 추가인데 모델 입력의 상태는 `AD`였다. 초안에 미스테이징 삭제까지 반영할 수 있었다. | 요청 JSON은 `"status": "A "`와 `staged` 패치 하나를 담는다. 전체 범위에서는 원래 상태 `AD`를 볼 수 있다. |
| 두 브랜치가 같은 줄을 수정해 `UU` 충돌을 만들고 `commit --scope staged` 실행 | 커밋할 버전이 확정되지 않은 파일을 선택해 키 설정 단계까지 진행했다. | 충돌 파일 하나만 있는 경우 선택 0개, 요청 0회, 종료 코드 0이다. `--scope all`에서는 `UU`가 보인다. 충돌을 해결해 `git add`하면 해결한 내용이 staged 범위에 들어간다. |
| 파일 한도 1개에서 첫 파일의 diff에 개인 키 시작 표식, 다음 두 파일에 일반 변경 배치 | 첫 파일을 내용 검사로 제외한 뒤 탐색을 끝내 정상 변경도 전송 대상에서 사라졌다. | 다음 정상 파일 한 개가 선택된다. 내용 검사로 제외한 파일 1개와 한도 때문에 읽지 않은 파일 1개를 따로 집계한다. |
| JSON의 더미 비밀번호 안에 이스케이프된 큰따옴표 삽입 | 값의 중간 따옴표에서 마스킹이 끝나 뒤쪽 문자열이 미리보기에 남았다. | ON/OFF 모두 값 전체가 `[REDACTED]`로 치환된다. 회귀 테스트는 요청용 패치에 더미 값의 뒷부분이 없는지도 검사한다. |

최초 제출 때 통과한 14개에 위 4개를 더해 **18개 모두 통과**했다. 이 재검토에서 Codyssey에 보낸 추가 요청은 **0회**다. 한 사례만 시연하려면 아래처럼 실행한다. 해당 테스트는 임시 저장소에 실제 병합 충돌을 만든 뒤 CLI의 선택 파일 수와 종료 결과를 검사한다.

```sh
python -X utf8 -m unittest discover -s tests -k unresolved_merge -v
```

### 오류 확인

| 메시지 또는 상황 | 종료 | 다음 확인 |
| --- | --- | --- |
| 선택한 범위에 변경 사항이 없습니다 | `0` | `git status --short`에서 대상 변경을 확인한다. `--scope staged`라면 `git add` 여부를 확인한다. |
| Git 저장소 루트에서 실행하라는 오류 | `1` | 변경을 읽을 저장소의 최상위 디렉터리에서 실행한다. |
| `AI_API_KEY` 환경변수가 설정되지 않았습니다 | `1` | 같은 터미널 세션에 Codyssey 키를 설정한다. API 요청은 0회다. |
| HTTP `400` / `401` / `403` / `404` | `1` | 각각 요청 형식·모델 조합, 키 유효성, 접근 권한, 모델 ID 또는 경로를 확인한다. |
| HTTP `429` / `5xx`, 네트워크 실패·타임아웃 | `1` | 사용량·요청 빈도 또는 서비스·네트워크 상태를 확인한다. |
| 응답이 출력 한도에서 끊겼습니다 | `1` | `--max-tokens`를 조정한다. |
| JSON 또는 필수 목록 오류 | `1` | 응답이 온전한지와 필수 섹션에 불릿이 있는지 확인한다. |
| 옵션 이름·값이 잘못됨 | `2` | `--help`에서 허용 범위와 모델 옵션을 확인한다. |

## 보너스 증빙

### 1. 이전 미션에 적용한 실제 PR

A-N-01은 이미지 후보와 품질 검수 자료를 제공한다. 평가자가 결과를 재현하는 데 어떤 명령이 필요한지, 의도된 이미지 규격 탈락과 수동 검수 미완료를 어떻게 해석하는지 README에 정리했다. 이전 저장소의 `docs/reviewer-quick-check`에서 README 1개 파일을 수정했다. 생성된 커밋 제목은 그대로 적용했고 PR 제목과 본문은 확인 결과를 반영했다. [실제 PR #1](https://github.com/hollith7-web/codyssey-a-n-01/pull/1) · [변경 파일](https://github.com/hollith7-web/codyssey-a-n-01/pull/1/files) · [적용 커밋 16c3a4d](https://github.com/hollith7-web/codyssey-a-n-01/commit/16c3a4d83ab3263bb5eadf09d6319bbc89c54c53)

**AI 초안에서 최종 PR로 바꾼 내용**

1. 초기 초안은 후보 확인 절차를 `read-only`라고 설명했다. `write_json` 호출을 찾아 규격 검사 명령이 `reports/spec_check.json`을 갱신함을 확인했다.
2. 갱신 동작을 README에 적고, 직접 실행한 명령의 종료 코드를 `--context`로 추가해 초안을 다시 생성했다.
3. PR 제목을 `docs: add T01 reviewer verification guide`로 줄여 저장소 안의 대상과 목적을 바로 식별할 수 있게 했다.
4. `Why`에는 커밋된 후보와 수동 검수 상태를 동료가 빠르게 확인해야 한다는 목적을 남겼다.
5. 규격 검사에는 후보 18개·통과 17개·`scene_02__prompt_v1`의 의도된 `size_mismatch` 1건과 종료 코드 `0`을 명시했다.
6. 패키지 검사는 기존 수동 검수 미완료 18건으로 종료 코드 `1`이 나왔다. 별도로 통과한 브리프·프롬프트·후보·품질 보고서 검사를 본문에 기록했다.
7. 검수자가 명령을 다시 실행하고 근거를 찾을 수 있도록 코드 서식을 적용하고 품질 보고서·검수 기록 링크를 확인했다.

### 2. 팀 컨벤션 비교

선택한 이전 저장소의 작업 전 최근 이력은 `a09ff57 Implement scene card workflow and record generated candidates`, `a9f4445 Record palette metric correction and v3 rendering revision`, `e07ec31 Record scene briefs and draft review criteria before generation`이었다. 영어 동사로 시작하면서 유형 접두사를 붙이지 않는 방식이었다. 확인 시점에는 기존 PR과 PR 템플릿이 없어 이번 PR의 세 섹션을 새 양식으로 적용했다. [이전 저장소의 기본 브랜치 이력](https://github.com/hollith7-web/codyssey-a-n-01/commits/main/)

기존 스타일은 `--language en --convention plain`으로 유지할 수 있다. 유형을 드러내려면 `--convention conventional`을 사용한다. 모델 응답의 `change_type`을 `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`, `revert`로 검증하고 Python이 접두사를 한 번 붙인다. 첫 실호출에서 `plain`인데도 모델이 `docs:`를 붙였던 결과를 확인해 후처리에서 알려진 접두사를 정리한다.

| 모드 | 같은 실호출 초안의 커밋 제목 | 같은 실호출 초안의 PR 제목 |
| --- | --- | --- |
| `plain` | `add reviewer quick-check guide to README` | `add reviewer quick-check section to README for T01 candidates` |
| `conventional` | `docs: add reviewer quick-check guide to README` | `docs: add reviewer quick-check section to README for T01 candidates` |

위 비교는 동일한 실호출 초안을 두 모드로 다시 출력한 결과다. 비교 출력 자체의 추가 API 요청은 0회여서 형식 변화만 확인할 수 있다.

### 3. 안전 모드 비교

[키 없이 재현](#키-없이-재현)의 테스트 데이터에서 `a.txt`는 가상 이메일·전화·비밀번호와 630줄의 채움 텍스트를 담는다. `--max-files 1`을 적용하고 `--preview`로 실제 요청 본문의 차이를 확인했다.

| 관찰 항목 | ON | OFF |
| --- | --- | --- |
| 전송 대상 / diff 줄 | 1개 / 200줄 | 1개 / 600줄 |
| 제외·생략 | 민감 경로 1개 / 파일 상한 초과 1개 | 민감 경로 1개 / 파일 상한 초과 1개 |
| 이메일 | `contact: [EMAIL]` | `contact: reviewer@example.invalid` |
| 한국 휴대전화 | `phone: [PHONE]` | `phone: 010-1234-5678` |
| 더미 비밀번호 | `password = [REDACTED]` | `password = [REDACTED]` |
| 실제 API 요청 시도 | 0회 | 0회 |

## 개발 이력

**2026-12-08 최초 제출.** 작업은 `main`에서 저장소를 초기화한 다음 `feat/git-draft-generator`로 분리했다. 구현과 제출용 문서를 별개로 커밋하고 병합 커밋을 만들어 맥락을 유지했다.

| 순서 | 실제 커밋 | 결정과 결과 |
| --- | --- | --- |
| 1 | [77cf3d8](https://github.com/hollith7-web/ai-gitgen/commit/77cf3d87c3ca8c9948c4a6613a843fa43f408323) · Initialize repository | 기본 브랜치를 만들고 기능 작업을 별도 브랜치로 분기했다. |
| 2 | [c80a966](https://github.com/hollith7-web/ai-gitgen/commit/c80a966003c06b86243ac40db773304c44d73fc7) · Generate Git drafts with the Codyssey API | Codyssey의 Anthropic Messages 규격에 맞춰 CLI, Git 수집, 마스킹, 출력 검증과 로컬 HTTP 테스트를 추가했다. |
| 3 | [0509e1b](https://github.com/hollith7-web/ai-gitgen/commit/0509e1b2c0cbc01fe495a3bc857d903c89928c59) · Add usage, peer review, and verification guides | 실호출·보너스 PR·컨벤션·안전 모드 결과를 기록하고 사용 및 동료평가 문서를 추가했다. |
| 4 | [6934981](https://github.com/hollith7-web/ai-gitgen/commit/693498180ceec3b86fd32529632eff83feae1b39) · Merge implementation and documentation | 기능 브랜치를 `main`에 병합하고 두 브랜치를 GitHub에 올렸다. |
| 5 | [a92d91b](https://github.com/hollith7-web/ai-gitgen/commit/a92d91bd9e671ebdbbfd1ea4e2607c0de9335aa8) · 평가용 README 보강 | 요구사항, 출력 증빙, 보너스 전후 비교, Git 이력과 키 없는 재현 절차를 README에 통합했다. |
| 6 | [4076a44](https://github.com/hollith7-web/ai-gitgen/commit/4076a44b72004906cc3c9bd9ff4514ce8975534e) · Git 수집과 마스킹 수정 | 스테이징 이후의 삭제, 미해결 병합, 내용 제외와 파일 한도의 조합, 따옴표가 든 비밀번호를 실제 입력으로 재현하고 고쳤다. 네 회귀 테스트의 수정 전후 관찰값은 [재검토 결과](#재검토에서-재현한-결함)에 정리했다. |

[main 전체 이력](https://github.com/hollith7-web/ai-gitgen/commits/main/) · [구현 브랜치](https://github.com/hollith7-web/ai-gitgen/tree/feat/git-draft-generator)

## 동료평가 질문

| 질문 | 이 구현에서의 답 |
| --- | --- |
| `git status`만으로 초안을 쓰면 무엇이 빠지나요? | 변경 파일은 알 수 있지만 어떤 코드가 추가·삭제됐는지 모른다. 모델이 파일명만 보고 변경 내용을 추측하는 일을 줄이기 위해 diff를 함께 사용했다. |
| 왜 `all`을 사용하나요? | 동일한 변경과 배경으로 커밋과 PR을 한 번의 요청에서 생성한다. 따로 실행하면 각각 한 번이며, 먼저 커밋하면 작업 트리에서 변경이 사라질 수 있다. |
| `max_tokens`와 제목 글자 수 제한은 어떻게 다른가요? | 전자는 모델의 전체 응답 토큰 상한이다. 후자는 Python이 출력 제목 문자열을 확인해 지키는 72/80자 규칙이다. |
| 모델의 설명을 그대로 적용해도 되나요? | diff와 실제 실행으로 사실을 대조한다. 보너스 PR에서는 프로그램이 보고서를 갱신하는데도 초안이 읽기 전용이라고 쓴 점을 확인하고 수정했다. |
| 자동 테스트와 실제 API 호출은 뭘 각각 확인하나요? | 로컬 테스트는 보낸 JSON과 성공·실패 시 프로그램 동작을 반복 검증한다. 실호출은 Codyssey가 해당 설정으로 실제 초안을 돌려주는지 확인한다. |
| 개인정보가 완전히 제거되나요? | 마스킹 가능한 패턴과 제외 경로를 적용한다. 출력될 요청 본문을 미리보기에서 확인하고, 외부 공유가 불가능한 변경은 입력에서 제외한다. |

[동료평가 개념 설명과 예시 문답 18개](docs/PEER_REVIEW.md) · [별도 검증 기록](docs/VERIFICATION.md)
