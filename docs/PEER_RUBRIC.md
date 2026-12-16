# 동료평가 문항별 답변과 시연 가이드

## 처음 실행하는 방법 · Windows PowerShell

**발표자 PC의 프로젝트 폴더**는 `C:\Users\Adohi\Documents\Codex\2026-12-08\new-chat-3\outputs\ai-gitgen`이다.

<a id="direct-run"></a>

### 데모 없이 직접 실행해 달라고 하면

**프로젝트 루트에서 파일을 수정한 뒤 `python main.py all`을 실행한다.** 평가자가 지정한 변경이 있으면 그 파일을 저장하고 ②의 새 파일 생성은 건너뛴다. 커밋하기 전에 진행한다.

**① PowerShell에서 현재 상태 확인**

```powershell
Set-Location -LiteralPath 'C:\Users\Adohi\Documents\Codex\2026-12-08\new-chat-3\outputs\ai-gitgen'
git status --short
```

출력이 비어 있으면 현재 변경이 없다. 이때 `python main.py pr`을 먼저 실행하면 변경 없음 안내와 API 요청 0회를 보여 줄 수 있다. 이미 변경이 있다면 기존 파일을 보존하고 전송할 범위를 먼저 확인한다.

**② 변경이 없다면 테스트 실행 안내 파일 하나 만들기**

```powershell
New-Item -ItemType File -Path .\review-check.md -Value "## 테스트 실행`npython -m unittest discover -s tests"
git status --short
python main.py all --preview
```

`?? review-check.md`는 Git이 아직 추적하지 않는 새 파일이다. 기본 범위에서는 [새 파일도 직접 읽기](https://github.com/hollith7-web/ai-gitgen/blob/f3c8a50/git_changes.py#L123-L132) 때문에 `git add`가 필요 없다. 미리보기에서 파일명과 추가한 문장을 확인한다. 여기까지 외부 호출은 없다. 같은 이름의 파일이 이미 있으면 덮어쓰지 말고 다른 이름을 사용한다.

**③ 미리보기에서 보내도 되는 변경만 확인한 뒤 실제 생성**

```powershell
python main.py all --context "동료가 테스트 실행 명령을 쉽게 찾도록 안내 파일을 추가함"
```

실제 Sonnet에 한 번 요청하므로 API 사용량이 발생한다. 변경 요약, Commit Message, PR Title, PR Body의 Why·What·How to Test를 순서대로 보여 준다. 평가자가 현장에서 문구를 바꾸면 파일을 저장하고 다시 미리보기부터 진행한다.

| 요청 | 실행 명령 | 외부 요청 |
| --- | --- | --- |
| 커밋 제목만 | `python main.py commit` | 1회 |
| PR 제목과 본문만 | `python main.py pr` | 1회 |
| 두 초안을 한 번에 | `python main.py all` | 1회 |

세 명령 중 필요한 것만 실행한다. 이 도구는 파일을 커밋하거나 PR을 게시하지 않는다. 마치면 이번에 직접 만든 연습 파일만 탐색기에서 지우고 `git status --short`로 처음 상태와 비교한다.

**키가 없다고 나올 때**　발표자 PC에는 사용자 환경변수가 등록되어 있다. 현재 창에서만 인식하지 못하면 아래 명령으로 다시 읽는다. 키 값은 출력하지 않는다.

```powershell
$env:AI_API_KEY = [Environment]::GetEnvironmentVariable('AI_API_KEY', 'User')
[bool]$env:AI_API_KEY
```

`True`는 값이 있다는 의미다. 키 유효성은 실제 요청에서 확인한다.

### 문항별 데모로 발표할 때

**문항 순서대로 시연할 때는 PowerShell에 아래 두 줄을 붙여 넣는다.** 1-1부터 시작해 결과를 설명한 뒤 Enter를 누르면 다음 문항으로 넘어간다. 2-4에서는 오류 15개를 한 사례씩 Enter로 넘긴다. 4-2까지 총 9개 시연이 끝나면 PowerShell로 돌아온다.

```powershell
Set-Location -LiteralPath 'C:\Users\Adohi\Documents\Codex\2026-12-08\new-chat-3\outputs\ai-gitgen'
python demo.py --pause
```

### 실행 방식 고르기

폴더 이동은 처음 한 번만 한다. 이후에는 목적에 맞는 명령 하나를 실행한다. 아래 표의 두 명령 열은 같은 동작을 한다. PowerShell에서 스크립트 실행이 제한되면 Python 열을 사용한다.

| 목적 | Python 명령 | PowerShell 스크립트 |
| --- | --- | --- |
| 9개를 멈춤 없이 전체 실행 | `python demo.py` | `.\demo.ps1` |
| 9개를 Enter로 넘기며 발표 | `python demo.py --pause` | `.\demo.ps1 -Pause` |
| 한 문항만 다시 실행 | `python demo.py 1-3` | `.\demo.ps1 1-3` |
| 실행 가능한 번호와 옵션 확인 | `python demo.py --help` | Python 명령 사용 |

**기본 데모는 Codyssey의 Claude Sonnet 4를 실제 호출한다.** 현재 PowerShell에 `AI_API_KEY`가 없으면 실행 시 키를 묻는다. 입력은 화면에 표시되지 않는다. 임시 Git 저장소의 예제 README와 변경 배경을 전송하며 API 사용량이 발생한다. 인증이나 통신이 실패하면 오류를 표시하고 중단한다.

- **전체 시연**은 최대 2회다. 1-1에서 `all`로 두 초안을 함께 생성하고 1-2·1-5·1-7에서 같은 응답을 다시 보여준다. 1-6에서 같은 입력의 상한을 800에서 64로 바꿔 한 번 더 요청한다. 다음 실행 때는 새로 생성한다.
- **개별 실행**은 1-1·1-2·1-5·1-7 각각 1회, 1-6은 최대 2회다. 1-3·1-4·2-4·4-2는 키 누락, 빈 저장소, 오류 메시지, 전송 전 마스킹을 확인하므로 외부 호출이 없다.
- **실측 결과**　2026-12-16 전체 시연에서 800토큰으로 커밋 제목 24자, PR 제목 31자, Why 2개·What 3개·How to Test 3개가 나왔다. 64토큰에서는 출력 한도로 중단됐다. 생성 문구와 길이는 실행마다 달라질 수 있다.

### 데모가 있는 9개 문항과 예상 결과

아래 순서대로 진행된다. 문항 번호를 누르면 실행 명령과 해설로 이동한다. 각 문항의 **실제 터미널 출력 펼치기**에서 2026-12-16 전체 시연 기록을 확인할 수 있다. 각 기록은 공통 시작 안내와 Enter 대기 문구를 생략했다.

| 문항 | 개별 실행 명령 | 화면에서 보여줄 내용 |
| --- | --- | --- |
| [1-1 커밋 메시지](#q1-1) | `python demo.py 1-1` | 변경 요약과 `Commit Message` 아래 한 줄 제목 ‘README 추가: 테스트 실행 방법 문서화’ |
| [1-2 PR 초안](#q1-2) | `python demo.py 1-2` | `PR Title`과 `PR Body` 구획, Why·What·How to Test의 불릿 |
| [1-3 키 누락](#q1-3) | `python demo.py 1-3` | 변경 1개를 읽은 뒤 키 미설정 오류, 종료 1, 요청 0회 |
| [1-4 변경 없음](#q1-4) | `python demo.py 1-4` | 변경 0개, ‘변경 사항이 없습니다’ 안내, 종료 0, 요청 0회 |
| [1-5 PR 형식 검증](#q1-5) | `python demo.py 1-5` | 생성된 PR의 불릿 개수와 별도 빈 Why 검사 |
| [1-6 토큰 상한 비교](#q1-6) | `python demo.py 1-6` | 온도 0.2에서 실제 생성 결과 비교. 800에서 완료, 64에서 한도 도달 |
| [1-7 제목 길이 검증](#q1-7) | `python demo.py 1-7` | 실제 제목 길이와 별도 100자 경계 검사 결과인 접두사·말줄임표 포함 커밋 72자, PR 80자 |
| [2-4 오류 처리 15건](#q2-4) | `python demo.py 2-4 --pause` | 옵션 4건, 실행 환경 3건, HTTP 오류 5건, 응답 검증 2건, 시간 초과 1건을 Enter로 진행 |
| [4-2 민감정보 보호](#q4-2) | `python demo.py 4-2` | ON에서 이메일·전화 마스킹, OFF에서 가상 연락처 원문. 두 모드 모두 비밀번호 마스킹과 파일 1개 제외 |

### 나머지 9개 문항과 보너스는 어떻게 보여주나요?

아래 문항은 상세 답변의 **핵심 코드 펼치기**와 관련 데모 결과를 함께 활용한다.

| 설명할 문항 | 발표할 때 함께 보여줄 근거 |
| --- | --- |
| [2-1 Git과 API 분리](#q2-1) · [2-2 프롬프트와 출력 분리](#q2-2) | 1-2의 파일 수집 로그에서 PR 출력까지 따라가고, 1-5로 필수 항목 검사 위치를 설명한다. |
| [2-3 옵션 설계](#q2-3) · [3-1 온도](#q3-1) · [3-2 토큰 상한](#q3-2) | 1-6에서 온도는 고정하고 상한만 바꾼 실제 요청 결과을 보여준다. 온도를 바꾼 실험 결과는 이 데모에 포함되지 않는다. |
| [3-3 프롬프트 근거](#q3-3) · [3-4 후처리 선택](#q3-4) | 아래 3절의 `--preview`에서 규칙과 실제 diff를 찾고, 1-7로 제목 길이 조정을 보여준다. |
| [4-1 사실 검토](#q4-1) · [4-3 팀 적용 우선순위](#q4-3) | 보고서를 갱신하는 명령을 읽기 전용으로 잘못 설명한 PR 사례와 1-4의 깨끗한 작업 트리를 근거로 설명한다. |
| [보너스 증빙 3개](#q5-1) | 이전 미션 PR 수정 내역, 컨벤션 전후 제목, 안전 모드 200줄·600줄 비교 기록을 제시한다. |

기존 `python demo.py --live` 명령은 한 요청으로 커밋과 PR만 생성한다. 9개 문항을 모두 진행할 때는 `python demo.py`를 사용한다.

### 1. 어디서 시작하나요?

**이미 프로젝트가 있다면** 파일 탐색기에서 `main.py`, `demo.py`, `demo.ps1`이 함께 보이는 **ai-gitgen 폴더**를 연다. 탐색기 주소 표시줄에 `powershell`을 입력하고 Enter를 누르면 그 폴더에서 PowerShell이 열린다. 이 문서가 있는 `docs` 폴더에서는 한 단계 위로 이동한다.

**처음 받는다면** 프로젝트를 저장할 상위 폴더에서 같은 방법으로 PowerShell을 연다. 아래 두 명령으로 Python 3.10 이상과 Git이 설치되어 있는지 확인한다. Python 표준 라이브러리만 사용한다.

```powershell
python --version
git --version
```

처음 받는 경우에만 다음 두 줄을 실행한다.

```powershell
git clone https://github.com/hollith7-web/ai-gitgen.git
cd ai-gitgen
```

### 2. 평가자가 특정 문항을 보여 달라고 할 때

**발표 중에는 답변서와 PowerShell을 나란히 열고 질문 번호에 맞는 명령 한 줄을 실행한다.** 예를 들어 PR 구조를 물으면 첫 줄을 실행해 제목과 세 섹션을 보여준다. 키 누락을 물으면 두 번째 줄을 실행해 오류와 요청 횟수를 보여준다.

```powershell
python demo.py 1-2
python demo.py 1-3
```

시연 프로그램이 임시 Git 저장소와 예제 파일을 준비한다. 1-2에서는 실제 Sonnet 4 응답의 제목과 세 절을 확인한다. 1-3에서는 키를 CLI에 전달하지 않아 **종료 코드 1, 요청 0회**가 나온다. [시연 가능한 9개 번호와 실행 명령](../README.md#powershell-문항별-시연)

### 3. 내 프로젝트의 변경으로 실제 초안을 만들 때

`ai-gitgen` 폴더에서 아래 첫 줄로 도구 위치를 저장한다. 두 번째 줄은 **변경을 읽을 프로젝트의 실제 경로**로 바꾼다. 같은 저장소에서 작업 중이라면 두 번째 줄을 건너뛴다. 이후 명령은 같은 PowerShell 창에서 실행한다.

```powershell
$gitgen = (Resolve-Path .\main.py).Path
Set-Location 'C:\Projects\my-project'
git status --short
python $gitgen all --preview
```

`git status --short`에 아무것도 나오지 않으면 커밋 전 변경이 없는 상태다. 파일을 수정하고 저장한 뒤 다시 확인한다. 미리보기에서 선택한 파일과 diff, 민감정보 마스킹을 확인한다. 이 단계까지 외부 요청은 0회다.

실제 생성에는 Codyssey API 사용량이 발생할 수 있다. 현재 창에 키가 없을 때만 등록된 사용자 환경변수를 읽는다. 미등록 PC에서는 숨김 입력창에 키를 입력한다. 변경 이유는 실제 작업에 맞게 바꾼다.

```powershell
if (-not $env:AI_API_KEY) { $env:AI_API_KEY = [Environment]::GetEnvironmentVariable('AI_API_KEY', 'User') }
if (-not $env:AI_API_KEY) {
    $env:AI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Codyssey API Key' -AsSecureString)).Password
}
python $gitgen all --context '동료가 테스트 명령을 쉽게 찾도록 README에 실행 예시를 추가함'
```

`all`은 한 번의 요청으로 커밋 제목과 PR을 함께 만든다. 하나만 필요하면 생성 명령에서 `all`을 `commit` 또는 `pr`로 바꾼다. 스테이징한 변경만 설명하려면 미리보기와 생성 명령 양쪽에 `--scope staged`를 붙인다. 출력의 `Commit Message`, `PR Title`, `PR Body`를 실제 변경과 대조하고 각 작성란에 복사한다.

## 답변서 활용과 자동 테스트

평가표의 순서에 맞춰 실행 7문항, 설계 4문항, AI 활용 4문항, 검토와 팀 적용 3문항을 정리했다. 마지막은 보너스 크레딧의 판단 자료다. 각 문항의 **발표용 답변**을 먼저 읽고, 시연이나 추가 질문이 필요하면 아래의 실행 결과와 코드 근거를 확인한다.

아래 문항의 `.\demo.ps1 1-3`과 `python demo.py 1-3`은 같은 시연을 실행한다. 다른 프로젝트로 이동했다면 `Set-Location (Split-Path $gitgen)`으로 도구 폴더에 돌아온 뒤 시연이나 테스트를 진행한다.

**자동 테스트**　아래 명령에서 `-m unittest`는 테스트 도구를 실행하고 `discover -s tests`는 tests 폴더를 탐색한다. `-k missing_api_key`를 덧붙이면 키 누락 검사만 고른다. 테스트 이름까지 보려면 끝에 `-v`를, 한글이 깨지면 python 다음에 `-X utf8`을 넣는다.

저장소 루트에서 다음 명령을 실행하면 임시 Git 저장소와 로컬 HTTP 서버를 사용해 평가 준비를 할 수 있다. 마지막에 `Ran 18 tests`와 `OK`를 확인한다. 테스트가 모델 응답을 고정해서 쓰는 경우, 검증 대상은 프로그램의 동작이다. 실제 모델이 작성한 문장은 별도로 기록해 두었다. [실제 생성 결과](../README.md#실제-codyssey-실행-결과) · [전체 테스트 코드](../tests/test_cli.py)

```sh
python -m unittest discover -s tests
```

답변 속 파일명과 행 번호를 누르면 해당 코드가 GitHub에서 강조된다. 문항 끝의 **핵심 코드 펼치기**를 열면 이 페이지에서 바로 읽을 수 있다.

- [1-1 커밋 제목](#q1-1) · [1-2 PR 출력](#q1-2) · [1-3 키 누락](#q1-3) · [1-4 변경 없음](#q1-4) · [1-5 PR 세 섹션](#q1-5) · [1-6 옵션 비교](#q1-6) · [1-7 길이 경계](#q1-7)
- [2-1 Git과 HTTP 분리](#q2-1) · [2-2 프롬프트와 렌더링](#q2-2) · [2-3 실험 재현](#q2-3) · [2-4 오류 처리](#q2-4)
- [3-1 온도](#q3-1) · [3-2 토큰 예산](#q3-2) · [3-3 프롬프트 근거](#q3-3) · [3-4 후처리 선택](#q3-4)
- [4-1 사실 검토](#q4-1) · [4-2 민감정보 처리](#q4-2) · [4-3 팀 적용 우선순위](#q4-3)
- [5-1 실제 PR](#q5-1) · [5-2 팀 컨벤션](#q5-2) · [5-3 안전 모드 검증](#q5-3)

## 항목 1 · 실행 결과와 출력 규칙

<a id="q1-1"></a>

### 1-1. 프로젝트 루트에서 커밋 메시지 생성 명령을 실행하면 어디에 무엇이 출력되나요?

**발표용 답변**

Git 저장소의 루트에서 `python main.py commit`을 실행하면 터미널의 `Commit Message` 아래에 복사할 제목 한 줄이 나옵니다. 프로그램은 `git status`로 바뀐 파일을 찾고 `git diff`로 추가·삭제한 내용을 읽습니다. 모델이 이 자료로 요약과 제목을 만들면 Python이 길이를 검사해 출력합니다. 저는 이번 커밋에 담을 파일만 설명할 때 `git add` 후 `--scope staged`를 붙이고, 제목을 검토한 뒤 직접 커밋합니다.

**시연과 결과 해설**　[demo.py 42–58행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L42-L58)

```powershell
.\demo.ps1 1-1
```

**실행 결과 읽는 법**　전체 실행은 한 번의 all 요청으로 요약과 두 제목, PR 본문을 받는다. 아래는 실제 응답이다. 임시 README에는 테스트 명령만 있어 모델이 쓴 ‘프로젝트 개요’라는 표현은 과장될 수 있다. 적용 전 수정할 사례다. 개별 실행에서는 commit만 요청한다.

<details>
<summary>1-1 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 1-1  커밋 제목 ===
[실제 요청] Codyssey · claude-sonnet-4 · temperature 0.2 · max_tokens 800
> main.py all --model claude-sonnet-4 --temperature 0.2 --max-tokens 800 --scope staged --context 동료가 테스트 명령을 찾기 쉽게 README에 추가함
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README.md 파일 신규 생성으로 프로젝트 개요 및 테스트 실행 방법 문서화
- unittest discover를 이용한 테스트 명령어를 README에 명시하여 개발자 온보딩 개선

--- Commit Message ---
README 추가: 테스트 실행 방법 문서화

--- PR Title ---
README 추가: 프로젝트 개요 및 테스트 명령어 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 찾기 쉽게 하기 위해 README에 명시하여 개발자 경험 개선
- 새로운 기여자가 프로젝트 구조와 테스트 방법을 빠르게 파악할 수 있도록 지원

## What
- README.md 파일 신규 생성
- 프로젝트 제목 '테스트' 추가
- unittest discover 명령어를 이용한 테스트 실행 방법 문서화

## How to Test
- README.md 파일이 프로젝트 루트에 정상적으로 생성되었는지 확인
- 문서에 기재된 'python -m unittest discover -s tests' 명령어를 실행하여 테스트가 정상 작동하는지 검증
- README 내용이 명확하고 오타가 없는지 검토
----------------------
[INFO] AI API 요청 시도: 1회
[시연] CLI 종료 코드 0
```

</details>

1. **어떤 저장소를 읽는가.** `rev-parse --show-toplevel` 결과와 현재 폴더를 비교합니다. 그다음 `status` 출력의 앞 두 글자는 상태로, 뒤는 파일명으로 해석합니다. 파일 사이를 NUL 문자로 구분하므로 이름에 공백이 있어도 파일 하나로 읽습니다. [git_changes.py 81–92행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L81-L92)
2. **무엇을 근거로 쓰는가.** 스테이징된 README라면 `git diff --cached`에서 추가한 명령 줄을 읽습니다. 파일명만 봐서는 설치법을 고쳤는지 테스트 명령을 추가했는지 알기 어렵습니다. [git_changes.py 133–139행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L133-L139)
3. **왜 두 구획이 나오는가.** `summary`는 변경의 핵심을 담은 목록이고 `commit_title`은 그 요약을 바탕으로 만든 문자열입니다. 프로그램이 요약을 불릿으로, 제목을 한 줄로 배치합니다. 예를 들어 1-1에서 복사할 텍스트는 ‘README 추가: 테스트 실행 방법 문서화’입니다. [draft.py 18–21행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L18-L21) [draft.py 38–41행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L38-L41) [draft.py 102–107행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L102-L107)

**직접 확인하는 명령**

```sh
python -m unittest discover -s tests -k commit_and_pr_each
```

**꼬리질문　스테이징한 뒤 파일을 다시 수정했다면 어느 버전을 설명하나요?**

기본 범위는 두 변경을 모두 읽습니다. 이번 커밋에 넣을 부분만 설명하려면 --scope staged를 지정합니다. 예를 들어 인덱스에 추가한 파일을 디스크에서 지워도 이번 커밋에는 추가로 들어갑니다. 이때 요청 상태가 A이고 패치가 staged 한 개라야 제목에 삭제가 섞이지 않습니다.

**관련 코드와 테스트**　[제목과 권장 길이 · draft.py L104–107](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L104-L107) · [터미널 출력 · main.py L85–93](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L85-L93) · [단독 실행 검사 · tests/test_cli.py L259–273](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L259-L273)

<details>
<summary>핵심 코드 펼치기 · 커밋 제목</summary>

```python
if command in {"commit", "all"}:
    commit = title(data.get("commit_title"), 72, prefix, api_key, safe_mode)
    sections.append(f"--- Commit Message ---\n{commit}")
    long_commit = len(commit) > 50
```

</details>

<a id="q1-2"></a>

### 1-2. PR 생성 명령은 제목과 본문 초안을 어떻게 표시하나요?

**발표용 답변**

`python main.py pr`을 실행하면 `PR Title` 아래에 최대 80자의 제목이, `PR Body` 아래에 세 절의 본문이 나옵니다. Why는 변경 이유, What은 실제 수정 내용, How to Test는 동료가 확인할 절차입니다. Python이 각 절에 문장이 있는지 확인하고 순서대로 출력합니다. 저는 제목과 본문을 검토한 다음 GitHub PR의 두 입력란에 각각 복사합니다.

**시연과 결과 해설**　[demo.py 50–58행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L50-L58)

```powershell
.\demo.ps1 1-2
```

**실행 결과 읽는 법**　전체 실행에서는 첫 요청에서 생성한 PR을 다시 표시한다. 1-2만 실행하면 pr 요청을 새로 보낸다. 아래 How to Test의 명령은 모델이 제안한 절차이며, 임시 폴더에는 README만 있으므로 실제 테스트는 도구 저장소에서 실행한다.

<details>
<summary>1-2 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 1-2  PR 제목과 본문 ===
[같은 실행에서 받은 Sonnet 응답 재사용 · 추가 요청 0회]
--- PR Title ---
README 추가: 프로젝트 개요 및 테스트 명령어 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 찾기 쉽게 하기 위해 README에 명시하여 개발자 경험 개선
- 새로운 기여자가 프로젝트 구조와 테스트 방법을 빠르게 파악할 수 있도록 지원

## What
- README.md 파일 신규 생성
- 프로젝트 제목 '테스트' 추가
- unittest discover 명령어를 이용한 테스트 실행 방법 문서화

## How to Test
- README.md 파일이 프로젝트 루트에 정상적으로 생성되었는지 확인
- 문서에 기재된 'python -m unittest discover -s tests' 명령어를 실행하여 테스트가 정상 작동하는지 검증
- README 내용이 명확하고 오타가 없는지 검토
----------------------
```

</details>

| 데모에서 확인할 값 | 어디에 쓰이고 무엇을 검토하는가 | 구현 |
| --- | --- | --- |
| `pr_title` | ‘README에서 테스트 절차 안내’가 한 줄로 출력됩니다. 80자 안에 대상과 목적이 들어갔는지 봅니다. | [draft.py 108–109행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L108-L109) |
| `why` | 동료가 명령을 쉽게 찾게 하려는 동기입니다. 사용자가 제공한 배경과 대조합니다. | [draft.py 44–45행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L44-L45) |
| `what` | README에 실행 예시를 추가한 사실입니다. 실제 추가된 줄과 맞는지 봅니다. | [git_changes.py 160–174행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L160-L174) |
| `how_to_test` | 명령이 `tests` 폴더를 가리키는지 확인하는 절차입니다. 성공했다고 단정하려면 별도의 실행 근거가 필요합니다. | [draft.py 46–47행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L46-L47) |

세 배열이 한 본문으로 합쳐지는 지점은 `body.append`입니다. 구분선과 PR Body 표시는 터미널용이므로 복사할 본문은 `## Why`부터 마지막 불릿까지입니다. [draft.py 110–114행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L110-L114)

**꼬리질문　all에서 커밋과 PR을 만들면 요청도 두 번인가요?**

두 결과에 필요한 필드를 한 JSON 객체에 요청합니다. 로컬 서버 테스트는 요청 수가 1인지 확인한 뒤 같은 출력에서 커밋 제목 ‘docs: 검수 절차 정리’와 PR 제목 ‘docs: 검수 절차 안내’를 각각 찾습니다. 따라서 하나의 변경에서 두 용도에 맞는 문장이 나왔는지 따로 확인할 수 있습니다.

**관련 코드와 테스트**　[PR 구획 조립 · draft.py L107–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L107-L114) · [명령별 필드 · draft.py L18–28](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L18-L28) · [제목과 본문 검증 · tests/test_cli.py L234–257](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L234-L257)

<details>
<summary>핵심 코드 펼치기 · PR 출력</summary>

```python
    long_commit = len(commit) > 50
if command in {"pr", "all"}:
    pr = title(data.get("pr_title"), 80, prefix, api_key, safe_mode)
    body = []
    for key, heading in PR_SECTIONS:
        body.append(f"## {heading}\n" + bullets(data.get(key), heading, api_key, safe_mode))
    sections.extend([f"--- PR Title ---\n{pr}", "--- PR Body ---\n" + "\n\n".join(body)])
return "\n\n".join(sections) + "\n----------------------", long_commit
```

</details>

<a id="q1-3"></a>

### 1-3. API 키를 설정하지 않으면 어떤 오류가 나고 어떻게 종료되나요?

**발표용 답변**

전송할 변경이 있는데 `AI_API_KEY`가 비어 있으면 ‘AI_API_KEY 환경변수가 설정되지 않았습니다’라고 출력하고 종료 코드 1로 끝납니다. 요청을 보내기 전에 Python이 검사하므로 시도 횟수는 0회입니다. 키 없이 미리보기를 하거나 선택한 변경이 없을 때는 그보다 먼저 정상 종료합니다. 따라서 이 오류를 보여줄 때는 변경 파일이 있는 상태에서 일반 생성 명령을 실행합니다.

**시연과 결과 해설**　[demo.py 80–81행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L80-L81)

```powershell
.\demo.ps1 1-3
```

**실행 결과 읽는 법**　키를 전달하지 않은 CLI가 변경을 읽은 뒤 오류를 출력한다. 요청 0회와 CLI 종료 1이 기대 결과다.

<details>
<summary>1-3 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 1-3  API 키 누락 ===
> main.py commit
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다. 설정 방법은 README.md를 확인하세요.
[INFO] AI API 요청 시도: 0회
[시연] CLI 종료 코드 1
```

</details>

1. `os.environ.get("AI_API_KEY", "").strip()`은 변수가 없으면 빈 문자열을 돌려주고 양끝 공백도 제거합니다. 공백만 입력한 경우도 누락으로 처리됩니다. [main.py 46–47행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L46-L47)
2. 미리보기라면 요청 본문을 보여준 뒤 먼저 끝납니다. 일반 실행에서는 `if not api_key`가 `APIError`를 발생시킵니다. 키가 있더라도 내부 공백이나 허용하지 않는 문자가 있으면 별도 안내를 냅니다. [main.py 76–83행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L76-L83)
3. `attempts = 1`은 실제 전송 직전에만 실행됩니다. 누락 경로에서는 `except`가 오류를 출력하고 `finally`가 0회를 기록합니다. 그래서 평가 때는 오류 문구와 마지막 횟수를 함께 보여줍니다. [main.py 85–87행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L85-L87) [main.py 94–99행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L94-L99)

시연의 `os.environ.pop`은 데모 프로세스 안에서만 키를 제거합니다. PowerShell에서 사용자의 실제 키를 삭제할 필요가 없습니다. [demo.py 80–81행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L80-L81)

**직접 확인하는 명령**

```sh
python -m unittest discover -s tests -k missing_api_key
```

**꼬리질문　키를 지웠는데 오류가 나오지 않는다면 무엇부터 확인하나요?**

로그의 선택 파일 수와 전송 대상 수를 차례로 봅니다. 둘 중 하나가 0이거나 미리보기라면 인증 단계 전에 끝납니다. 전송 가능한 파일이 있고 일반 실행인데 401이 나왔다면 키는 전송됐고 서버가 인증을 거절한 것입니다. 키 미설정과 해결 방법이 다릅니다.

**관련 코드와 테스트**　[미리보기와 키 검사 · main.py L76–83](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L76-L83) · [오류와 요청 횟수 · main.py L94–99](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L94-L99) · [키 누락 검사 · tests/test_cli.py L226–232](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L226-L232)

<details>
<summary>핵심 코드 펼치기 · 키 누락</summary>

```python
if args.preview:
    print("\n--- 요청 입력 미리보기 ---")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0
if not api_key:
    raise APIError("AI_API_KEY 환경변수가 설정되지 않았습니다. 설정 방법은 README.md를 확인하세요.")
if not api_key.isascii() or any(not 33 <= ord(char) <= 126 for char in api_key):
    raise APIError("AI_API_KEY에 공백이나 허용되지 않는 문자가 있습니다.")
```

</details>

<a id="q1-4"></a>

### 1-4. Git 변경이 없을 때도 모델을 호출하나요?

**발표용 답변**

선택한 범위에 변경이 없으면 ‘선택한 범위에 변경 사항이 없습니다’라고 표시하고, API 요청 0회와 종료 코드 0으로 끝납니다. 예를 들어 파일을 수정만 하고 `git add`를 하지 않으면 `--scope staged`에서 전체 변경 1개, 선택 0개가 됩니다. 설명할 변경이 없다는 정상 결과이므로 키를 검사하거나 모델에 요약을 요청할 필요가 없습니다.

**시연과 결과 해설**　[demo.py 82–83행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L82-L83)

```powershell
.\demo.ps1 1-4
```

**실행 결과 읽는 법**　빈 저장소에서 변경 0개, 요청 0회, 종료 0을 확인한다.

<details>
<summary>1-4 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 1-4  변경 없음 ===
> main.py commit
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 0개 변경, 0개 선택 (all)
[INFO] 선택한 범위에 변경 사항이 없습니다.
[INFO] AI API 요청 시도: 0회
[시연] CLI 종료 코드 0
```

</details>

| 입력 상태 | 코드에서 판단하는 조건 | 결과 |
| --- | --- | --- |
| 깨끗한 작업 트리 | `read_status()`가 빈 변경 목록을 반환합니다. [git_changes.py 85–92행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L85-L92) | 변경 0개, 선택 0개 |
| 수정 후 아직 `git add`를 하지 않음 | `--scope staged`에서 `change.staged`가 거짓인 항목을 제외합니다. [git_changes.py 19–25행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L19-L25) [main.py 49–55행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L49-L55) | 변경 1개, 선택 0개 |
| 제외 대상인 `.env`만 변경 | 선택 후 `build_context`에서 경로를 제외해 `files`가 비게 됩니다. [git_changes.py 95–104행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L95-L104) [main.py 68–70행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L68-L70) | ‘전송할 수 있는 변경 파일이 없습니다’ |

앞의 두 경우는 `if not selected`에서, 마지막 경우는 전송 대상 검사에서 끝납니다. 세 경우 모두 종료 0과 요청 0회입니다. 테스트는 요청 함수가 호출되면 곧바로 실패하도록 설정해 실제 조기 종료까지 확인합니다. [tests/test_cli.py 94–99행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/tests/test_cli.py#L94-L99) [tests/test_cli.py 218–224행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/tests/test_cli.py#L218-L224)

**꼬리질문　파일이 있는데도 0회라면 두 메시지를 어떻게 구별하나요?**

‘선택한 범위에 변경 사항이 없습니다’는 Git 범위 선택에서 끝난 경우입니다. ‘전송할 수 있는 변경 파일이 없습니다’는 선택한 파일이 있었지만 경로나 내용을 검사한 뒤 대상이 사라진 경우입니다. 전자는 스테이징 상태를, 후자는 제외 사유를 살핍니다.

**관련 코드와 테스트**　[선택한 범위 검사 · main.py L49–55](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L49-L55) · [제외 후 빈 입력 · main.py L65–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L65-L70) · [요청 차단 검사 · tests/test_cli.py L94–99](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L94-L99)

<details>
<summary>핵심 코드 펼치기 · 변경 없음</summary>

```python
branch, changes = read_status()
selected = changes if args.scope == "all" else [change for change in changes if change.staged]
print(f"[INFO] 현재 브랜치: {sanitize(branch, api_key, args.safe_mode)}")
print(f"[INFO] Git status 수집 완료: {len(changes)}개 변경, {len(selected)}개 선택 ({args.scope})")
if not selected:
    print("[INFO] 선택한 범위에 변경 사항이 없습니다.")
    return 0
```

</details>

<a id="q1-5"></a>

### 1-5. PR 본문에 세 섹션과 최소 한 개의 불릿을 어떻게 보장하나요?

**발표용 답변**

모델에는 Why에 변경 배경, What에 수정 내용, How to Test에 확인 절차를 각각 문장 1–3개로 요청합니다. Python은 세 목록을 이 순서로 읽고, 공백과 기존 목록 기호를 정리한 다음 각 문장 앞에 하이픈을 붙입니다. 문장이 하나도 남지 않은 절이 있으면 그 이름을 표시하고 출력을 중단합니다. 예를 들어 Why에 하이픈만 있으면 오류가 나고, 내용이 있다면 그 이유가 실제 작업 동기와 맞는지는 제가 확인합니다.

**시연과 결과 해설**　[demo.py 59–71행](https://github.com/hollith7-web/ai-gitgen/blob/73fd4b002486e77e3737bec509dce289ea9aceb0/demo.py#L59-L71)

```powershell
.\demo.ps1 1-5
```

**실행 결과 읽는 법**　처음 세 줄은 Sonnet이 생성한 PR의 불릿 개수다. 그 뒤에는 시연 코드가 별도로 넣은 Why 값과 검증 함수가 실제로 발생시킨 예외를 표시한다. 공백과 기호를 제거하면 문장이 0개라서 함수가 DraftError를 발생시킨다. 데모는 이 예외를 잡아 이름과 메시지를 출력하고 다음 문항으로 진행한다.

<details>
<summary>1-5 실제 터미널 출력 펼치기 · 기존 Sonnet 응답으로 재검증</summary>

```text
=== 1-5  PR 필수 불릿 ===
[같은 실행에서 받은 Sonnet 응답 재사용 · 추가 요청 0회]
Why 불릿 2개
What 불릿 3개
How to Test 불릿 3개
[검증용 입력] Why = [" ", "-"]
[검증 거부] DraftError: 응답의 Why에 비어 있지 않은 불릿이 필요합니다.
```

</details>

1. **헤더를 결정합니다.** `PR_SECTIONS`에는 응답 키와 사람이 읽는 제목이 쌍으로 들어갑니다. 예를 들어 `how_to_test`는 화면에서 `How to Test`로 바뀝니다. `render`는 이 튜플 순서대로 순회합니다. [draft.py 8–11행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L8-L11) [draft.py 110–113행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L110-L113)
2. **목록을 검사합니다.** `["* 변경", " ", "2. 경로 확인"]`은 기존 기호와 빈 항목을 정리한 뒤 두 줄로 출력됩니다. 문자열 하나나 숫자가 섞인 배열은 자료형 오류입니다. [draft.py 80–88행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L80-L88)
3. **내용을 확인합니다.** 비어 있지 않은 문장이 네 개면 앞 세 개를 출력합니다. `[" ", "-"]`처럼 남는 문장이 없으면 `DraftError`가 납니다. 1-5는 실제 응답을 보여준 뒤 빈 목록 검사를 별도로 실행합니다. [draft.py 89–91행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L89-L91) [demo.py 59–71행](https://github.com/hollith7-web/ai-gitgen/blob/73fd4b002486e77e3737bec509dce289ea9aceb0/demo.py#L59-L71)

완성된 결과는 `render`가 성공한 뒤에만 출력됩니다. 그래서 마지막 절이 잘못된 경우에도 중간까지 만들어진 PR을 성공 결과로 보여주지 않습니다. [main.py 87–93행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L87-L93)

**꼬리질문　모델이 목록 기호만 내보내거나 순서를 바꾸면 어떻게 되나요?**

배열에 ‘-’와 공백만 있으면 기호를 걷어낸 뒤 항목이 0개가 되어 DraftError가 발생합니다. 유효한 항목이 네 개면 앞의 세 개만 씁니다. 응답 객체의 키 순서와 관계없이 PR_SECTIONS를 순회하므로 Why 다음에는 항상 What이 옵니다.

**관련 코드와 테스트**　[불릿 정리 · draft.py L83–91](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L83-L91) · [헤더 순서 · draft.py L107–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L107-L114) · [비어 있는 Why 검사 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

<details>
<summary>핵심 코드 펼치기 · PR 세 섹션</summary>

```python
items = []
for item in value:
    line = one_line(sanitize(item, api_key, safe_mode))
    line = re.sub(r"^(?:(?:[-*+#]+|\d+[.)])(?:\s+|$))+", "", line).strip()
    if line:
        items.append(f"- {line}")
if not items:
    raise DraftError(f"응답의 {label}에 비어 있지 않은 불릿이 필요합니다.")
return "\n".join(items[:3])
```

</details>

<a id="q1-6"></a>

### 1-6. temperature 또는 max_tokens를 바꿔 출력 길이와 디테일 차이를 어떻게 재현하나요?

**발표용 답변**

같은 변경과 모델, 배경을 유지하고 온도는 0.2로 고정한 채 출력 상한만 64와 800으로 바꿉니다. 먼저 응답이 끝까지 왔는지 확인합니다. 둘 다 완성됐다면 불릿 수와 파일명·명령·기대 결과가 얼마나 구체적으로 들어갔는지 비교합니다. Sonnet 4 실측에서 800은 두 초안을 완성했고 64는 출력 한도에 도달했습니다. 이 사례에서는 완성 여부를 비교할 수 있었습니다.

**시연과 결과 해설**　[demo.py 70–73행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L70-L73)

```powershell
.\demo.ps1 1-6
```

**실행 결과 읽는 법**　전체 실행에서 먼저 받은 800토큰 응답의 PR과 추가 요청한 64토큰 결과다. 64에서 출력이 끊겨 CLI 종료 1이 나왔다. 데모는 이 한도 오류를 비교 결과로 처리해 다음 문항으로 진행한다.

<details>
<summary>1-6 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 1-6  출력 토큰 상한 비교 ===
[같은 실행에서 받은 Sonnet 응답 재사용 · 추가 요청 0회]
800 토큰 요청 결과를 기준으로 같은 입력의 상한만 64로 변경합니다.

README 추가: 프로젝트 개요 및 테스트 명령어 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 찾기 쉽게 하기 위해 README에 명시하여 개발자 경험 개선
- 새로운 기여자가 프로젝트 구조와 테스트 방법을 빠르게 파악할 수 있도록 지원

## What
- README.md 파일 신규 생성
- 프로젝트 제목 '테스트' 추가
- unittest discover 명령어를 이용한 테스트 실행 방법 문서화

## How to Test
- README.md 파일이 프로젝트 루트에 정상적으로 생성되었는지 확인
- 문서에 기재된 'python -m unittest discover -s tests' 명령어를 실행하여 테스트가 정상 작동하는지 검증
- README 내용이 명확하고 오타가 없는지 검토
----------------------

[실제 요청] Codyssey · claude-sonnet-4 · temperature 0.2 · max_tokens 64
> main.py all --model claude-sonnet-4 --temperature 0.2 --max-tokens 64 --scope staged --context 동료가 테스트 명령을 찾기 쉽게 README에 추가함
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[ERROR] 응답이 출력 한도에서 끊겼습니다. --max-tokens를 늘려 다시 실행하세요.
[INFO] AI API 요청 시도: 1회
[시연] CLI 종료 코드 1
```

</details>

**실제 비교 조건**　전체 시연은 all, 개별 1-6은 pr로 실행한다. 각 비교에서 온도 0.2, 모델, 스테이징한 README와 배경은 동일하다. 800에서 먼저 완성된 결과를 확인하고 64로 다시 요청한다. 두 응답이 모두 완료된 경우에만 불릿 수와 구체적인 검증 방법을 비교한다. [demo.py 42–47행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L42-L47) · [demo.py 70–73행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L70-L73)

**스테이징한 변경이 있을 때 전송 전 설정을 비교하는 명령**

```sh
python -X utf8 main.py pr --scope staged -temperature 0.2 -max-tokens 64 --preview
python -X utf8 main.py pr --scope staged -temperature 0.2 -max-tokens 800 --preview
```

**꼬리질문　두 실행의 차이를 어떤 기준으로 기록하나요?**

먼저 두 결과가 모두 완성됐는지 확인합니다. 둘 다 성공했다면 What의 구체적인 변경 수, How to Test의 실행 가능한 명령과 기대 결과 수를 적습니다. 한쪽이 잘렸다면 완성 여부만 비교합니다. 한 쌍의 결과로 온도 효과를 일반화하기 어려워 입력과 설정도 함께 남깁니다.

**관련 코드와 테스트**　[요청에 들어가는 값 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [서버가 받은 설정 · tests/test_cli.py L240–251](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L251) · [한도 도달 응답 · tests/test_cli.py L275–288](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L288)

<details>
<summary>핵심 코드 펼치기 · 옵션 비교</summary>

```python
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
```

</details>

<a id="q1-7"></a>

### 1-7. 커밋과 PR의 길이·형식 규칙을 어떤 값으로 검사하나요?

**발표용 답변**

Python이 제목을 한 줄로 정리하고 접두사까지 포함해 길이를 셉니다. 커밋은 51–72자에서 안내만 하고 72자를 넘으면 줄입니다. PR 제목은 80자를 넘으면 줄입니다. 두 경우 모두 말줄임표까지 상한에 포함합니다. PR 본문은 Why·What·How to Test 순서로 각각 유효한 불릿 1–3개를 출력하고, 비어 있는 절이 있으면 오류를 냅니다.

**시연과 결과 해설**　[demo.py 105–139행](https://github.com/hollith7-web/ai-gitgen/blob/5e41dd4c400efb3e86b67578b10be2c34f067844/demo.py#L105-L139)

```powershell
.\demo.ps1 1-7
```

**어떻게 줄이나요?**　먼저 공백과 줄바꿈을 정리하고 기존 유형 표시를 제거한다. 새 접두사의 길이를 상한에서 빼고, 본문이 남은 칸보다 길 때만 말줄임표 한 자를 추가로 확보한다. 잘라 둔 후보의 마지막 공백 앞까지 남겼을 때 접두사를 뺀 가용 길이의 75% 이상이면 그 단어 경계에서 끝낸다. 그보다 짧아지면 확보한 칸만큼 자른다. [실제 자르기 함수](https://github.com/hollith7-web/ai-gitgen/blob/main/draft.py#L63-L77)

**같은 100자라도 공백 위치에 따라 달라진다.** 접두사 `docs: `는 여섯 자리다. 공백 없이 ‘가’만 100개라면 커밋은 65개, PR은 73개를 남기고 끝에 …을 붙인다. 반면 ‘가’ 50개, 공백 한 개, ‘나’ 60개를 넣으면 커밋은 50자가 가용 66칸의 75%인 49.5 이상이므로 공백 앞에서 멈춰 총 57자가 된다. PR은 50자가 가용 74칸의 75%인 55.5에 못 미쳐 총 80자까지 쓴다.

**줄인 뒤에도 상한을 넘으면 어떻게 되나요?**　일반 CLI는 처음부터 접두사와 말줄임표를 포함해 상한 안에 들어가도록 계산한다. 제목을 돌려받은 뒤 다시 자르거나 재생성하는 단계는 없다. 만약 자르기 함수의 버그로 긴 제목이 반환되면 일반 출력 단계는 그 제목을 그대로 표시할 수 있다. [일반 출력 경로](https://github.com/hollith7-web/ai-gitgen/blob/main/draft.py#L104-L114)

**시연에서는 결과를 별도로 검사한다.** 실제 Sonnet 제목을 보여준 뒤 같은 출력 함수에 검사용 100자 원문을 넣는다. 상한을 넘으면 초과 글자 수와 함께 실패로 중단한다. 상한 안이어도 기대한 접두사·본문·말줄임표가 다르면 실패한다. 별도 검증에서 73자 커밋과 81자 PR을 강제로 반환시켜 두 경우 모두 ‘상한을 1자 초과했습니다’가 나오는 것을 확인했다.

<details>
<summary>1-7 실제 출력 펼치기 · 기존 Sonnet 응답과 100자 원문 비교</summary>

```text
=== 1-7  제목 길이 제한 ===
[같은 실행에서 받은 Sonnet 응답 재사용 · 추가 요청 0회]

[Sonnet 초안] 터미널에 출력된 제목 길이 확인
커밋 제목 (24/72자)  README 추가: 테스트 실행 방법 문서화
PR 제목 (31/80자)  README 추가: 프로젝트 개요 및 테스트 명령어 안내

[길이 초과 검사] ‘가’를 100번 반복한 검사용 제목을 두 제목에 똑같이 넣습니다.
실제 출력 함수 render()에 docs 유형을 지정합니다. 추가 API 요청은 0회입니다.
입력 원문 (100자)  가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가
상한에서 접두사와 … 자리를 먼저 뺍니다. 이번 원문은 공백이 없어 남은 칸만큼 자릅니다.

[커밋 제목] 최대 72자
기대값  접두사 'docs: ' 6자 + 본문 65자 + 말줄임표 1자
실제 출력 (72자)  docs: 가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가…
[통과] 원문에서 35자를 덜어내고 끝에 …을 붙여 총 72자입니다.

[PR 제목] 최대 80자
기대값  접두사 'docs: ' 6자 + 본문 73자 + 말줄임표 1자
실제 출력 (80자)  docs: 가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가…
[통과] 원문에서 27자를 덜어내고 끝에 …을 붙여 총 80자입니다.
[통과] 커밋 제목이 권장 길이 50자를 넘어 안내 조건도 충족했습니다.
```

</details>

| 입력 예시 | 출력과 이유 | 코드 |
| --- | --- | --- |
| 커밋 최종 길이 50자와 51자 | `len(commit) > 50`이므로 51자부터 안내가 나옵니다. 51자 제목도 그대로 사용할 수 있습니다. | [draft.py 104–107행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L104-L107) [main.py 89–92행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L89-L92) |
| 공백 없는 100자와 `docs: ` | 접두사 6자와 말줄임표 1자를 빼면 커밋 65자, PR 73자를 내용에 쓸 수 있습니다. 합치면 72자와 80자입니다. | [draft.py 72–77행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L72-L77) [demo.py 105–139행](https://github.com/hollith7-web/ai-gitgen/blob/5e41dd4c400efb3e86b67578b10be2c34f067844/demo.py#L105-L139) |
| 제목 중간의 개행·여러 공백 | `split()`으로 낱말을 나누고 공백 한 개로 다시 붙입니다. 터미널 너비 때문에 보이는 줄바꿈과 실제 개행을 구별합니다. | [draft.py 59–66행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L59-L66) |
| 본문 배열에 유효한 문장이 네 개 | 정리한 앞 세 개를 출력합니다. 유효한 문장이 하나도 없으면 해당 절에서 중단합니다. | [draft.py 80–91행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L80-L91) |

길이는 Python `len`으로 센 문자열 길이입니다. 터미널에서 한글이 차지하는 화면 폭이나 모델이 사용하는 토큰 수와 단위가 다릅니다.

**직접 확인하는 명령**

```sh
python -m unittest discover -s tests -k render_enforces_titles
```

**꼬리질문　fix: 접두사가 있으면 본문은 몇 자까지 들어가나요?**

공백을 포함한 접두사가 5자이므로 커밋 제목 72자에서 67자가 남습니다. 내용이 그보다 길면 말줄임표 한 자를 확보해 최대 66자를 담고 단어 경계에서 더 짧게 자를 수 있습니다. 최종 길이가 50자면 안내가 없고 51자부터 안내합니다.

**관련 코드와 테스트**　[접두사와 말줄임표 · draft.py L70–77](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L70-L77) · [제목별 상한 · draft.py L103–109](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L103-L109) · [길이와 형식 검사 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

<details>
<summary>핵심 코드 펼치기 · 길이 경계</summary>

```python
if not text:
    raise DraftError("응답의 제목에 접두사만 있습니다.")
available = limit - len(prefix)
if len(text) > available:
    head = text[:available - 1].rstrip()
    at_word = head.rsplit(" ", 1)[0]
    text = (at_word if len(at_word) >= available * 0.75 else head) + "…"
return prefix + text
```

</details>

## 항목 2 · 설계와 오류 처리

<a id="q2-1"></a>

### 2-1. Git 수집과 AI API 호출을 왜 분리했나요?

**발표용 답변**

변경이 빠진 원인이 Git 수집에 있는지 API 요청에 있는지 따로 확인할 수 있도록 분리했습니다. `git_changes.py`가 상태와 패치를 수집하고 민감정보를 가려 `context.data`에 담습니다. `ai_api.py`는 이 자료를 JSON으로 전송하고 응답을 읽습니다. 예를 들어 새 파일이 요약에서 빠졌다면 먼저 `--preview`에서 파일과 추가된 줄을 찾습니다. 이렇게 하면 외부 호출 없이 수집 단계부터 점검할 수 있습니다.

**상세 설명과 코드 근거**

**같은 파일을 두 번 수정한 경우**　처음에 `hello`를 적어 `git add`한 다음 `hello again`으로 바꾸면 인덱스에는 첫 버전, 작업 트리에는 둘째 버전이 있습니다. 인덱스는 다음 커밋에 담을 파일 상태를 보관하는 곳입니다.

| 단계 | 이 예제에서 처리하는 값 | 근거 |
| --- | --- | --- |
| 상태 수집 | 새 파일이면 `AM`입니다. 첫 열 A는 인덱스에 추가, 둘째 열 M은 그 뒤 작업 트리에서 수정했다는 뜻입니다. | [git_changes.py 81–92행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L81-L92) |
| 내용 수집 | `git diff --cached`는 커밋할 변경을 읽고 `git diff`는 그 뒤의 편집을 읽습니다. `staged` 범위에서는 두 번째 패치를 생략합니다. | [git_changes.py 133–139행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L133-L139) |
| 전달 단위 구성 | 파일별 `status`, `path`, `patches`와 브랜치·배경·생략 여부를 한 객체로 묶습니다. | [git_changes.py 170–184행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L170-L184) |
| HTTP 전송 | 이 객체를 사용자 메시지에 직렬화하고 인증 헤더와 함께 POST합니다. `--preview`에서는 전송 직전에 멈춥니다. | [main.py 72–79행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L72-L79) [ai_api.py 60–83행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L60-L83) |

실제로 테스트에서는 한글과 대괄호가 들어간 파일을 스테이징한 뒤 다시 수정합니다. 두 범위에서 전송할 패치가 달라지는지와 실행 전후 Git 상태가 같은지를 확인합니다. [tests/test_cli.py 121–137행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/tests/test_cli.py#L121-L137)

**꼬리질문　새 파일 하나가 요약에서 빠졌다면 어디부터 보나요?**

먼저 status에 해당 경로가 있는지 보고, 이어 미리보기의 files와 patches를 확인합니다. 미추적 파일은 일반 diff에 나오지 않아 빈 파일과 비교하는 --no-index 경로를 탑니다. 미리보기에 패치가 있는데도 요약에서 빠졌을 때 모델의 요약 지침과 출력 항목 수를 점검합니다.

**관련 코드와 테스트**　[입력 구성 · main.py L61–65](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L61-L65) · [패치 수집 · git_changes.py L123–139](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L123-L139) · [HTTP 전송 · ai_api.py L73–95](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L73-L95)

<details>
<summary>핵심 코드 펼치기 · Git과 HTTP 분리</summary>

```python
context = build_context(branch, selected, args.scope, args.context, api_key,
                        args.safe_mode, max_files, max_lines)
safe_mode = "ON" if args.safe_mode else "OFF"
clipped = ", diff 일부 생략" if context.clipped_diff else ""
print(f"[INFO] Git diff 수집 완료: 전송 대상 {len(context.data['files'])}개, diff {context.diff_lines}줄 "
```

</details>

<a id="q2-2"></a>

### 2-2. 프롬프트 구성과 출력 포맷팅은 어떻게 나눴고 이유는 무엇인가요?

**발표용 답변**

요청 전에는 `output_schema`가 필요한 필드와 자료형을 정하고 `instructions`가 무엇을 쓸지 안내합니다. 응답 후에는 `render`가 실제 제목과 불릿을 검사해 출력합니다. 예를 들어 모델에는 ‘변경 동기가 불분명하면 확인이 필요하다고 쓰라’고 요청하고, Python은 `why` 배열이 비어 있으면 오류를 냅니다. 이렇게 나누면 작성 지침을 바꾸지 않고도 같은 응답으로 길이와 형식 검사를 반복할 수 있습니다.

**상세 설명과 코드 근거**

| 순서 | 함수가 받는 값과 돌려주는 값 | 예시 |
| --- | --- | --- |
| 1. `output_schema` | 명령과 컨벤션을 받아 필요한 JSON 필드 이름과 자료형을 기술합니다. [draft.py 18–28행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L18-L28) | `pr`은 `why`를 문자열 배열로 요구합니다. |
| 2. `instructions` | 언어·명령·필드 목록으로 작성 지시문을 만듭니다. [draft.py 31–56행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L31-L56) | 동기가 불명확하면 확인이 필요하다고 쓰도록 요청합니다. |
| 3. `request_payload` | 작성 지시문과 스키마를 `system`에 넣고 Git 자료는 `messages`에 넣습니다. [ai_api.py 60–70행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L60-L70) | 스키마는 모델에 전달하는 텍스트입니다. |
| 4. `structured_output` | HTTP 응답 JSON에서 text 블록을 모아 초안 JSON을 다시 읽습니다. [ai_api.py 38–57행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L38-L57) | 깨진 JSON은 여기서 멈춥니다. |
| 5. `render` | 초안 딕셔너리를 받아 형식을 검사하고 터미널 문자열과 길이 안내 여부를 반환합니다. [draft.py 94–114행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L94-L114) | `why`가 빈 배열이면 JSON 문법은 맞아도 불릿 검사에서 멈춥니다. |

예를 들어 헤더의 표기만 바꾸려면 `PR_SECTIONS`의 두 번째 값을 고치면 됩니다. 동기를 추측하는 문제가 있으면 배경 입력과 `instructions`를 살펴봅니다. 고정된 응답만으로도 출력 규칙을 반복 검증할 수 있습니다. [draft.py 8–11행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L8-L11) [tests/test_cli.py 307–320행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/tests/test_cli.py#L307-L320)

**꼬리질문　스키마가 있으면 잘못된 응답이 원천 차단되나요?**

이 구현은 스키마를 system 문자열에 넣어 형식을 요청합니다. 응답은 바깥 JSON에서 text 블록을 모으고 안쪽 JSON을 다시 읽습니다. 문법 오류는 API 응답 처리에서, 제목이나 배열 값의 문제는 렌더러에서 발견합니다. 예를 들어 빈 why 배열은 유효한 JSON이지만 PR로 출력할 수 없습니다.

**관련 코드와 테스트**　[출력 스키마 · draft.py L18–28](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L18-L28) · [스키마를 담는 위치 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [최종 출력 · draft.py L94–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L94-L114)

<details>
<summary>핵심 코드 펼치기 · 프롬프트와 렌더링</summary>

```python
def output_schema(command: str, convention: str) -> dict:
    fields = {"summary": BULLETS}
    if command in {"commit", "all"}:
        fields["commit_title"] = STRING
    if command in {"pr", "all"}:
        fields["pr_title"] = STRING
        fields.update({key: BULLETS for key, _ in PR_SECTIONS})
    if convention == "conventional":
        fields["change_type"] = {"type": "string", "enum": list(COMMIT_TYPES)}
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}
```

</details>

<a id="q2-3"></a>

### 2-3. 모델·온도·토큰을 왜 CLI 옵션으로 노출했나요?

**발표용 답변**

코드를 고치지 않고 동료와 실행 조건을 공유하거나 한 값씩 바꿔 실험할 수 있게 했습니다. 기본 모델은 `claude-sonnet-4`, 표현의 변동성에 영향을 주는 온도는 0.2, 응답의 최대 토큰 수는 800입니다. 예를 들어 `--max-tokens 1200`만 붙이면 그 실행에서만 상한이 바뀝니다. 동료와 같은 결과를 비교하려면 모델 설정 외에 변경 파일 버전과 배경 설명도 맞춰야 합니다.

**상세 설명과 코드 근거**

**기본값을 보여 달라고 하면** `main.py`의 `parser()`에서 아래 세 줄을 연다. 각 줄의 `default=`가 옵션을 생략했을 때 적용되는 값이다. `help=`는 도움말에 표시하는 설명이다.

| 옵션 | 기본값을 정하는 코드 | 한 번만 바꾸는 예 | 요청 본문 |
| --- | --- | --- | --- |
| 모델 | [main.py 16행](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L16) · `default="claude-sonnet-4"` | `--model` 뒤에 사용 가능한 모델 ID 지정 | [model](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L63) |
| 온도 | [main.py 17행](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L17) · `default=0.2` | `--temperature 0.3` | [temperature](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L64) |
| 출력 상한 | [main.py 18행](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L18) · `default=800` | `--max-tokens 1200` | [max_tokens](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L65) |

저장소 루트에서 다음 두 줄을 실행하면 기본 설정과 변경한 설정을 차례로 확인할 수 있다. Git 변경과 API 키가 없어도 되며 요청은 0회다.

```powershell
python -c "from main import parser; a = parser().parse_args(['all']); print(a.model, a.temperature, a.max_tokens)"
python -c "from main import parser; a = parser().parse_args(['all','--temperature','0.3','--max-tokens','1200']); print(a.model, a.temperature, a.max_tokens)"
```

```text
claude-sonnet-4 0.2 800
claude-sonnet-4 0.3 1200
```

세 옵션은 모델 이름을 문자열, 온도를 실수, 토큰 상한을 정수로 받습니다. [main.py 15–18행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L15-L18)

**실험을 재현하는 순서**　먼저 같은 파일 버전과 `--scope`, `--context`, 언어, 컨벤션을 고정합니다. 다음에는 `--preview`로 요청 본문의 세 값을 확인합니다. 토큰 영향을 볼 때는 모델과 온도를 그대로 두고 상한만 조정합니다. 비교 기록에는 생성 성공 여부, 필수 절 개수, diff와 일치한 변경 내용을 남깁니다. [main.py 19–27행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L19-L27) [main.py 72–79행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L72-L79)

위의 두 명령은 파서가 값을 어떻게 읽는지 보여 줍니다. 실제 HTTP 전송까지 검증하는 테스트는 별도로 `fixture-model`, `0.3`, `500`을 전달한 뒤 로컬 서버가 받은 세 값과 비교합니다. 이 테스트에서 모델 이름은 전송 검사용 예시입니다. [tests/test_cli.py 240–250행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/tests/test_cli.py#L240-L250)

**꼬리질문　잘못 입력한 설정도 API 사용량을 소모하나요?**

온도 1.2나 토큰 상한 8은 CLI의 범위 검사에서 종료 코드 2로 끝납니다. 이 검사는 Git 수집과 요청 횟수 기록보다 앞에 있어 요청 로그가 없어도 정상입니다. 모델 이름의 사용 권한처럼 서버가 판단할 사항은 전송 후 오류로 확인합니다.

**관련 코드와 테스트**　[옵션 범위 검사 · main.py L37–42](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L37-L42) · [요청 조립 · main.py L72–75](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L72-L75) · [전달값 단언 · tests/test_cli.py L240–250](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L250)

<details>
<summary>핵심 코드 펼치기 · 실험 재현</summary>

```python
if not 0 <= args.temperature <= 1:
    cli.error("--temperature는 0~1 사이여야 합니다.")
if not 16 <= args.max_tokens <= 4096:
    cli.error("--max-tokens는 16~4096 사이여야 합니다.")
if not 1 <= max_files <= files_limit or not 1 <= max_lines <= lines_limit:
    cli.error(f"현재 모드에서 --max-files는 1~{files_limit}, --max-lines는 1~{lines_limit} 사이여야 합니다.")
```

</details>

<a id="q2-4"></a>

### 2-4. 옵션, Git, API 키, 서버 응답과 네트워크 오류를 어떻게 구분하고 왜 그렇게 했나요?

**발표용 답변**

먼저 **종료 코드와 요청이 서버에 도착했는지**를 함께 봅니다. 옵션에 잘못된 값이 들어오면 인자 검사에서 종료 코드 2로 끝납니다. Git 위치나 키 설정에 문제가 있으면 전송 전에 코드 1로 끝납니다. 서버가 요청을 받은 뒤 실패해도 종료 코드는 1이므로 이때는 HTTP 상태, 응답 내용, 대기 시간으로 원인을 좁힙니다. 예를 들어 키가 비어 있으면 요청 자체가 없고, 등록되지 않은 키를 보내면 서버가 401을 돌려줍니다. 두 경우에 사용자가 확인할 것이 다르기 때문에 오류 문구도 나눴습니다.

**PowerShell 시연**

```powershell
.\demo.ps1 2-4 -Pause
```

Enter를 누르면 다음 사례로 넘어간다. 한 번에 출력하려면 `-Pause`를 뺀다. Python으로는 `python demo.py 2-4 --pause`를 실행한다.

임시 Git 저장소에 README를 스테이징하고 실제 CLI 진입 함수 `main.main()`에 각 인자를 전달한다. 시연 중에만 요청 주소를 이 PC의 `127.0.0.1`로 바꾸고 테스트 키를 쓴다. **Codyssey 외부 호출은 0회**다. 실제 계정 한도를 소진하거나 서비스 장애를 기다릴 필요 없이 같은 실패를 반복할 수 있다. 생성 문항의 Sonnet 호출은 그대로 유지한다.

| 번호 | 일부러 만든 문제 | 관찰한 결과 | CLI 종료 코드 / 건별 서버 수신 |
| --- | --- | --- | --- |
| 01 | 온도에 1.2 입력 | 허용 범위 0~1 초과 | 2 / 0회 |
| 02 | 토큰 수에 `abc` 입력 | 정수로 변환할 수 없어 인자 파싱 중단 | 2 / 0회 |
| 03 | 토큰 수에 8 입력 | 정수 변환은 성공했지만 최솟값 16 미달 | 2 / 0회 |
| 04 | 안전 모드에서 파일 상한을 11로 설정 | 파일 수 허용 범위 1~10 안내 | 2 / 0회 |
| 05 | 저장소 하위 폴더에서 실행 | Git 루트에서 실행하라는 안내 | 1 / 0회 |
| 06 | 변경이 있는 상태에서 키를 비움 | 환경변수 설정 안내 | 1 / 0회 |
| 07 | 키 중간에 공백 삽입 | 키 문자 검사에서 거부 | 1 / 0회 |
| 08 | 서버에 등록되지 않은 테스트 키 전송 | 401 인증 실패 | 1 / 1회 |
| 09 | 유효한 키로 `restricted-model` 요청 | 403 접근 권한 부족 | 1 / 1회 |
| 10 | 목록에 없는 `unknown-model` 요청 | 404 모델 또는 경로 확인 안내 | 1 / 1회 |
| 11 | 허용 1회, 사용 1회로 설정하고 추가 요청 | 429 사용 한도 도달 | 1 / 1회 |
| 12 | 서버를 점검 상태로 설정 | 503 일시적 처리 실패 | 1 / 1회 |
| 13 | 응답의 text에 여는 중괄호 하나만 넣음 | HTTP 200 수신 후 초안 JSON 해석 실패 | 1 / 1회 |
| 14 | 상한 64로 요청하고 서버가 `stop_reason=max_tokens` 반환 | HTTP 200 수신 후 출력 중단 안내 | 1 / 1회 |
| 15 | 대기 한도를 0.3초로 줄이고 서버에서 1초 대기 | 요청 도착 후 응답 대기 시간 초과 | 1 / 1회 |

**발표 중 짚을 차이**

- **08과 11**에서 서버는 먼저 요청 헤더의 키를 확인한다. 08은 테스트 키가 일치하지 않아 즉시 거절한다. 11은 인증을 통과한 뒤 사용량이 허용량 이상이어서 거절한다. 실제 429는 요청 빈도 제한일 수도 있다. 이번에 설정한 원인은 사용 한도다.
- **13과 14**에서 HTTP 200은 응답을 전달했다는 뜻이다. 13은 외부 응답 JSON은 정상이지만 안쪽 초안을 읽을 수 없다. 14는 중단 사유를 읽어서 실패한다. 길이만 보고 잘렸다고 추정하지 않는다. 실제 Sonnet의 중단 여부는 1-6에서 확인한다.
- **15**에서 서버는 요청을 이미 받았다. 응답을 못 받았다고 자동으로 한 번 더 보내면 중복 처리될 수 있다. 실제 CLI의 대기 설정은 45초이며 시연 종료 후 원래 설정으로 돌아간다.

**출력 읽는 법**　‘서버 관찰’은 로컬 서버에서 확인한 내용이고 ‘CLI 출력’은 프로그램이 출력한 오류 줄이다. ‘해결 방법’은 발표를 위해 시연 파일이 덧붙인 안내다. 각 사례의 오류 문구 일부, 종료 코드, 서버 수신 횟수를 검사한다. 15건이 모두 일치하면 시연 프로그램 자체는 성공으로 종료한다.

[서버의 키·모델·한도 검사](https://github.com/hollith7-web/ai-gitgen/blob/934655f5aa4db8d748895acb22db6af6105b0fb6/demo_errors.py#L22-L47) · [로컬 주소 설정과 정리](https://github.com/hollith7-web/ai-gitgen/blob/934655f5aa4db8d748895acb22db6af6105b0fb6/demo_errors.py#L59-L71) · [CLI 실행과 결과 검증](https://github.com/hollith7-web/ai-gitgen/blob/934655f5aa4db8d748895acb22db6af6105b0fb6/demo_errors.py#L85-L114) · [15개 입력과 해결 방법](https://github.com/hollith7-web/ai-gitgen/blob/934655f5aa4db8d748895acb22db6af6105b0fb6/demo_errors.py#L116-L153)

<details>
<summary>2-4 PowerShell 실행 기록 펼치기 · 오류 15건과 해결 방법</summary>

```text
=== 2-4  옵션·Git·인증·서버·응답 오류 ===
임시 저장소와 PC 내부 HTTP 서버 사용 | 테스트 키만 사용 | 외부 API 0회
각 사례에서 CLI가 실제로 거부한 이유, 요청 횟수, 종료 코드를 확인합니다.

▶ 옵션 검사 | 값의 자료형과 허용 범위를 확인합니다.

[01] 온도 범위 초과 · 허용 0~1에 1.2 입력
실행 조건  main.py pr --temperature 1.2
서버 관찰  요청 수신 전 종료
CLI 출력  main.py: error: --temperature는 0~1 사이여야 합니다.
결과       종료 코드 2 | 로컬 서버 수신 0회
해결 방법  예: --temperature 0.2

[02] 토큰 상한에 정수 대신 문자열 입력
실행 조건  main.py pr --max-tokens abc
서버 관찰  요청 수신 전 종료
CLI 출력  main.py: error: argument -max-tokens/--max-tokens: invalid int value: 'abc'
결과       종료 코드 2 | 로컬 서버 수신 0회
해결 방법  예: --max-tokens 800

[03] 토큰 상한이 최소 16보다 작은 8
실행 조건  main.py pr --max-tokens 8
서버 관찰  요청 수신 전 종료
CLI 출력  main.py: error: --max-tokens는 16~4096 사이여야 합니다.
결과       종료 코드 2 | 로컬 서버 수신 0회
해결 방법  16~4096 사이 정수를 선택합니다.

[04] 안전 모드 파일 한도 10개 초과
실행 조건  main.py pr --max-files 11
서버 관찰  요청 수신 전 종료
CLI 출력  main.py: error: 현재 모드에서 --max-files는 1~10, --max-lines는 1~200 사이여야 합니다.
결과       종료 코드 2 | 로컬 서버 수신 0회
해결 방법  검토할 파일을 좁히고 --max-files 10 이하로 설정합니다.

▶ 실행 환경 | Git 위치와 키를 전송 전에 검사합니다.

[05] Git 루트 아래 nested 폴더에서 실행
실행 조건  main.py pr
서버 관찰  요청 수신 전 종료
CLI 출력  [ERROR] Git 저장소의 루트 디렉터리에서 실행하세요.
결과       종료 코드 1 | 로컬 서버 수신 0회
해결 방법  저장소 최상위 폴더로 이동합니다.

[06] 변경 파일은 있지만 키를 비워 둠
실행 조건  main.py pr
서버 관찰  요청 수신 전 종료
CLI 출력  [ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다. 설정 방법은 README.md를 확인하세요.
결과       종료 코드 1 | 로컬 서버 수신 0회
해결 방법  현재 터미널에서 AI_API_KEY를 설정합니다.

[07] 키 중간에 공백 삽입
실행 조건  main.py pr
서버 관찰  요청 수신 전 종료
CLI 출력  [ERROR] AI_API_KEY에 공백이나 허용되지 않는 문자가 있습니다.
결과       종료 코드 1 | 로컬 서버 수신 0회
해결 방법  키의 복사 범위를 확인합니다.

▶ HTTP 오류 | 서버가 요청을 받고 거절한 이유를 비교합니다.

[08] 형식은 맞지만 서버에 등록되지 않은 테스트 키 전송
실행 조건  main.py pr
서버 관찰  등록된 테스트 키와 불일치 → HTTP 401
CLI 출력  [ERROR] API 요청 실패 (HTTP 401). 인증 실패. AI_API_KEY가 유효한 Codyssey 가상 키인지 확인하세요.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  발급된 키가 유효한지 확인합니다.

[09] 유효한 테스트 키로 권한이 없는 모델 요청
실행 조건  main.py pr --model restricted-model
서버 관찰  키 인증 성공, 해당 모델 사용 권한 없음 → HTTP 403
CLI 출력  [ERROR] API 요청 실패 (HTTP 403). 프로젝트 또는 모델에 접근할 권한이 없습니다.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  키의 모델 접근 권한을 확인합니다.

[10] 서버 목록에 없는 모델 이름 입력
실행 조건  main.py pr --model unknown-model
서버 관찰  요청한 모델 ID가 서버 목록에 없음 → HTTP 404
CLI 출력  [ERROR] API 요청 실패 (HTTP 404). 지정한 모델 또는 API 경로를 찾을 수 없습니다. 콘솔에서 모델 ID와 주소를 확인하세요.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  콘솔의 모델 ID와 요청 경로를 확인합니다.

[11] 테스트 서버 한도를 1회로 정하고 이미 1회 사용한 상태에서 요청
실행 조건  main.py pr
서버 관찰  인증 성공, 사용 1회 / 허용 1회 → HTTP 429
CLI 출력  [ERROR] API 요청 실패 (HTTP 429). 요청 빈도 제한 또는 API 사용 한도에 도달했습니다.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  남은 사용량과 요청 빈도 제한을 확인한 뒤 재시도합니다.

[12] 테스트 서버를 점검 상태로 설정
실행 조건  main.py pr
서버 관찰  서비스 점검 상태 → HTTP 503
CLI 출력  [ERROR] API 요청 실패 (HTTP 503). Codyssey API 서버에서 일시적으로 요청을 처리하지 못했습니다.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  서비스 복구 후 다시 실행합니다.

▶ 응답 처리 | HTTP 200이어도 초안이 완성됐는지 확인합니다.

[13] HTTP는 성공했지만 초안 JSON이 불완전함
실행 조건  main.py pr
서버 관찰  text 블록에 닫는 괄호가 빠진 JSON 전송 → HTTP 200
CLI 출력  [ERROR] API 응답에서 구조화된 JSON 초안을 읽을 수 없습니다.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  응답 본문의 JSON 형식과 필수 필드를 확인합니다.

[14] 서버가 출력 상한 도달을 보고하도록 설정
실행 조건  main.py pr --max-tokens 64
서버 관찰  stop_reason=max_tokens 반환 → HTTP 200
CLI 출력  [ERROR] 응답이 출력 한도에서 끊겼습니다. --max-tokens를 늘려 다시 실행하세요.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  상한을 늘립니다. 실제 Sonnet 비교는 1-6에서 확인합니다.

▶ 시간 초과 | 서버가 요청을 받았지만 클라이언트가 먼저 대기를 끝냅니다.

[15] 시연용 대기 한도를 0.3초로 줄이고 서버 응답을 1초 지연
실행 조건  main.py pr
서버 관찰  요청 수신 후 1초 동안 응답 보류
CLI 출력  [ERROR] API 응답 대기 시간이 초과됐습니다.
결과       종료 코드 1 | 로컬 서버 수신 1회
해결 방법  서버 상태와 네트워크를 확인합니다. 실제 CLI 기본 대기 설정은 45초입니다.

[집계] 전송 전 종료 7건 | 로컬 HTTP 요청 8회
[검증 완료] 오류 사례 15개에서 오류 원인·종료 코드·수신 횟수 일치 | 외부 API 0회
```

</details>

| 증상 | 코드에서 확인한 신호 | 다음 조치 |
| --- | --- | --- |
| 옵션 오류, 종료 2 | `argparse`가 온도 범위나 토큰 정수 범위를 검사합니다. 요청 기록이 시작되기 전입니다. [main.py 31–47행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L31-L47) | 허용 범위로 입력을 고칩니다. |
| 키 누락, 시도 0회 | `if not api_key`에서 멈춥니다. [main.py 76–87행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L76-L87) | 실행할 창에서 환경변수를 설정합니다. |
| 401·403·404 | `HTTPError.code`에 따라 인증, 권한, 모델 또는 경로 오류를 분리합니다. [ai_api.py 23–35행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L23-L35) [ai_api.py 84–86행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L84-L86) | 각각 키 유효성, 프로젝트 권한, 모델 ID와 API 주소를 확인합니다. |
| 429·5xx | 요청 빈도나 사용 한도, 서버 처리 실패를 구별합니다. [ai_api.py 23–35행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L23-L35) | 한도 또는 서비스 상태를 확인하고 다시 시도할 시점을 정합니다. |
| 대기 시간 초과·연결 실패 | `TimeoutError`와 `URLError.reason`을 구분합니다. [ai_api.py 81–94행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L81-L94) | 네트워크 연결과 프록시 설정을 점검합니다. |
| HTTP 성공 후 초안 오류 | 중단 사유, JSON 파싱, 필수 배열을 순서대로 검사합니다. [ai_api.py 38–57행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L38-L57) [draft.py 80–91행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L80-L91) | 토큰 부족이면 상한을 조정하고 빈 절이라면 해당 절의 입력 근거를 확인합니다. |

요청 직전에 횟수를 1로 기록하고 오류가 나면 재호출 없이 종료합니다. 시간 초과 시에도 서버가 이미 요청을 처리했을 수 있기 때문입니다. 이 숫자는 클라이언트가 시도한 횟수입니다. [main.py 85–99행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L85-L99)

**꼬리질문　응답 오류 본문을 모두 보여주지 않는 이유는 무엇인가요?**

서버가 입력 일부나 내부 정보를 그대로 돌려줄 수 있습니다. 상태 코드와 조치에 필요한 설명을 보여주고 원문은 출력하지 않습니다. 테스트는 가짜 오류 본문에 DO_NOT_LOG_THIS를 넣어 표준 출력과 오류 출력 어디에도 그 문구가 남지 않는지 확인합니다.

**관련 코드와 테스트**　[HTTP와 연결 오류 · ai_api.py L84–95](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L84-L95) · [상태별 안내 · ai_api.py L23–35](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L23-L35) · [오류와 정보 노출 검사 · tests/test_cli.py L275–298](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L298)

<details>
<summary>핵심 코드 펼치기 · 오류 처리</summary>

```python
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
```

</details>

## 항목 3 · AI 파라미터와 프롬프트

<a id="q3-1"></a>

### 3-1. temperature를 높이거나 낮추면 무엇이 달라지나요?

**발표용 답변**

`temperature`를 낮추면 모델이 다음 텍스트 조각인 토큰을 고를 때 확률이 높은 후보에 선택이 집중됩니다. 높이면 덜 흔한 표현도 선택될 수 있습니다. 이 도구는 커밋 제목과 PR을 일관된 어투로 쓰려고 기본값을 0.2로 정했습니다. 온도를 높여도 글이 반드시 길어지지는 않고, 낮춰도 사실 오류가 사라지지는 않습니다. 길이는 별도 규칙으로 검사하고 내용은 제가 diff와 대조합니다.

**상세 설명과 코드 근거**

**0.2는 어디서 정하나요?** [main.py 17행](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L17)의 `type=float, default=0.2`가 기본 설정이다. `--temperature 0.3`을 주면 그 실행에서만 0.3을 쓴다. [0~1 범위 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L37-L38) → [요청 함수에 전달](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L74-L75) → [JSON의 temperature 필드](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L64) 순으로 확인한다.

#### 같은 변경을 온도만 바꿔 여섯 번 요청한 결과

**이번에는 1.0의 제목이 더 짧았고, 0.2의 초안에는 원문에서 확인하기 어려운 설명이 들어갔다.** 두 온도 모두 같은 설정으로 세 번 반복했을 때 출력이 같았다. 이번 기록만으로 높은 온도에서 다양성이 늘었다고 결론 내릴 수 없다.

2026-12-16에 Codyssey로 `claude-sonnet-4`를 호출했다. 임시 저장소의 main 브랜치에서 아래 두 줄짜리 README.md를 신규 파일로 스테이징했다. 배경은 “동료가 테스트 명령을 찾기 쉽게 README에 추가함”, 명령은 `all`, 범위는 `staged`, 출력 상한은 800토큰으로 고정했다. 0.2와 1.0을 번갈아 세 쌍 요청했고 여섯 번 모두 정상 종료했다.

```diff
+# 테스트
+python -m unittest discover -s tests
```

| 온도 | 커밋 제목 | PR 제목 | Why / What / How to Test 불릿 수 | 서로 다른 CLI 출력 수 |
| --- | --- | --- | --- | --- |
| 0.2 | README 추가: 테스트 실행 방법 문서화 (24자) | README 추가: 프로젝트 개요 및 테스트 명령어 안내 (31자) | 2 / 3 / 3 | 1종 / 3회 |
| 1.0 | README에 테스트 명령어 추가 (18자) | README에 테스트 실행 방법 추가 (20자) | 1 / 2 / 3 | 1종 / 3회 |

- **근거 확인**　0.2는 제목에 ‘프로젝트 개요’를 넣고 Why에서 ‘프로젝트 구조’를 언급했다. 실제로 추가한 것은 제목과 명령 한 줄이다. 1.0의 ‘README에 테스트 명령어 추가’가 이번 변경을 더 정확히 요약한다.
- **길이와 형식**　0.2는 총 8개, 1.0은 6개 불릿을 썼다. 두 결과 모두 세 절이 있고 각 절의 항목이 1~3개다. 제목 글자 수는 공백과 기호를 포함하며 응답 토큰 수와 다르다.
- **반복성**　같은 온도의 CLI 출력 전체를 문자열로 대조했다. 동일한 결과가 반복된 이유나 서비스 내부 캐시 사용 여부는 이 기록으로 확인할 수 없다. 한 가지 diff에 대한 관측이므로 어느 설정이 항상 더 정확하거나 짧다고 일반화하지 않는다.

<details>
<summary>온도 0.2 · 3회 모두 동일한 CLI 출력 펼치기</summary>

```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README.md 파일 신규 생성으로 프로젝트 개요 및 테스트 실행 방법 문서화
- unittest discover를 이용한 테스트 명령어를 README에 명시하여 개발자 온보딩 개선

--- Commit Message ---
README 추가: 테스트 실행 방법 문서화

--- PR Title ---
README 추가: 프로젝트 개요 및 테스트 명령어 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 찾기 쉽게 하기 위해 README에 명시하여 개발자 경험 개선
- 새로운 기여자가 프로젝트 구조와 테스트 방법을 빠르게 파악할 수 있도록 지원

## What
- README.md 파일 신규 생성
- 프로젝트 제목 '테스트' 추가
- unittest discover 명령어를 이용한 테스트 실행 방법 문서화

## How to Test
- README.md 파일이 프로젝트 루트에 정상적으로 생성되었는지 확인
- 문서에 기재된 'python -m unittest discover -s tests' 명령어를 실행하여 테스트가 정상 작동하는지 검증
- README 내용이 명확하고 오타가 없는지 검토
----------------------
[INFO] AI API 요청 시도: 1회
```

</details>

<details>
<summary>온도 1.0 · 3회 모두 동일한 CLI 출력 펼치기</summary>

```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (staged)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- 새로운 README.md 파일 생성
- 테스트 실행 명령어 문서화

--- Commit Message ---
README에 테스트 명령어 추가

--- PR Title ---
README에 테스트 실행 방법 추가

--- PR Body ---
## Why
- 팀원들이 테스트 명령을 쉽게 찾고 실행할 수 있도록 하기 위함

## What
- README.md 파일 신규 생성
- unittest discover를 이용한 테스트 실행 명령어 문서화

## How to Test
- README.md 파일이 프로젝트 루트에 존재하는지 확인
- 문서에 기재된 명령어(python -m unittest discover -s tests)를 실행하여 테스트 검색 및 실행 가능 여부 확인
- README 내용이 현재 테스트 구조와 일치하는지 검토
----------------------
[INFO] AI API 요청 시도: 1회
```

</details>

**직접 비교할 때**　아래 명령은 현재 저장소의 스테이징된 내용을 실제로 전송한다. 위 예시를 재현하려면 같은 두 줄만 추가한 별도 테스트 저장소에서 실행한다. 먼저 각 명령 끝에 `--preview`를 붙여 전송 범위를 확인한다. 실제 실행은 두 명령 한 쌍당 최대 2회 사용량이 발생한다.

```powershell
$cli = (Resolve-Path .\main.py).Path  # 도구 폴더에서 먼저 실행
# 비교 대상 저장소 루트로 이동한 후 아래 두 줄 실행
python $cli all --scope staged --model claude-sonnet-4 --max-tokens 800 --context "동료가 테스트 명령을 찾기 쉽게 README에 추가함" --temperature 0.2
python $cli all --scope staged --model claude-sonnet-4 --max-tokens 800 --context "동료가 테스트 명령을 찾기 쉽게 README에 추가함" --temperature 1.0
```

#### 온도가 다음 토큰 선택에 작용하는 원리

토큰은 모델이 한 번에 선택하는 텍스트 조각이다. 단어 일부, 공백, 기호도 토큰이 될 수 있다. 모델은 앞에서 생성한 내용까지 읽고 다음 후보마다 점수를 매긴다. 일반적인 온도 샘플링은 점수를 온도 T로 나눈 뒤 softmax로 합이 1인 확률로 바꾼다. **T가 양수이면 후보 순위는 그대로지만 상위 후보에 확률이 모이는 정도가 달라진다.** 선택된 토큰이 다음 단계의 입력에 들어가므로 첫 표현의 차이가 문장 전체로 이어질 수 있다.

아래는 원리 설명을 위해 후보가 세 개뿐이라고 가정한 계산이다. 위 Sonnet 응답에서 추출한 확률이 아니다. T=1의 확률을 각각 p라고 하면 새 확률은 각 `p^(1/T)`를 세 값의 합으로 나눈 값이다.

| 온도 | 후보 A | 후보 B | 후보 C |
| --- | ---: | ---: | ---: |
| 1.0 | 50.00% | 30.00% | 20.00% |
| 0.5 | 65.79% | 23.68% | 10.53% |
| 0.2 | 91.91% | 7.15% | 0.94% |

0.2에서는 A와 B의 확률 비가 (5/3)의 5제곱인 약 12.86배가 된다. 1.0에서도 A가 여전히 가장 유력하다. 0에서는 나눗셈 공식을 적용할 수 없으며 일반적으로 최고 점수 후보를 고르는 방식으로 이해한다. [Anthropic의 온도 설명](https://platform.claude.com/docs/en/about-claude/glossary#temperature)에서도 0일 때 동일 출력이 보장되지 않는다고 안내한다.

#### 0.0001과 0은 왜 다른가요?

**양수일 때는 점수 차이를 온도로 나눈 크기가 중요하다.** 후보가 A, B 두 개라고 하자. A가 B보다 0.00001점만 높고 온도가 0.0001이면 점수 차이를 온도로 나눈 값은 0.1이다. A와 B의 선택 확률 비는 `exp(0.1) : 1`, 약 1.105 대 1이다. A의 확률은 `1.105 / (1.105 + 1)`로 약 52.5%다.

| 같은 두 후보의 선택 방법 | 결과 |
| --- | --- |
| 온도 0.0001로 확률에 따라 추첨 | A 약 52.5%, B 약 47.5% |
| 최고점의 위치를 찾는 `argmax` 사용 | A가 단독 최고점이므로 A 선택 |

0으로 나눌 수 없으므로 일반적인 구현에서는 온도 0을 별도로 처리할 수 있다. 위 표의 두 번째 줄은 그런 구현 예시다. 점수가 동점이면 동점 처리 규칙이 필요하다. 이 예시는 Claude 내부 구현이나 매번 같은 문장이 나올 것이라는 보장이 아니다.

**이 프로젝트에서 0을 입력하면** [CLI가 0을 허용](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L37-L38)하고 [요청 JSON](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/ai_api.py#L60-L70)에 `temperature`를 0.0으로 담는다. Python에서 토큰을 직접 선택하지 않는다.

**왜 기본값을 0.2로 두었나요?** 커밋과 PR은 팀원이 반복해서 읽으므로 익숙한 표현을 우선하되 다른 표현이 선택될 여지도 남겼다. 0.2는 이 목표에 맞춰 정한 시작값이다. 최적값을 찾으려면 여러 종류의 diff에서 근거 없는 설명 수, 빠진 변경 수, 사람이 수정한 문장 수를 함께 비교해야 한다.

이 프로그램은 온도를 요청에 전달하고 모델이 표현을 선택합니다. 출력 단계의 `render`에는 온도 인수가 없으므로 두 조건의 제목 상한과 절 순서는 같습니다. [main.py 72–79행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L72-L79) [main.py 87–88행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L87-L88) [draft.py 94–114행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L94-L114)

**꼬리질문　온도를 0으로 두면 테스트 결과를 지어내는 문제도 해결되나요?**

확인하지 않은 테스트 결과는 입력에서 알 수 없습니다. 낮은 온도에서도 동일한 잘못된 설명이 반복될 수 있습니다. 실제로 기본 온도 0.2에서 앞선 두 초안 모두 보고서 갱신을 놓쳤습니다. 이 경우에는 실행 결과를 입력에 보강하는 것이 우선입니다.

**관련 코드와 테스트**　[기본값과 자료형 · main.py L16–18](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L16-L18) · [모델 설정 전달 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [온도 0.3 전달 검증 · tests/test_cli.py L240–250](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L250)

<details>
<summary>핵심 코드 펼치기 · 온도</summary>

```python
cli.add_argument("-model", "--model", default="claude-sonnet-4", help="Codyssey 모델 ID (기본: claude-sonnet-4)")
cli.add_argument("-temperature", "--temperature", type=float, default=0.2, help="샘플링 온도 0~1 (기본: 0.2)")
cli.add_argument("-max-tokens", "--max-tokens", type=int, default=800, help="출력 토큰 상한 (기본: 800)")
```

</details>

<a id="q3-2"></a>

### 3-2. max_tokens는 결과물에 어떤 영향을 주며 기본값은 어떻게 정했나요?

**발표용 답변**

`max_tokens`는 한 응답에 생성할 수 있는 토큰 수의 상한입니다. `all`은 요약과 두 제목, PR 세 절, JSON 기호까지 한 응답에 담으므로 상한이 너무 작으면 마지막 절이나 닫는 괄호가 잘릴 수 있습니다. 기본값 800으로 이전 미션에서 세 차례 완성된 초안을 받았고, 그 값을 유지했습니다. 800과 4096에서 모두 500토큰으로 자연스럽게 끝났다면 어느 쪽도 상한에 걸리지 않은 것입니다. 간결하게 쓰도록 유도하는 역할은 요약과 불릿을 1–3개로 요청하는 지침이 맡습니다.

**상세 설명과 코드 근거**

**800을 정하는 곳은 [main.py 18행의 parser()](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L18)이다.** 평가 때는 아래 줄의 `default=800`을 먼저 짚는다.

```python
cli.add_argument("-max-tokens", "--max-tokens", type=int, default=800, help="출력 토큰 상한 (기본: 800)")
```

1. **입력**　`python main.py pr`처럼 옵션을 생략하면 800을 쓴다. `--max-tokens 1200`을 붙이면 그 실행에만 1200을 쓴다. Python의 `argparse`가 옵션 이름의 하이픈을 밑줄로 바꿔 `args.max_tokens`에 저장한다. [인자 해석](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L31-L33)
2. **검사**　이 도구는 정수 16~4096을 허용한다. 범위를 벗어나면 Git 수집 전에 종료 코드 2로 중단한다. [범위 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L39-L40)
3. **전송**　`request_payload(max_tokens=args.max_tokens, …)`로 넘긴 값이 요청 JSON의 `"max_tokens"`에 들어간다. [함수 호출](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L74-L75) · [요청 본문](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L60-L70)
4. **응답**　서버가 `stop_reason="max_tokens"`를 보내면 잘린 초안의 출력을 중단하고 상한을 늘리도록 안내한다. [응답 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L38-L46)

**데모에서 64도 나오는 이유**　기본값 800과 작은 상한 64의 차이를 보기 위해 두 값을 명시한다. [기본값 확인](#q2-3) · [demo.py 42–47행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L42-L47) · [demo.py 70–73행](https://github.com/hollith7-web/ai-gitgen/blob/4554c5aeab3c64dc0ab12baf5bb2aa2c914f4637/demo.py#L70-L73)

**코드에서 확인할 부분**　`max_tokens`는 모델이 한 응답에서 생성할 수 있는 토큰의 상한입니다. 예를 들어 `all`에는 요약, 커밋 제목, PR 제목, Why·What·How to Test 세 배열이 필요합니다. 사람 눈에 보이는 문장 외에 JSON의 필드명과 괄호도 출력에 포함됩니다. 상한이 작으면 마지막 절이나 닫는 괄호가 나오기 전에 응답이 끝날 수 있습니다. [draft.py 18–28행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L18-L28)

800은 기본 설정에서 완성된 응답을 확인한 값입니다. 여러 상한의 성공률을 비교해 최소치를 찾는 실험은 하지 않았습니다. [실제 세 번의 실행 기록](../README.md#실제-codyssey-실행-결과)

| 평가자가 가리키는 숫자 | 적용 대상 | 코드 |
| --- | --- | --- |
| 10개·200줄·24,000자 | 기본 안전 모드에서 보내는 파일과 diff의 범위 | [main.py 34–36행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L34-L36) [git_changes.py 142–169행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/git_changes.py#L142-L169) |
| 800토큰 | 모델 응답 전체의 생성 상한. 일찍 완성되면 더 짧게 끝납니다. | [main.py 16–18행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L16-L18) [ai_api.py 62–66행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/ai_api.py#L62-L66) |
| 72자·80자 | 응답을 받은 뒤 Python에서 검사하는 두 제목의 최종 길이 | [draft.py 104–109행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L104-L109) |

따라서 PR JSON 자체가 중단되면 토큰 상한을 점검하고, 입력에서 변경이 누락되면 `diff_truncated`와 파일 수를 봅니다. 제목만 길면 로컬 제목 처리에서 해결합니다.

**꼬리질문　응답이 끊긴 것을 JSON 파싱 실패와 어떻게 구별하나요?**

바깥 응답의 stop_reason을 먼저 읽습니다. max_tokens라면 잘린 내부 문자열을 해석하기 전에 상한 조정 안내로 끝냅니다. 정상 종료인데 내부 JSON이 깨진 경우에는 형식 오류를 안내합니다. 전자는 출력 예산을 조절하고 후자는 반환 형식을 확인해야 합니다.

**관련 코드와 테스트**　[중단 사유 확인 · ai_api.py L38–46](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L38-L46) · [허용 범위 · main.py L37–40](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L37-L40) · [잘린 JSON 처리 · tests/test_cli.py L275–288](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L288)

<details>
<summary>핵심 코드 펼치기 · 토큰 예산</summary>

```python
def structured_output(raw: bytes) -> dict:
    try:
        response = json.loads(raw)
        stop_reason = response.get("stop_reason")
        if stop_reason == "max_tokens":
            raise APIError("응답이 출력 한도에서 끊겼습니다. --max-tokens를 늘려 다시 실행하세요.")
        if stop_reason == "refusal":
            raise APIError("모델이 초안 생성을 거부했습니다.")
        if stop_reason not in {None, "end_turn", "stop_sequence"}:
```

</details>

<a id="q3-3"></a>

### 3-3. 커밋용과 PR용 프롬프트에는 어떤 정보를 넣고 왜 넣었나요?

**발표용 답변**

같은 변경 범위라면 두 명령 모두 브랜치, 변경 파일과 상태, diff, 작성자가 `--context`로 제공한 배경을 사용합니다. **커밋은 이력에 남길 제목 한 줄을, PR은 동료가 변경 이유와 검증 방법까지 읽을 수 있는 초안을 요청합니다.** 두 경우 모두 AI가 변경 사항을 먼저 요약하고 같은 응답에 결과를 담습니다.

| 명령 | 프롬프트에서 요청하는 작업 | 기본 스키마의 필수 필드 |
| --- | --- | --- |
| [commit](#q3-3-commit) | 요약을 토대로 짧은 제목 작성 | `summary`, `commit_title` |
| [pr](#q3-3-pr) | 제목과 변경 이유·수정 내용·검증 절차 작성 | `summary`, `pr_title`, `why`, `what`, `how_to_test` |
| `all` | 한 번의 요청에서 두 초안 작성 | 위 두 목록에서 `summary`를 한 번만 포함한 6개 |

아래는 기본 설정(`ko`, `plain`)에서 **실제 프롬프트의 핵심 문장과 생성된 전체 스키마**다. 두 응답 예시는 README에 테스트 명령 한 줄을 추가한 변경을 기준으로 작성했다.

<a id="q3-3-commit"></a>

#### ① 커밋용 · `python main.py commit`

**프롬프트**　[요약 지시와 커밋 전용 조건 · draft.py 38–41행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L38-L41) · [필드 목록 삽입 · 54–55행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L54-L55)

```text
Write 1 to 3 concise items in the summary array first.
Base commit_title on the summary. Aim for 50 characters or fewer including any prefix.
Requested fields: summary, commit_title.
```

AI가 `summary`에 핵심 변경 1~3개를 먼저 쓰고, 그 요약에서 가장 중요한 내용을 골라 `commit_title` 한 줄로 표현하게 한다. Git 이력에서 읽기 쉽도록 접두사를 포함해 **50자 이내를 권장**한다. [출력 코드](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L102-L107)는 50자를 넘으면 안내 대상으로 표시하고 제목을 최대 72자로 제한한다.

**응답 스키마**　[요약과 제목 필드 생성 · draft.py 18–21행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L18-L21) · [필수 필드 지정 · 27–28행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L27-L28)

```json
{
  "type": "object",
  "properties": {
    "summary": {"type": "array", "items": {"type": "string"}},
    "commit_title": {"type": "string"}
  },
  "required": ["summary", "commit_title"],
  "additionalProperties": false
}
```

**응답 예시**　요약은 여러 문장을 담을 수 있는 배열이고, 복사할 제목은 문자열 하나다.

```json
{
  "summary": ["README에 unittest 실행 명령을 추가함"],
  "commit_title": "README에 테스트 실행 명령 추가"
}
```

<a id="q3-3-pr"></a>

#### ② PR용 · `python main.py pr`

**프롬프트**　[공통 요약과 PR 전용 조건 · draft.py 38–48행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L38-L48) · [필드 목록 삽입 · 54–55행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L54-L55)

```text
Write 1 to 3 concise items in the summary array first.
Keep pr_title within 80 characters. Give 1 to 3 non-empty items in each of why, what, and how_to_test.
Use the background for why. If the motivation is unknown, mark it as needing confirmation.
Write test steps or checks the reviewer can run. Never assert a test passed unless explicitly supplied.
When the specific test command is unknown, suggest a review check without inventing a command.
Requested fields: summary, pr_title, why, what, how_to_test.
```

AI에게 요약과 **80자 이내의 제목**을 요청한다. 본문은 리뷰어가 아래 세 질문에 답할 수 있도록 각 항목에 내용이 있는 문장 1~3개를 요청한다.

| 필드 | 리뷰어의 질문 | 작성 근거와 제한 |
| --- | --- | --- |
| `why` | 왜 바꿨나? | 작성자가 제공한 배경을 사용한다. 이유가 불분명하면 확인이 필요하다고 표시한다. |
| `what` | 실제로 무엇이 바뀌었나? | 파일 상태와 diff를 확인한다. README에 명령을 적은 변경을 테스트 코드 추가로 설명하면 과장이다. |
| `how_to_test` | 내가 어떻게 확인할 수 있나? | 실행 가능한 검증 절차를 제안한다. 모르는 명령을 만들거나 제공받지 않은 테스트 성공을 단정하지 않는다. |

**응답 스키마**　[PR 세 항목과 자료형 정의 · draft.py 9–11행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L9-L11) · [PR 필드 추가와 필수 지정 · 18–28행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L18-L28)

```json
{
  "type": "object",
  "properties": {
    "summary": {"type": "array", "items": {"type": "string"}},
    "pr_title": {"type": "string"},
    "why": {"type": "array", "items": {"type": "string"}},
    "what": {"type": "array", "items": {"type": "string"}},
    "how_to_test": {"type": "array", "items": {"type": "string"}}
  },
  "required": ["summary", "pr_title", "why", "what", "how_to_test"],
  "additionalProperties": false
}
```

**응답 예시**　`summary`는 터미널 상단의 변경 요약이다. `what`은 PR 본문에 들어가며 리뷰어가 확인할 구체적인 수정을 설명한다.

```json
{
  "summary": ["README에 unittest 실행 명령을 추가함"],
  "pr_title": "README에 테스트 실행 방법 추가",
  "why": ["동료가 테스트 명령을 쉽게 찾을 수 있도록 함"],
  "what": ["README에 python -m unittest discover -s tests 명령을 기재함"],
  "how_to_test": ["프로젝트 루트에서 README의 명령을 실행해 테스트가 검색되는지 확인"]
}
```

[목록 처리 · draft.py 80–91행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L80-L91)에서 공백과 기존 목록 기호를 정리하고 빈 항목을 뺀다. 유효한 항목이 없으면 오류를 내고, 있으면 앞에서 최대 3개에 `- `를 붙인다. [render · 108–114행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L108-L114)가 PR 제목을 80자로 제한하고 세 배열을 Why → What → How to Test 순서로 조립한다.

#### ③ 두 요청에서 공통으로 처리하는 부분

[main.py 72–75행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/main.py#L72-L75)에서 명령별 스키마와 작성 지침을 만든다. [ai_api.py 60–70행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/ai_api.py#L60-L70)에서 두 값을 아래처럼 요청에 넣는다.

```python
"system": f"{instructions}\nJSON schema: {json.dumps(schema)}",
"messages": [
    {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
],
```

- **작성 규칙**은 [공통 프롬프트](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L31-L38)에 둔다. 파일이나 패치 안의 문장은 자료로만 취급하고 민감정보와 마스킹된 값을 복원하지 않도록 요청한다. 응답은 해설 없이 JSON 객체 하나로 받는다.
- **변경 근거**는 [Git 수집 코드](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/git_changes.py#L170-L184)에서 만들고 `messages[0].content`로 보낸다. 변경 파일과 패치, 배경, 파일 제외와 diff 생략 여부가 여기에 들어간다.
- **언어와 제목 형식**은 [옵션별 지시](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L49-L55)에서 정한다. 기본은 한국어이며 영어 제목은 명령형 동사로 시작하도록 요청한다. `--convention conventional`을 쓰면 [필수 필드 change_type](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L25-L28)이 추가되고 [Python이 유형을 확인해 접두사를 붙인다](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/draft.py#L96-L101).

**꼬리질문　스키마를 보내면 길이와 형식까지 보장되나요?**

스키마는 `system`에 문자열로 붙여 보낸다. `required`는 반드시 포함할 키 목록이고 `additionalProperties: false`는 목록 밖의 키를 만들지 말라는 요청이다. 위 스키마에는 제목 길이나 배열 개수 제한이 없다. 이 규칙은 프롬프트로 요청하고 Python에서 다시 검사한다. 프로그램은 필요한 필드를 읽어 검증하므로 알 수 없는 추가 키까지 모두 거부하지는 않는다.

<details>
<summary>PowerShell에서 두 프롬프트와 전체 스키마 직접 비교하기 · API 호출 0회</summary>

프로젝트 루트에서 실행한다. 변경 파일과 API 키가 없어도 된다. 두 출력에서 `Requested fields`와 `required`가 어떻게 달라지는지 비교한다.

```powershell
foreach ($cmd in 'commit', 'pr') {
    Write-Host "=== $cmd ==="
    python -c "import json, sys, draft; cmd = sys.argv[1]; s = draft.output_schema(cmd, 'plain'); print(draft.instructions(cmd, 'plain', 'ko', s)); print(json.dumps(s, indent=2))" $cmd
}
```

[변경 배경과 인증값 분리 테스트 · tests/test_cli.py 249–253행](https://github.com/hollith7-web/ai-gitgen/blob/ebaed97db0932979a395fb46fe82cb9217c52722/tests/test_cli.py#L249-L253)

</details>

<a id="q3-4"></a>

### 3-4. 길이·형식 위반에 재생성과 후처리 중 무엇을 선택했고 이유는 무엇인가요?

**발표용 답변**

**받은 문장만으로 형식을 고칠 수 있으면 Python이 후처리합니다. 필수 내용이 빠졌거나 사실이 틀렸거나 응답이 중간에 끊겨 새 문장이 필요하면, 사용자가 원인을 바로잡고 다시 실행해 재생성합니다.** 이 도구는 자동으로 재요청하지 않습니다. 제목이 두 줄이면 한 줄로 합치고, Why가 비어 있으면 오류를 표시합니다. 이때는 작성자가 변경 이유를 보충한 뒤 재실행합니다. 이렇게 하면 단순한 형식 수정에 추가 요청을 쓰지 않고, 근거가 없는 설명을 임의로 채우는 일도 피할 수 있습니다.

| 구분 | 어떤 경우인가요? | 실제로 어떻게 처리하나요? |
| --- | --- | --- |
| **자동 후처리** | 제목에 줄바꿈이 있거나 커밋 제목이 72자, PR 제목이 80자를 초과합니다. | 한 줄로 합치고 상한을 넘는 경우 말줄임표를 포함해 줄입니다. 커밋 제목이 51~72자면 안내만 합니다. |
| **자동 후처리** | 세 절에 쓸 문장은 있지만 순서가 뒤섞였거나 불릿 기호가 중복됐거나 유효한 항목이 4개 이상입니다. | Why → What → How to Test 순서로 배치하고 기호를 정리해 각 절의 앞 3개까지 출력합니다. |
| **사용자가 재생성** | `why`가 없거나 공백과 기호만 있어 변경 이유를 한 줄도 만들 수 없습니다. | 프로그램이 오류를 표시하고 종료합니다. 작성자가 실제 변경 이유를 `--context`에 보충해 다시 실행합니다. |
| **사용자가 재생성** | 모델이 보고서를 갱신하는 검사를 ‘읽기 전용’이라고 써서 요약과 PR 본문이 함께 틀렸습니다. | 프로그램은 이 사실 오류를 판별하지 못합니다. 실제 보너스 PR에서는 작성자가 스크립트를 확인하고 보고서 갱신 사실을 README와 `--context`에 반영해 다시 생성했습니다. |
| **사용자가 재생성** | 출력 한도에 도달해 PR 본문이나 JSON이 중간에 끊겼습니다. | 프로그램이 `stop_reason=max_tokens`를 확인해 오류를 냅니다. 예를 들어 상한이 800이었다면 `--max-tokens 1200`으로 늘려 다시 실행합니다. |

**왜 이렇게 나눴나요?** ‘Why가 세 번째에 있다’면 기존 문장을 첫 번째로 옮기면 됩니다. ‘Why에 쓸 이유가 없다’면 순서를 바꿔도 설명이 생기지 않습니다. 전자는 추가 요청 0회로 일관되게 고칠 수 있고, 후자는 확인한 근거를 넣어 새로 작성해야 합니다. 사용자가 한 번 재생성하면 최초 요청까지 합쳐 총 2회입니다.

**상세 설명과 코드 근거**

#### ① 무엇을 자동으로 고치고, 무엇을 거부하나요?

`main.py`에서 응답을 받은 직후 `render`를 호출합니다. `render`가 끝나야 완료 문구와 결과가 출력됩니다. 아래 순서에서 오류가 생기면 `DraftError`를 잡아 종료 코드 1을 돌려줍니다. [main.py 85–99행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L85-L99)

| 규칙 | 어떤 값을 검사하고 어떻게 처리하는가 | 예시와 코드 |
| --- | --- | --- |
| 한 줄 제목 | 문자열인지 검사하고 민감정보를 가린 뒤 공백·탭·개행으로 나눈 낱말을 공백 하나로 결합합니다. 양끝의 인용 기호도 정리합니다. | `README` 다음 줄의 `수정` → `README 수정`. [draft.py 59–68행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L59-L68) |
| 접두사 | 제목 맨 앞에서 알려진 유형과 선택적인 스코프를 정규식으로 한 번 제거합니다. 유형 모드에서는 `change_type`을 허용 목록과 대조하고 마지막에 접두사를 붙입니다. | `fix(ui): 버튼 수정`과 유형 `fix` → `fix: 버튼 수정`. 기본 모드에서는 `버튼 수정`. [draft.py 8–9행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L8-L9) [draft.py 69–77행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L69-L77) [draft.py 96–101행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L96-L101) |
| 제목 없음 | 문자열이 아니거나 정리한 뒤 빈 문자열이면 거부합니다. 유형 모드에서 허용 목록 밖의 `change_type`도 오류입니다. | `docs:`만 있으면 변경 내용이 없어 실패합니다. [draft.py 63–71행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L63-L71) [draft.py 97–101행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L97-L101) |
| 최대 길이 | 커밋은 72, PR은 80에서 접두사 길이를 뺍니다. 내용이 남은 칸보다 길 때만 끝의 `…` 한 칸을 확보합니다. | 72자 커밋은 유지하고 73자 커밋은 줄입니다. [draft.py 72–77행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L72-L77) [draft.py 104–109행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L104-L109) |
| 권장 길이 | 최종 커밋에 `len(commit) > 50`을 적용합니다. 참이면 안내를 출력하고 제목은 유지합니다. | 50자는 안내 없음, 51자는 안내와 함께 성공. [draft.py 104–107행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L104-L107) [main.py 88–92행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L88-L92) |
| 불릿 자료형과 기호 | 문자열 배열인지 확인하고 각 문장 앞의 기존 목록 기호와 공백을 정리합니다. 비어 있는 항목은 건너뛰고 하이픈을 하나 붙입니다. | `["* 검증", " ", "2. 문서 확인"]` → 두 불릿. `["검증", 3]`은 거부합니다. [draft.py 80–88행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L80-L88) |
| 불릿 개수 | 유효한 문장이 없으면 해당 절의 이름을 포함한 오류를 냅니다. 남는 문장이 네 개 이상이면 앞 세 개만 씁니다. | `why=["-", " "]` → Why 오류. [draft.py 89–91행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L89-L91) [demo.py 59–71행](https://github.com/hollith7-web/ai-gitgen/blob/73fd4b002486e77e3737bec509dce289ea9aceb0/demo.py#L59-L71) |
| PR 절 순서 | 응답 객체의 키 순서와 관계없이 `PR_SECTIONS`를 반복하며 고정 헤더와 본문을 결합합니다. | `what`이 먼저 와도 Why → What → How to Test 순입니다. [draft.py 8–11행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L8-L11) [draft.py 110–113행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L110-L113) |

#### ② 100자 입력이 실제로 어떻게 72자가 되나요?

1-7은 별도 경계 검사에서 공백 없는 100자에 docs 접두사를 적용합니다. 접두사 `docs: `는 공백을 포함해 6자입니다. [demo.py 105–139행](https://github.com/hollith7-web/ai-gitgen/blob/5e41dd4c400efb3e86b67578b10be2c34f067844/demo.py#L105-L139)

```text
커밋  72 - 6 = 66칸    → 내용 65자 + … 1자 + 접두사 6자 = 72자
PR    80 - 6 = 74칸    → 내용 73자 + … 1자 + 접두사 6자 = 80자
```

공백이 있는 문장은 단어 중간을 피하기 위해 자른 후보에서 마지막 공백 앞까지를 살펴봅니다. 그 길이가 사용 가능한 칸의 75% 이상이면 그 지점에서 끝냅니다. 예를 들어 커밋에 66칸이 남은 경우 50자까지 온전한 단어라면 50자 뒤에 말줄임표를 붙일 수 있습니다. 따라서 최종 길이는 상한보다 짧을 수도 있습니다. [draft.py 72–77행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L72-L77)

#### ③ 같은 문제를 다시 모델에 요청하면 어떨까요?

- **제어성**　동일한 응답에 같은 옵션을 적용하면 Python은 매번 같은 순서와 길이를 냅니다. 재생성하면 이미 정확했던 파일명이나 테스트 문구도 달라질 수 있습니다. [draft.py 94–114행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/draft.py#L94-L114)
- **효율성**　최초 요청 1회에 후처리 0회를 더하면 총 1회입니다. 사용자가 한 번 더 실행하면 두 실행을 합쳐 2회이며 diff도 다시 보냅니다. 실제 금액이나 지연 시간이 두 배라는 계산은 할 수 없습니다. [main.py 85–99행](https://github.com/hollith7-web/ai-gitgen/blob/c6469334ff4918638b5468efafd4222cf59998a1/main.py#L85-L99)
- **정확도**　잘라낸 제목에 대상이 남아 있는지, 네 번째 불릿에 중요한 내용이 있었는지 사람이 확인합니다. 실제 보너스 PR에서 보고서를 갱신하는 동작을 모델이 두 번 ‘읽기 전용’이라고 썼습니다. 이때는 스크립트와 종료 코드를 확인하고 배경을 보강해 다시 작성했습니다. [초안과 수정 근거](../README.md#1-이전-미션에-적용한-실제-pr)

**시연 순서**　`python demo.py 1-7`에서 길이를 자동으로 고치는 경우를 먼저 보여주고, `python demo.py 1-5`에서 근거 없는 빈 절을 오류로 처리하는 경우를 이어서 보여 줍니다.

**꼬리질문　제목을 자르는 것이 오히려 부정확해지면 어떻게 하나요?**

대상 모듈이나 예외 조건이 뒤에서 잘릴 수 있습니다. 말줄임표가 보이면 원래 변경과 대조하고 핵심 동작과 대상을 앞에 놓아 직접 줄입니다. 제목뿐 아니라 배경과 테스트 방법까지 틀렸다면 확인한 사실을 추가한 뒤 초안 전체를 다시 검토합니다.

**관련 코드와 테스트**　[유형과 접두사 · draft.py L94–102](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L94-L102) · [제목 정리 · draft.py L63–77](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L63-L77) · [검증 사례 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

<details>
<summary>핵심 코드 펼치기 · 후처리 선택</summary>

```python
def render(data: dict, command: str, convention: str, api_key: str,
           safe_mode: bool) -> tuple[str, bool]:
    prefix = ""
    if convention == "conventional":
        change_type = data.get("change_type")
        if change_type not in COMMIT_TYPES:
            raise DraftError("응답의 change_type이 팀 컨벤션에 맞지 않습니다.")
        prefix = f"{change_type}: "
    sections = ["--- 변경 요약 ---\n" + bullets(data.get("summary"), "요약", api_key, safe_mode)]
```

</details>

## 항목 4 · 사람의 검토와 팀 적용

| 문항 | 발표할 때 먼저 보여줄 것 |
| --- | --- |
| [4-1 사실 검토](#q4-1) | 형식 검사를 통과한 ‘읽기 전용’이라는 문구를 사람이 고친 이유 |
| [4-2 민감정보](#q4-2) | 같은 파일에서 안전 모드를 켜고 껐을 때 가려지는 값 |
| [4-3 개선 우선순위](#q4-3) | 커밋을 모두 마치면 현재 도구가 PR 변경을 찾지 못하는 사례 |

<a id="q4-1"></a>

### 4-1. AI가 생성한 커밋·PR을 바로 사용하기 전에 무엇을 검토하나요?

**발표용 답변**

Python은 제목 길이와 필수 항목을 검사합니다. 저는 제목과 본문이 실제 변경과 맞는지 diff, 작업 요청, 실행 기록을 보고 확인합니다. **`[DONE]`은 초안 생성이 끝났다는 뜻입니다.** 프로그램은 초안에 적힌 테스트를 실행하거나 커밋과 PR을 자동으로 등록하지 않습니다.

#### 형식 검사에 통과했는데도 문장을 고친 사례

| 단계 | 이전 미션에서 확인한 내용 |
| --- | --- |
| AI 초안 | 제목에 `read-only`가 들어갔다. 검사를 실행해도 파일이 바뀌지 않는다는 의미다. |
| 자동 검사 | 제목이 비어 있지 않고 길이 제한을 지켰다. 문장과 실제 파일 쓰기 동작의 일치 여부는 검사하지 않는다. |
| 사람의 검토 | 스크립트에서 `write_json` 호출을 찾고 직접 실행해 `reports/spec_check.json`이 갱신되는 것을 확인했다. |
| 최종 수정 | 읽기 전용이라는 표현을 빼고, 실행 후 어떤 보고서가 바뀌는지 PR에 명시했다. [초안부터 최종 PR까지](#q5-1) |

#### 실제 검토 순서

1. **변경 범위**　`git status --short`에서 파일 목록을 확인한다. `git diff --cached`는 스테이징한 내용, `git diff`는 추적 중인 파일에서 아직 스테이징하지 않은 내용을 보여 준다. `??`로 표시된 새 파일은 직접 열어 본다. [수집 범위와 생략 안내](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L49-L70)
2. **제목과 What**　README에 테스트 명령을 써 놓은 경우에는 ‘테스트 실행 방법 문서화’가 정확하다. ‘테스트 추가’라고 쓰면 테스트 코드가 생겼다고 오해할 수 있다.
3. **Why**　작업 요청과 `--context`에 적은 이유를 확인한다. ‘장애 대응’처럼 근거가 없는 원인은 지우거나 작성자에게 확인한다.
4. **How to Test**　제안한 절차와 실제 수행한 검사를 구분한다. 성공을 명시하려면 실행한 명령, 종료 코드, 결과 파일을 함께 확인한다. [테스트 작성 지침](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L42-L48)
5. **최종 적용**　잘린 제목에서 대상이 빠졌는지, 제외된 파일이나 민감정보가 있는지 살핀 뒤 승인한 문구만 사용한다.

**코드로 확인**　[제목 처리](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L63-L77)에서 커밋 최대 72자, PR 최대 80자에 맞게 문장을 줄인다. [불릿 검사](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L80-L91)는 유효한 항목이 없으면 거부한다. [출력 단계](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L85-L93)에서 `render`가 끝난 뒤 검토 안내를 출력한다. 커밋 50자 초과는 권장 길이 안내다.

**꼬리질문　종료 코드가 0이면 모든 검사 대상이 통과했나요?**

검사 도구가 정해진 절차를 끝냈다는 뜻일 수 있습니다. 실제 후보 검사에서는 18개 중 1개를 의도대로 탈락시켜도 명령은 0으로 끝났습니다. 그래서 [5-1의 결과표](#q5-1)처럼 명령의 종료 코드와 개별 판정을 함께 적었습니다.

<details>
<summary>핵심 코드 펼치기 · 사실 검토</summary>

```python
print("[INFO] Codyssey Anthropic Messages API 요청 중…", flush=True)
attempts = 1
response = request_draft(api_key, payload)
result, long_commit = render(response, args.command, args.convention, api_key, args.safe_mode)
print("[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.")
if long_commit:
    print("[INFO] 커밋 제목이 권장 길이 50자를 넘습니다. 최대 길이는 72자입니다.")
print("\n" + result)
return 0
```

</details>

<a id="q4-2"></a>

### 4-2. 어떤 민감정보가 git diff에 섞이며 어떻게 방지하나요?

**발표용 답변**

비밀번호를 지워도 diff의 삭제 줄에는 이전 값이 남습니다. 수정한 줄 주변의 이메일이나 전화번호도 함께 전송될 수 있습니다. 먼저 민감한 파일을 제외하고, 일반 파일에서는 알려진 비밀값을 가립니다. 마지막으로 제가 `--preview`에서 실제 요청 내용을 읽고 전송할 범위를 결정합니다.

#### PowerShell에서 같은 입력으로 비교하기

```powershell
.\demo.ps1 4-2
```

[시연 코드](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/demo.py#L83-L99)는 임시 저장소에 가상 연락처와 비밀번호가 든 README, 제외 대상인 `.env.example`을 만든다. 두 모드에서 `--preview`를 실행한 뒤 전송할 패치와 제외 파일 수를 출력한다. **외부 요청은 두 모드 모두 0회다.**

| 넣어 둔 값 | 안전 모드 ON | 안전 모드 OFF |
| --- | --- | --- |
| `.env.example` | 파일 전체 제외 | 파일 전체 제외 |
| `password = EXAMPLE_VALUE` | `password = [REDACTED]` | `password = [REDACTED]` |
| `reviewer@example.invalid` | `[EMAIL]` | 원문 표시 |
| `010-1234-5678` | `[PHONE]` | 원문 표시 |

**결과 읽기**　양쪽 모두 `제외 파일 수 1`이므로 경로 제외가 적용됐다. OFF에서도 비밀번호가 가려진다. 이메일과 전화번호를 비교하면 안전 모드가 추가로 보호하는 값을 확인할 수 있다. OFF 출력에 가상 연락처가 나타나므로 실제 자료로 공개 시연할 때는 주의한다.

<details>
<summary>4-2 실제 터미널 출력 펼치기 · 전체 시연 기록</summary>

```text
=== 4-2  민감정보 마스킹 ===
> main.py all --preview --safe-mode
[시연] CLI 종료 코드 0
diff --git a/README.md b/README.md
index 4cfc626..cf812c8 100644
--- a/README.md
+++ b/README.md
@@ -1,2 +1,3 @@
-# 테스트
-python -m unittest discover -s tests
[EMAIL]
+[PHONE]
+password = [REDACTED]
제외 파일 수 1
> main.py all --preview --no-safe-mode
[시연] CLI 종료 코드 0
diff --git a/README.md b/README.md
index 4cfc626..cf812c8 100644
--- a/README.md
+++ b/README.md
@@ -1,2 +1,3 @@
-# 테스트
-python -m unittest discover -s tests
+reviewer@example.invalid
+010-1234-5678
+password = [REDACTED]
제외 파일 수 1
```

</details>

#### 파일 제외와 값 마스킹은 왜 둘 다 필요한가요?

| 처리 순서 | 예시와 이유 |
| --- | --- |
| 1. [경로 제외](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L95-L104) | `.env.local`, `.ssh/` 아래 파일, `.pem` 등은 파일 단위로 제외한다. |
| 2. [패치 내용 검사](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L151-L158) | 평범한 파일명이어도 패치에서 개인 키 표식을 발견하면 해당 파일 전체를 건너뛴다. |
| 3. [값 마스킹](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L107-L120) | 문서나 코드에 섞인 실행 키, 비밀번호 할당, 알려진 토큰, URL 인증 정보를 치환한다. ON이면 이메일과 한국 휴대전화도 가린다. |
| 4. [분량 제한](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L148-L171) | 여러 파일이 줄 수와 문자 수 한도를 공유한다. [5-3의 실험](#q5-3)에서 동일한 파일이 200줄과 600줄로 제한되는 것을 확인한다. |

**꼬리질문　안전 모드를 켜면 바로 보내도 되나요?**

사내 고객 번호처럼 정규식이 모르는 값은 남을 수 있습니다. `python main.py pr --scope staged --preview`로 파일 경로, 패치, 브랜치, 변경 배경을 확인합니다. 민감한 내용이 남아 있으면 전송을 멈추고 해당 내용을 범위에서 제거한 다음 다시 확인합니다. [요청 데이터 구성](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L172-L184) · [미리보기에서 종료](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L72-L80)

<details>
<summary>핵심 코드 펼치기 · 민감정보 처리</summary>

```python
def sanitize(text: str, api_key: str, safe_mode: bool) -> str:
    if PRIVATE_KEY_PATTERN.search(text):
        return "[REDACTED PRIVATE KEY]"
    text = text.encode("utf-8", errors="backslashreplace").decode("utf-8")
    text = TERMINAL_CONTROL.sub("", text)
    if api_key:
        text = text.replace(api_key, "[REDACTED]")
    text = ASSIGNMENT_PATTERN.sub(r"\1[REDACTED]", text)
    text = SECRET_PATTERN.sub("[REDACTED]", text)
    text = URL_CREDENTIALS.sub(r"\1[REDACTED]@", text)
    if safe_mode:
        text = EMAIL_PATTERN.sub("[EMAIL]", text)
        text = PHONE_PATTERN.sub("[PHONE]", text)
    return text
```

</details>

<a id="q4-3"></a>

### 4-3. 팀 프로젝트에 적용한다면 무엇을 먼저 개선하고, 왜 그 순서인가요?

**발표용 답변**

**PR의 기준 브랜치를 지정해 이미 커밋한 변경까지 요약하는 기능을 먼저 추가하겠습니다.** 지금은 작업을 전부 커밋하면 변경이 없다고 종료할 수 있습니다. 리뷰어에게 보여 줄 기능과 테스트가 입력에서 빠지므로 문장 표현을 다듬기 전에 비교 범위를 해결하겠습니다.

#### 같은 작업을 두 시점에서 비교하면

기능 브랜치에서 로그인 오류를 고쳐 커밋하고, 회귀 테스트도 별도 커밋했다고 가정한다.

| 시점 | 현재 `pr --scope all`이 보는 내용 | 제안하는 기준 브랜치 비교 결과 |
| --- | --- | --- |
| 두 커밋 직후 작업 폴더가 깨끗함 | 변경 0개로 종료 | 오류 수정과 테스트의 최종 변경 |
| 그 뒤 개인 메모만 저장함 | 미커밋 메모가 수집 후보 | 두 커밋의 변경만 포함하고 메모 제외 |

#### 현재 코드에서는 왜 빠지나요?

1. [명령과 범위](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L15-L19)에서 `all` 명령은 커밋과 PR을 **둘 다 출력**한다. `--scope all`은 **미커밋 변경 전체**를 수집한다. 브랜치의 모든 커밋을 뜻하는 옵션은 없다.
2. [Git 상태 확인](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L81-L92) 후 [선택 파일이 0개면 종료](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L49-L55)한다. 이 경우 모델에 요청이 도달하지 않는다.
3. [파일별 diff 수집](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L123-L139)은 새 파일, 스테이징한 변경, 작업 폴더의 변경을 읽는다. 이미 확정한 두 커밋의 비교는 여기서 수행하지 않는다.

**개선안과 검증 기준**　현재 구현에는 없는 제안이다. PR에서 기준 브랜치를 명시했을 때만 두 브랜치가 갈라진 공통 조상부터 현재 커밋까지의 최종 차이를 읽는다. 기준이 `main`이면 `git diff main...HEAD`로 비교할 수 있다. 중간에 추가했다가 되돌린 줄은 최종 차이에 남지 않는다.

- **기능 검증**　위 두 시점 모두 오류 수정과 테스트가 포함되고 개인 메모는 제외돼야 한다.
- **오류 검증**　기준 브랜치를 찾을 수 없으면 전송 전에 종료한다. 개인 작업이 섞일 수 있으므로 현재 폴더의 변경으로 자동 전환하지 않는다.
- **기존 사용자 보호**　기준을 지정하지 않으면 현재 동작을 유지한다. 새 비교 범위에도 기존 민감정보 검사와 제목 제한을 적용한다.

<details>
<summary>핵심 코드 펼치기 · 팀 적용 우선순위</summary>

```python
pathspec = f":(top,literal){change.path}"
diffs = []
if change.staged:
    diffs.append(("staged", git("diff", "--cached", *DIFF_FLAGS, "--", pathspec)))
if scope == "all" and change.code[1] != " ":
    diffs.append(("unstaged", git("diff", *DIFF_FLAGS, "--", pathspec)))
return diffs
```

</details>

## 항목 5 · 보너스 크레딧의 판단 자료

평가 화면의 보너스 항목 하나를 준비하기 위해 증빙을 세 가지 질문으로 나눴다. 아래 5-1~5-3은 발표용 질문이며 크레딧 부여는 평가자가 결정한다.

| 보여줄 내용 | 먼저 열어 볼 자료 | 확인할 결과 |
| --- | --- | --- |
| [5-1 실제 적용](#q5-1) | [실제 생성 기록](../README.md#실제-codyssey-실행-결과) | 채택한 커밋 제목, 수정한 PR 제목과 검사 결과 |
| [5-2 팀 컨벤션](#q5-2) | [기존 이력과 두 출력 비교](../README.md#2-팀-컨벤션-비교) | 영어 제목을 유지하고 유형 접두사를 선택적으로 적용 |
| [5-3 안전 모드](#q5-3) | [안전 모드 비교 기록](../README.md#3-안전-모드-비교) | 같은 파일 1개에서 200줄과 600줄, 연락처 마스킹 차이 |

<a id="q5-1"></a>

### 5-1. 이전 과제에 실제로 적용했나요? 어떤 문구를 채택하고 수정했나요?

**발표용 답변**

이전 이미지 과제 A-N-01의 README에 동료가 검증 명령과 예상 결과를 찾을 수 있는 안내를 추가했습니다. AI가 만든 커밋 제목은 그대로 사용했습니다. PR 제목은 대상인 T01을 먼저 보여 주도록 줄였고, 본문에는 직접 확인한 보고서 갱신과 두 검사 명령의 서로 다른 결과를 적었습니다.

#### 무엇을 어디에 적용했나요?

- **변경 대상**　`codyssey-a-n-01` 저장소의 `docs/reviewer-quick-check` 브랜치에서 README 한 파일을 수정했다. 이미지 후보의 규격과 수동 검수 상태를 확인하는 방법을 설명했다.
- **생성 방식**　README만 스테이징하고 `all --scope staged --max-files 1 --language en --convention conventional`을 사용했다. 한 번의 `all` 요청에서 두 제목과 PR 본문을 함께 받았다. 초기 초안을 고쳐 다시 요청한 과정까지 포함하면 [생성 기록은 총 3회](../README.md#실제-codyssey-실행-결과)다.
- **적용 증거**　[적용 커밋 16c3a4d](https://github.com/hollith7-web/codyssey-a-n-01/commit/16c3a4d83ab3263bb5eadf09d6319bbc89c54c53) · [최종 PR #1](https://github.com/hollith7-web/codyssey-a-n-01/pull/1) · [변경 파일](https://github.com/hollith7-web/codyssey-a-n-01/pull/1/files). 이전 저장소는 비공개여서 읽기 권한이 필요하다. 접근할 수 없다면 [이 저장소에 공개한 수정 내역 7개](../README.md#1-이전-미션에-적용한-실제-pr)를 확인한다.

#### AI의 문장을 어디까지 사용했나요?

| 단계 | 실제 제목 | 채택하거나 수정한 이유 |
| --- | --- | --- |
| 초기 두 번의 PR 초안 | `docs: add read-only reviewer verification path to README` | `read-only`가 실제 동작과 달라 사용하지 않았다. |
| 배경을 보강한 뒤 받은 커밋 제목 | `docs: add reviewer quick-check guide to README` | 문서 변경의 대상과 목적이 명확해 그대로 채택했다. |
| 배경을 보강한 뒤 받은 PR 제목 | `docs: add reviewer quick-check section to README for T01 candidates` | 검토 대상 T01이 맨 뒤에 있어 제목을 직접 줄였다. |
| 사람이 확정한 PR 제목 | `docs: add T01 reviewer verification guide` | T01과 검증 안내라는 목적을 남겼다. 파일 경로와 실행법은 본문에 배치했다. |

**왜 초안을 다시 생성했나요?**　후보 검사 스크립트의 `write_json` 호출을 확인하니 실행 후 `reports/spec_check.json`이 갱신됐다. ‘읽기 전용’이라는 오해는 제목뿐 아니라 검증 절차에도 영향을 준다. README에 갱신 동작을 적고, 실제 실행 결과를 `--context`에 넣어 다시 요청했다. [입력 배경과 생성 결과](../README.md#실제-codyssey-실행-결과)

#### PR 본문을 검토할 때 가장 중요한 두 숫자는 무엇인가요?

| 직접 실행한 검사 | 종료 코드 | 본문에 구분해 적은 사실 |
| --- | --- | --- |
| `check_t01_candidates.py` | `0` | 후보 18개 중 17개 통과. `scene_02__prompt_v1` 한 개는 의도한 `size_mismatch`로 탈락했다. 규격 보고서도 갱신됐다. |
| `validate_t01_package.py --style-min 6` | `1` | 수동 검수 18건이 남아 패키지 검사를 통과하지 못했다. |

**꼬리질문　후보가 하나 탈락했는데 왜 첫 명령은 성공인가요?**

첫 명령은 규격에 맞지 않는 후보를 찾아 보고하는 작업을 정상적으로 마쳤습니다. 두 번째 명령은 패키지가 검수 조건을 충족하는지 평가합니다. 그래서 PR에는 ‘전부 통과’ 대신 무엇을 검사했고 어떤 항목이 남았는지 적었습니다. [검증 기록](VERIFICATION.md)

<a id="q5-2"></a>

### 5-2. 기존 팀 관행은 어떻게 확인했고 어떤 규칙을 새로 추가했나요?

**발표용 답변**

이전 저장소의 최근 커밋 세 개를 살펴보니 영어 동사로 시작하고 유형 접두사가 없었습니다. 이 형태를 `--language en --convention plain`으로 지원했습니다. 이번 제출에서는 문서 변경임을 표시하려고 `conventional`을 선택해 `docs:`를 붙였습니다. 기존 PR 템플릿이 없어 Why·What·How to Test도 이번에 도입했습니다.

#### 기존 관행을 판단한 근거

| 커밋 | 확인한 실제 제목 |
| --- | --- |
| `a09ff57` | Implement scene card workflow and record generated candidates |
| `a9f4445` | Record palette metric correction and v3 rendering revision |
| `e07ec31` | Record scene briefs and draft review criteria before generation |

[이전 저장소 이력](https://github.com/hollith7-web/codyssey-a-n-01/commits/main/)에서 관찰한 세 건을 참고했다. 팀이 문서로 강제한 규칙인지는 확인할 수 없다.

#### 같은 제목을 두 설정으로 출력한 결과

| 설정 | 커밋 제목 |
| --- | --- |
| `plain` | `add reviewer quick-check guide to README` |
| `conventional` | `docs: add reviewer quick-check guide to README` |

한 번 받은 초안을 양쪽 설정으로 다시 출력했다. 입력 문장이 같으므로 `docs:`가 붙는 차이만 확인할 수 있다. 이 비교에서 추가 API 요청은 0회다. [PR 제목까지 포함한 비교표](../README.md#2-팀-컨벤션-비교)

#### 프롬프트와 Python이 각각 어디까지 담당하나요?

1. **AI에 요청**　[언어 지침](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L49-L55)은 영어 제목을 명령형 동사로 시작하도록 요청한다. `conventional`일 때는 [스키마](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L18-L28)에 `change_type`을 추가한다. AI가 제목과 별도로 `docs` 같은 유형을 고른다.
2. **Python에서 검사**　[render](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L94-L106)는 제안된 유형이 [허용 목록](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L8-L11)에 있는지 검사한다. 허용되지 않은 유형이면 오류를 낸다. [title](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/draft.py#L63-L77)은 제목 앞의 알려진 유형 접두사를 정리하고 선택한 설정에 맞게 조립한다.
3. **사람이 판정**　문법과 의미는 직접 읽는다. `fix`는 허용된 유형이지만 README 설명만 바꾼 경우 `docs`가 더 적절한지 판단해야 한다.

**꼬리질문　프롬프트로 접두사를 빼라고 하면 충분하지 않나요?**

첫 실호출에서 `plain`을 선택했는데도 `docs: add reviewer quick-check section`이 나왔습니다. 그래서 알려진 접두사를 정리하는 코드를 추가했습니다. 아래 명령은 그때의 제목을 `title`에 넣어 두 설정의 조립 결과를 확인합니다. API 호출은 없습니다.

```powershell
python -c "from draft import title; t='docs: add reviewer quick-check section'; print(title(t,72,'','',True)); print(title(t,72,'docs: ','',True))"
```

```text
add reviewer quick-check section
docs: add reviewer quick-check section
```

<a id="q5-3"></a>

### 5-3. 파일 수, diff 줄 수, 민감정보 보호를 어떻게 나눠 검증했나요?

**발표용 답변**

두 모드에 같은 파일 세 개를 넣고 `--max-files 1`로 전송 후보 수를 고정했습니다. 민감 경로 하나는 제외됐고 일반 파일 하나는 개수 제한으로 생략됐습니다. 선택된 파일은 양쪽 다 한 개였지만 실제 요청에 담길 diff는 ON에서 200줄, OFF에서 600줄이었습니다. `--preview`를 사용해 외부 요청 없이 비교했습니다.

#### 세 파일을 넣었는데 왜 한 파일만 남았나요?

| 테스트 입력 | 처리 결과 | 확인한 값 |
| --- | --- | --- |
| `.env.local` | 민감 경로라서 수집 후보에서 먼저 제외 | `excluded_files = 1` |
| `a.txt` | 가상 연락처·비밀번호·DB 주소와 채움 문장 630줄이 있는 파일을 선택 | `files`에 한 파일, `diff_truncated = true` |
| `b.txt` | 일반 파일이지만 앞에서 파일 한도 1개를 이미 사용 | `omitted_files = 1` |

[테스트 입력과 검증 조건](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/tests/test_cli.py#L194-L216) · [민감 경로 제외와 파일 개수 처리](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L142-L158)

#### 같은 한 파일에서 무엇이 달라졌나요?

| 확인 항목 | 안전 모드 ON | 안전 모드 OFF |
| --- | --- | --- |
| 기본 파일 상한 | 10개 | 25개 |
| 실험에서 지정한 파일 상한 | 1개 | 1개 |
| 실제 미리보기에 포함된 diff | 200줄 | 600줄 |
| 전체 패치 문자 예산 | 24,000자 | 60,000자 |
| 이메일·휴대전화 | `[EMAIL]`, `[PHONE]` | 가상 원문 유지 |
| 비밀번호·DB 인증값 | 가림 | 가림 |
| 외부 API 요청 | 0회 | 0회 |

**왜 200줄과 600줄이 나왔나요?**　[main.py](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/main.py#L34-L42)에서 모드별 상한을 정한다. [build_context](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/git_changes.py#L148-L171)는 모든 파일의 패치가 공유하는 줄 수와 남은 문자 수를 계산한다. 실험에는 짧은 줄을 많이 넣어 줄 수 한도에 먼저 도달했다. diff 헤더와 주변 문맥도 줄 수에 포함한다. 긴 문장이 많으면 문자 예산이 먼저 소진될 수 있다.

#### PowerShell 재현 순서

```powershell
.\demo.ps1 4-2
python -m unittest discover -s tests -k safety_modes_and_limits -v
```

1. **첫 명령**은 [4-2](#q4-2)의 짧은 README를 보여 준다. 이메일과 전화번호가 ON에서만 가려지고 비밀번호는 양쪽에서 가려진다.
2. **두 번째 명령**은 위 세 파일을 임시 저장소에서 만들어 비교한다. 터미널에는 테스트 이름과 `ok`, 마지막에 `OK`가 나온다. 200줄과 600줄은 [테스트가 직접 세어 대조하는 값](https://github.com/hollith7-web/ai-gitgen/blob/fd6d48cf9472849259dd231604dc2f050b81e80b/tests/test_cli.py#L202-L207)이다. 두 패치를 화면에 모두 출력하지 않는다.

**꼬리질문　파일 수만 줄이면 전송량도 충분히 제한되나요?**

한 파일 안에 수만 줄이 들어갈 수 있습니다. 파일 수는 대상의 개수를 제한하고 줄 수와 문자 수는 포함할 패치의 분량을 제한합니다. 가려야 하는 정보는 짧은 한 줄에도 들어갈 수 있으므로 마스킹도 별도로 검사했습니다.

[보너스 증빙 모음](../README.md#보너스-증빙) · [개념 설명과 연습 문답](PEER_REVIEW.md)
