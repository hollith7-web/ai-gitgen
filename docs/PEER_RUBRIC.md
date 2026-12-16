# 동료평가 문항별 답변과 시연 가이드

## 처음 실행하는 방법 · Windows PowerShell

**발표자 PC의 프로젝트 폴더**는 `C:\Users\Adohi\Documents\Codex\2026-12-08\new-chat-3\outputs\ai-gitgen`이다.

**발표할 때는 PowerShell에 아래 두 줄을 붙여 넣는다.** 1-1부터 시작해 결과를 설명한 뒤 Enter를 누르면 다음 문항으로 넘어간다. 4-2까지 총 9개 시연이 끝나면 PowerShell로 돌아온다.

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

**기본 데모는 키 없이 실행되며 외부 AI 요청은 0회다.** 임시 Git 저장소에서 실제 CLI를 실행하고 로컬 HTTP 서버가 준비된 응답을 보낸다. 화면에 요청 시도 1회가 표시되면 마지막 `[시연]` 줄에서 로컬 HTTP 횟수와 외부 AI 횟수를 구분해 읽는다. 오류 문항에서는 실제 종료 코드와 예상 코드가 일치하는지 확인한다.

### 데모가 있는 9개 문항과 예상 결과

아래 순서대로 진행된다. 문항 번호를 누르면 실행 명령과 해설로 이동한다. 각 문항의 **실제 터미널 출력 펼치기**에서 로컬 실행 기록을 확인할 수 있다. 각 기록은 공통 시작 안내와 Enter 대기 문구를 생략했다.

| 문항 | 개별 실행 명령 | 화면에서 보여줄 내용 |
| --- | --- | --- |
| [1-1 커밋 메시지](#q1-1) | `python demo.py 1-1` | 변경 요약과 `Commit Message` 아래 한 줄 제목 ‘README에 테스트 실행 명령 추가’ |
| [1-2 PR 초안](#q1-2) | `python demo.py 1-2` | `PR Title`과 `PR Body` 구획, Why·What·How to Test의 불릿 |
| [1-3 키 누락](#q1-3) | `python demo.py 1-3` | 변경 1개를 읽은 뒤 키 미설정 오류, 종료 1, 요청 0회 |
| [1-4 변경 없음](#q1-4) | `python demo.py 1-4` | 변경 0개, ‘변경 사항이 없습니다’ 안내, 종료 0, 요청 0회 |
| [1-5 PR 형식 검증](#q1-5) | `python demo.py 1-5` | 정상 PR 출력 후 공백과 기호만 들어 있는 Why를 거부하는 오류 |
| [1-6 토큰 상한 비교](#q1-6) | `python demo.py 1-6` | 온도 0.2에서 서버가 받은 상한 64와 800, 각각 한도 도달과 정상 완료를 가정한 모의 응답 |
| [1-7 제목 길이 검증](#q1-7) | `python demo.py 1-7` | 100자 입력 두 개를 처리한 뒤 접두사·말줄임표 포함 커밋 72자, PR 80자 |
| [2-4 API 오류 처리](#q2-4) | `python demo.py 2-4` | HTTP 401 인증 실패와 429 사용 한도 안내를 차례로 비교 |
| [4-2 민감정보 보호](#q4-2) | `python demo.py 4-2` | ON에서 이메일·전화 마스킹, OFF에서 가상 연락처 원문. 두 모드 모두 비밀번호 마스킹과 파일 1개 제외 |

### 나머지 9개 문항과 보너스는 어떻게 보여주나요?

아래 문항은 상세 답변의 **핵심 코드 펼치기**와 관련 데모 결과를 함께 활용한다.

| 설명할 문항 | 발표할 때 함께 보여줄 근거 |
| --- | --- |
| [2-1 Git과 API 분리](#q2-1) · [2-2 프롬프트와 출력 분리](#q2-2) | 1-2의 파일 수집 로그에서 PR 출력까지 따라가고, 1-5로 필수 항목 검사 위치를 설명한다. |
| [2-3 옵션 설계](#q2-3) · [3-1 온도](#q3-1) · [3-2 토큰 상한](#q3-2) | 1-6에서 온도는 고정하고 상한만 바꾼 수신값을 보여준다. 온도를 바꾼 실험 결과는 이 데모에 포함되지 않는다. |
| [3-3 프롬프트 근거](#q3-3) · [3-4 후처리 선택](#q3-4) | 아래 3절의 `--preview`에서 규칙과 실제 diff를 찾고, 1-7로 제목 길이 조정을 보여준다. |
| [4-1 사실 검토](#q4-1) · [4-3 팀 적용 우선순위](#q4-3) | 보고서를 갱신하는 명령을 읽기 전용으로 잘못 설명한 PR 사례와 1-4의 깨끗한 작업 트리를 근거로 설명한다. |
| [보너스 3개](../README.md#보너스-증빙) | 이전 미션 PR 수정 내역, 컨벤션 전후 제목, 안전 모드 200줄·600줄 비교 기록을 제시한다. |

**실제 AI 생성이 필요한 경우** 아래 3절의 키 설정을 마친 뒤 도구 폴더에서 `python demo.py 1-1 --live` 또는 `python demo.py 1-2 --live`를 실행하면 각각 최대 1회 요청한다. `python demo.py 1-6 --live`는 같은 예제 파일로 최대 2회 요청한다. 실시간 생성은 사용량이 발생할 수 있다. 번호 없이 `python demo.py --live`를 실행하면 한 번의 요청으로 커밋과 PR을 함께 생성한다.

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

시연 프로그램이 임시 Git 저장소와 예제 파일을 준비한다. 키를 등록하거나 직접 파일을 수정할 필요가 없다. CLI는 실제로 실행되고 모델 응답은 로컬 서버에서 받는다. 맨 아래의 `[시연]`에서 실제 종료 코드와 예상값을 비교한다. 1-3에서는 **종료 코드 1, 요청 0회**가 기대 결과다. [시연 가능한 9개 번호와 실행 명령](../README.md#powershell-문항별-시연)

### 3. 내 프로젝트의 변경으로 실제 초안을 만들 때

`ai-gitgen` 폴더에서 아래 첫 줄로 도구 위치를 저장한다. 두 번째 줄은 **변경을 읽을 프로젝트의 실제 경로**로 바꾼다. 같은 저장소에서 작업 중이라면 두 번째 줄을 건너뛴다. 이후 명령은 같은 PowerShell 창에서 실행한다.

```powershell
$gitgen = (Resolve-Path .\main.py).Path
Set-Location 'C:\Projects\my-project'
git status --short
python $gitgen all --preview
```

`git status --short`에 아무것도 나오지 않으면 커밋 전 변경이 없는 상태다. 파일을 수정하고 저장한 뒤 다시 확인한다. 미리보기에서 선택한 파일과 diff, 민감정보 마스킹을 확인한다. 이 단계까지 외부 요청은 0회다.

실제 생성에는 Codyssey API 사용량이 발생할 수 있다. 아래 첫 줄을 실행하고 입력창에 키를 붙여 넣는다. 두 번째 줄의 변경 이유는 실제 작업에 맞게 바꾼다.

```powershell
$env:AI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Codyssey API Key' -AsSecureString)).Password
python $gitgen all --context '동료가 테스트 명령을 쉽게 찾도록 README에 실행 예시를 추가함'
Remove-Item Env:AI_API_KEY
```

`all`은 한 번의 요청으로 커밋 제목과 PR을 함께 만든다. 하나만 필요하면 두 번째 줄에서 `all`을 `commit` 또는 `pr`로 바꾼다. 스테이징한 변경만 설명하려면 미리보기와 생성 명령 양쪽에 `--scope staged`를 붙인다. 출력의 `Commit Message`, `PR Title`, `PR Body`를 실제 변경과 대조하고 각 작성란에 복사한다. 마지막 줄은 현재 창에서 키를 지운다.

## 답변서 활용과 자동 테스트

평가표의 순서에 맞춰 실행 7문항, 설계 4문항, AI 활용 4문항, 검토와 팀 적용 3문항을 정리했다. 마지막은 보너스 크레딧의 판단 자료다. 각 문항의 **답변 예시**는 발표할 때 쓸 수 있는 말이고, 이어지는 설명은 평가자가 답을 검증하거나 추가 질문을 할 때 쓸 근거다.

아래 문항의 `.\demo.ps1 1-3`과 `python demo.py 1-3`은 같은 시연을 실행한다. 다른 프로젝트로 이동했다면 `Set-Location (Split-Path $gitgen)`으로 도구 폴더에 돌아온 뒤 시연이나 테스트를 진행한다.

**자동 테스트**　아래 명령에서 `-m unittest`는 테스트 도구를 실행하고 `discover -s tests`는 tests 폴더를 탐색한다. `-k missing_api_key`를 덧붙이면 키 누락 검사만 고른다. 테스트 이름까지 보려면 끝에 `-v`를, 한글이 깨지면 python 다음에 `-X utf8`을 넣는다.

저장소 루트에서 다음 명령을 실행하면 임시 Git 저장소와 로컬 HTTP 서버를 사용해 평가 준비를 할 수 있다. 마지막에 `Ran 18 tests`와 `OK`를 확인한다. 테스트가 모델 응답을 고정해서 쓰는 경우, 검증 대상은 프로그램의 동작이다. 실제 모델이 작성한 문장은 별도로 기록해 두었다. [실제 생성 결과](../README.md#실제-codyssey-실행-결과) · [전체 테스트 코드](../tests/test_cli.py)

```sh
python -m unittest discover -s tests
```

각 문항의 **코드 바로가기**를 누르면 제출 커밋의 해당 줄이 강조된다. **핵심 코드 펼치기**에서 첫 번째 링크의 코드를 바로 읽을 수도 있다.

- [1-1 커밋 제목](#q1-1) · [1-2 PR 출력](#q1-2) · [1-3 키 누락](#q1-3) · [1-4 변경 없음](#q1-4) · [1-5 PR 세 섹션](#q1-5) · [1-6 옵션 비교](#q1-6) · [1-7 길이 경계](#q1-7)
- [2-1 Git과 HTTP 분리](#q2-1) · [2-2 프롬프트와 렌더링](#q2-2) · [2-3 실험 재현](#q2-3) · [2-4 오류 처리](#q2-4)
- [3-1 온도](#q3-1) · [3-2 토큰 예산](#q3-2) · [3-3 프롬프트 근거](#q3-3) · [3-4 후처리 선택](#q3-4)
- [4-1 사실 검토](#q4-1) · [4-2 민감정보 처리](#q4-2) · [4-3 팀 적용 우선순위](#q4-3)

## 항목 1 · 실행 결과와 출력 규칙

<a id="q1-1"></a>

### 1-1. 프로젝트 루트에서 커밋 메시지 생성 명령을 실행하면 어디에 무엇이 출력되나요?

```powershell
.\demo.ps1 1-1
```

**실행 결과 읽는 법**　첫 줄의 변경 1개와 선택 1개가 일치한다. A는 임시 README를 인덱스에 추가했다는 뜻이다. diff 8줄에는 Git 헤더도 들어간다. 변경 요약의 불릿 아래에서 Commit Message를 찾고 바로 다음 한 줄만 복사한다. 마지막에 종료 0과 로컬 HTTP 1회가 표시된다.

<details>
<summary>1-1 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-1  커밋 제목 ===

> main.py commit   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README에 테스트 실행 명령 추가

--- Commit Message ---
README에 테스트 실행 명령 추가
----------------------
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 1회 | 외부 AI 0회
```

</details>

**답변 예시**　“변경이 있는 Git 저장소의 루트에서 `commit`을 실행합니다. 먼저 어떤 파일을 선택했는지 확인하고, 성공하면 터미널의 `--- Commit Message ---` 바로 아래 한 줄을 커밋 제목으로 복사합니다. 실제 제출에 사용한 제목은 `docs: add reviewer quick-check guide to README`였습니다.”

도구 자체의 저장소에서 실행할 명령은 `python -X utf8 main.py commit`이다. 다른 저장소의 변경을 설명할 때는 그 저장소 루트에서 도구의 `main.py`를 절대 경로로 지정한다. 일반 실행은 전송 가능한 변경과 유효한 `AI_API_KEY`가 필요하다. `--scope staged`를 주면 다음 커밋에 넣을 변경만 선택한다. 생성기는 변경 요약과 커밋 제목을 출력한 뒤 종료하며 커밋 생성은 사용자가 맡는다.

**평가 포인트**　`--preview`는 요청 본문을 보여준다. 실제 커밋 제목 출력은 실호출 기록 또는 아래 단독 명령 테스트에서 확인한다. 이 테스트는 커밋과 PR 각각에 대해 로컬 서버가 받은 요청 수도 확인한다. [CLI 진입점](../main.py) · [실제 제목과 적용 커밋](../README.md#1-이전-미션에-적용한-실제-pr)

```sh
python -m unittest discover -s tests -k commit_and_pr_each
```

**꼬리질문　스테이징한 뒤 파일을 다시 수정했다면 어느 버전을 설명하나요?**

기본 범위는 두 변경을 모두 읽습니다. 이번 커밋에 넣을 부분만 설명하려면 --scope staged를 지정합니다. 예를 들어 인덱스에 추가한 파일을 디스크에서 지워도 이번 커밋에는 추가로 들어갑니다. 이때 요청 상태가 A이고 패치가 staged 한 개라야 제목에 삭제가 섞이지 않습니다.

**코드 바로가기**　[제목과 권장 길이 · draft.py L104–107](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L104-L107) · [터미널 출력 · main.py L85–93](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L85-L93) · [단독 실행 검사 · tests/test_cli.py L259–273](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L259-L273)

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

```powershell
.\demo.ps1 1-2
```

**실행 결과 읽는 법**　PR Title 바로 아래 한 줄이 제목이다. PR Body의 Why는 명령을 찾기 어렵다는 배경, What은 README에 추가한 내용, How to Test는 tests 경로를 확인하는 절차다. 각 헤더 아래에 하이픈으로 시작하는 항목이 하나씩 있다. 테스트를 이미 통과했다는 주장과 검토자가 수행할 절차를 구분해 읽는다.

<details>
<summary>1-2 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-2  PR 제목과 본문 ===

> main.py pr   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README에 테스트 실행 명령 추가

--- PR Title ---
README에서 테스트 절차 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 바로 찾도록 돕습니다.

## What
- README에 unittest 실행 예시를 추가했습니다.

## How to Test
- README의 명령이 tests 디렉터리를 지정하는지 확인합니다.
----------------------
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 1회 | 외부 AI 0회
```

</details>

**답변 예시**　“`python -X utf8 main.py pr`을 실행하면 `--- PR Title ---` 아래에 한 줄 제목이, `--- PR Body ---` 아래에 Markdown 본문이 나옵니다. GitHub의 제목 칸과 본문 칸에 각각 복사할 수 있습니다.”

`pr`은 요약과 PR 필드만 요청한다. 같은 변경에서 커밋과 PR이 모두 필요하면 커밋하기 전에 `all`을 실행한다. 두 초안을 한 요청에서 얻을 수 있다. 도구가 보는 범위는 현재 미커밋 변경이어서 먼저 커밋해 버리면 깨끗한 작업 트리에서는 생성할 입력이 사라진다. 이미 병합된 변경을 발표할 때는 당시 출력과 PR 기록을 제시한다. [명령별 스키마와 렌더링](../draft.py) · [실제 출력](../README.md#실제-codyssey-실행-결과)

**꼬리질문　all에서 커밋과 PR을 만들면 요청도 두 번인가요?**

두 결과에 필요한 필드를 한 JSON 객체에 요청합니다. 로컬 서버 테스트는 요청 수가 1인지 확인한 뒤 같은 출력에서 커밋 제목 ‘docs: 검수 절차 정리’와 PR 제목 ‘docs: 검수 절차 안내’를 각각 찾습니다. 따라서 하나의 변경에서 두 용도에 맞는 문장이 나왔는지 따로 확인할 수 있습니다.

**코드 바로가기**　[PR 구획 조립 · draft.py L107–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L107-L114) · [명령별 필드 · draft.py L18–28](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L18-L28) · [제목과 본문 검증 · tests/test_cli.py L234–257](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L234-L257)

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

```powershell
.\demo.ps1 1-3
```

**실행 결과 읽는 법**　변경 1개와 diff 8줄이 먼저 보인다. Git 수집까지 정상적으로 마친 뒤 키 검사에서 멈춘 것이다. ERROR에 AI_API_KEY가 표시되고 로컬 HTTP 0회가 나온다. CLI 종료 1과 예상 1이 일치하면 키가 없는 요청을 전송 전에 막은 것이다.

<details>
<summary>1-3 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-3  API 키 누락 ===

> main.py commit   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다. 설정 방법은 README.md를 확인하세요.
[INFO] AI API 요청 시도: 0회
[시연] 종료 코드 1 (예상 1) | 로컬 HTTP 0회 | 외부 AI 0회
```

</details>

**답변 예시**　“전송 가능한 변경이 있는 상태에서 일반 생성 명령을 실행하면 `[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다.`라는 안내가 나오고 종료 코드 1을 반환합니다. 인증 헤더를 만들기 전에 중단하므로 요청 시도는 0회입니다.”

재현할 때는 Git 루트, 선택된 변경, 일반 생성 모드라는 세 조건이 필요하다. 깨끗한 저장소나 미리보기에서는 키가 필요 없기 때문이다. 아래 테스트는 임시 파일을 만들고 해당 실행에만 키를 비워 둔다. 사용자의 키를 화면에 표시하거나 터미널 설정을 바꿀 필요가 없다. 평가자는 오류 문구, 종료 코드, 요청 0회를 함께 본다. [키 설정 방법](../README.md#codyssey-키-설정과-명령)

```sh
python -m unittest discover -s tests -k missing_api_key
```

**꼬리질문　키를 지웠는데 오류가 나오지 않는다면 무엇부터 확인하나요?**

로그의 선택 파일 수와 전송 대상 수를 차례로 봅니다. 둘 중 하나가 0이거나 미리보기라면 인증 단계 전에 끝납니다. 전송 가능한 파일이 있고 일반 실행인데 401이 나왔다면 키는 전송됐고 서버가 인증을 거절한 것입니다. 키 미설정과 해결 방법이 다릅니다.

**코드 바로가기**　[미리보기와 키 검사 · main.py L76–83](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L76-L83) · [오류와 요청 횟수 · main.py L94–99](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L94-L99) · [키 누락 검사 · tests/test_cli.py L226–232](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L226-L232)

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

```powershell
.\demo.ps1 1-4
```

**실행 결과 읽는 법**　변경과 선택이 모두 0개여서 파일 목록이나 초안 없이 바로 안내가 나온다. 1-3과 마찬가지로 요청은 0회지만 이번에는 종료 0이다. 변경할 일이 없는 정상 상태로 처리한 것이다.

<details>
<summary>1-4 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-4  변경 없음 ===

> main.py commit   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 0개 변경, 0개 선택 (all)
[INFO] 선택한 범위에 변경 사항이 없습니다.
[INFO] AI API 요청 시도: 0회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 0회 | 외부 AI 0회
```

</details>

**답변 예시**　“선택한 범위의 파일이 0개면 `[INFO] 선택한 범위에 변경 사항이 없습니다.`를 출력하고 종료 코드 0으로 끝납니다. 정상적인 빈 입력이므로 요약이나 인증 검사를 진행할 이유가 없습니다.”

예를 들어 수정 파일이 있어도 아직 `git add`를 하지 않았다면 `--scope staged`의 선택 결과는 빈 목록일 수 있다. 전체 변경 개수와 선택 개수를 나눠 표시하는 이유다. 새로 클론한 깨끗한 저장소에서 `python -X utf8 main.py all`을 실행하면 키 없이 이 경로를 확인할 수 있다. [변경 없는 상태로 시작하는 재현 예제](../README.md#키-없이-재현)

**꼬리질문　파일이 있는데도 0회라면 두 메시지를 어떻게 구별하나요?**

‘선택한 범위에 변경 사항이 없습니다’는 Git 범위 선택에서 끝난 경우입니다. ‘전송할 수 있는 변경 파일이 없습니다’는 선택한 파일이 있었지만 경로나 내용을 검사한 뒤 대상이 사라진 경우입니다. 전자는 스테이징 상태를, 후자는 제외 사유를 살핍니다.

**코드 바로가기**　[선택한 범위 검사 · main.py L49–55](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L49-L55) · [제외 후 빈 입력 · main.py L65–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L65-L70) · [요청 차단 검사 · tests/test_cli.py L94–99](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L94-L99)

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

```powershell
.\demo.ps1 1-5
```

**실행 결과 읽는 법**　첫 실행은 세 절의 불릿이 모두 있어 PR 전체를 출력하고 종료 0을 반환한다. 두 번째는 Why에 공백과 기호만 남겨 둔 응답을 받는다. 오류가 Why를 지목하며 완성된 PR 출력 없이 종료 1로 끝난다. 두 번 모두 로컬 HTTP 1회여서 응답을 받은 뒤의 검증에서 차이가 생겼음을 알 수 있다.

<details>
<summary>1-5 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-5  PR 필수 불릿 ===
정상 응답과 Why가 빈 응답을 순서대로 검사합니다.

> main.py pr   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README에 테스트 실행 명령 추가

--- PR Title ---
README에서 테스트 절차 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 바로 찾도록 돕습니다.

## What
- README에 unittest 실행 예시를 추가했습니다.

## How to Test
- README의 명령이 tests 디렉터리를 지정하는지 확인합니다.
----------------------
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 1회 | 외부 AI 0회

> main.py pr   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[ERROR] 응답의 Why에 비어 있지 않은 불릿이 필요합니다.
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 1 (예상 1) | 로컬 HTTP 1회 | 외부 AI 0회
```

</details>

**답변 예시**　“모델에는 `why`, `what`, `how_to_test`를 문자열 배열로 요청합니다. Python은 각 배열에 내용이 있는지 확인해 `## Why`, `## What`, `## How to Test` 순서대로 출력합니다. 공백과 목록 기호만 남으면 해당 절의 오류를 표시합니다.”

예를 들어 보너스 PR의 **Why**는 동료가 이미지 후보 검증 방법을 찾기 어렵다는 배경이다. **What**은 README에 명령 두 개와 기대값을 추가했다는 변경이다. **How to Test**는 후보 검사 명령을 실행해 18개 중 17개 통과와 의도된 탈락 1개를 확인하는 절차다. 세 절을 채웠다는 사실은 형식 검증이고, 그 숫자가 옳은지는 실제 명령 결과로 검증한다. [검증 함수와 섹션 정의](../draft.py) · [보너스 PR 검증 기록](VERIFICATION.md)

**꼬리질문　모델이 목록 기호만 내보내거나 순서를 바꾸면 어떻게 되나요?**

배열에 ‘-’와 공백만 있으면 기호를 걷어낸 뒤 항목이 0개가 되어 DraftError가 발생합니다. 유효한 항목이 네 개면 앞의 세 개만 씁니다. 응답 객체의 키 순서와 관계없이 PR_SECTIONS를 순회하므로 Why 다음에는 항상 What이 옵니다.

**코드 바로가기**　[불릿 정리 · draft.py L83–91](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L83-L91) · [헤더 순서 · draft.py L107–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L107-L114) · [비어 있는 Why 검사 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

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

```powershell
.\demo.ps1 1-6
```

**실행 결과 읽는 법**　각 결과의 서버 수신값에서 온도 0.2가 같고 토큰 상한만 64에서 800으로 바뀌었는지 본다. 첫 응답은 한도 도달을 가정해 종료 1과 상한 조정 안내가 나온다. 두 번째는 완성된 PR을 반환해 종료 0이다. 이 시연으로 확인하는 것은 옵션 전달과 응답 처리다. 실서비스에서 64가 항상 실패하거나 800이 항상 성공한다는 뜻은 아니다.

<details>
<summary>1-6 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-6  출력 토큰 상한 비교 ===
고정 모의 응답으로 한도 도달과 정상 완료를 재현합니다. 실제 모델 길이 측정은 -Live를 사용하세요.

> main.py pr -temperature 0.2 -max-tokens 64   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[ERROR] 응답이 출력 한도에서 끊겼습니다. --max-tokens를 늘려 다시 실행하세요.
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 1 (예상 1) | 로컬 HTTP 1회 | 외부 AI 0회
서버 수신값  temperature=0.2  max_tokens=64

> main.py pr -temperature 0.2 -max-tokens 800   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.

--- 변경 요약 ---
- README에 테스트 실행 명령 추가

--- PR Title ---
README에서 테스트 절차 안내

--- PR Body ---
## Why
- 동료가 테스트 명령을 바로 찾도록 돕습니다.

## What
- README에 unittest 실행 예시를 추가했습니다.

## How to Test
- README의 명령이 tests 디렉터리를 지정하는지 확인합니다.
----------------------
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 1회 | 외부 AI 0회
서버 수신값  temperature=0.2  max_tokens=800
```

</details>

**답변 예시**　“같은 스테이징 diff·모델·언어·프롬프트를 유지하고 한 번에 옵션 하나만 바꿉니다. 옵션이 요청에 반영된 사실은 미리보기로 확인하고, 실제 문장 차이는 생성된 두 결과에서 비교합니다. 온도를 높였다고 반드시 길어지거나 토큰 상한을 늘렸다고 반드시 자세해지지는 않습니다.”

**키 없는 시연**　도구 저장소 루트에 스테이징된 변경이 있을 때 아래 두 명령을 실행한다. 미리보기의 `model`, `temperature`, `messages`는 같고 `max_tokens`만 64와 800으로 달라야 한다. 변경 없는 클론에서는 먼저 README의 임시 저장소 예제로 변경을 준비하고 도구 경로를 지정한다. 로컬 HTTP 테스트는 옵션이 실제 직렬화된 요청에 반영되는지도 검사한다. [재현용 입력 준비](../README.md#키-없이-재현) · [HTTP 요청 테스트](../tests/test_cli.py)

```sh
python -X utf8 main.py pr --scope staged -temperature 0.2 -max-tokens 64 --preview
python -X utf8 main.py pr --scope staged -temperature 0.2 -max-tokens 800 --preview
```

**실제 출력 비교 방법**　실서비스 사용을 선택한 경우 같은 입력에서 위 두 명령의 `--preview`를 빼고 각각 한 번 실행한다. 각 실행의 종료 상태, 완성된 섹션 수, 불릿 수, 구체적인 파일명·검증 명령의 포함 여부를 기록한다. 64에서 JSON이 잘렸다면 그 결과는 “짧은 PR 성공”이 아니라 “출력 한도 도달”로 기록한다. 온도를 비교하려면 두 실행의 상한을 800으로 고정하고 온도만 0.2와 0.8로 바꾼다. 기존 실서비스 증빙 세 건은 모두 0.2와 800으로 생성했다. 이 두 설정 간 라이브 비교 측정값은 아직 없다.

**꼬리질문　두 실행의 차이를 어떤 기준으로 기록하나요?**

먼저 두 결과가 모두 완성됐는지 확인합니다. 둘 다 성공했다면 What의 구체적인 변경 수, How to Test의 실행 가능한 명령과 기대 결과 수를 적습니다. 한쪽이 잘렸다면 완성 여부만 비교합니다. 한 쌍의 결과로 온도 효과를 일반화하기 어려워 입력과 설정도 함께 남깁니다.

**코드 바로가기**　[요청에 들어가는 값 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [서버가 받은 설정 · tests/test_cli.py L240–251](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L251) · [한도 도달 응답 · tests/test_cli.py L275–288](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L288)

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

```powershell
.\demo.ps1 1-7
```

**실행 결과 읽는 법**　100자짜리 가와 나를 넣어 두 제목의 경계를 쉽게 확인한다. docs: 접두사와 맨 끝의 …까지 포함해 마지막 두 줄이 각각 72자와 80자다. 커밋은 50자 권장 안내가 떠도 종료 0이다. 좁은 터미널에서 제목이 화면 두 줄에 걸쳐 보이면 아래 길이 계산 결과를 확인한다.

<details>
<summary>1-7 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 1-7  제목 길이 제한 ===
입력 제목은 각각 100자입니다. 접두사와 말줄임표를 포함해 계산합니다.

> main.py all --convention conventional   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[DONE] 초안 생성 완료. 내용을 검토한 뒤 적용하세요.
[INFO] 커밋 제목이 권장 길이 50자를 넘습니다. 최대 길이는 72자입니다.

--- 변경 요약 ---
- README에 테스트 실행 명령 추가

--- Commit Message ---
docs: 가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가가…

--- PR Title ---
docs: 나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나나…

--- PR Body ---
## Why
- 동료가 테스트 명령을 바로 찾도록 돕습니다.

## What
- README에 unittest 실행 예시를 추가했습니다.

## How to Test
- README의 명령이 tests 디렉터리를 지정하는지 확인합니다.
----------------------
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 1회 | 외부 AI 0회
Commit Message  72자 / 최대 72자
PR Title  80자 / 최대 80자
```

</details>

**답변 예시**　“커밋 제목은 한 줄이고 50자 이내를 권장합니다. 51~72자는 안내와 함께 허용하고 72자를 넘으면 줄입니다. PR 제목은 한 줄 최대 80자입니다. 접두사와 말줄임표도 길이 계산에 포함하고, PR 각 절은 내용 있는 불릿 1~3개를 출력합니다.”

테스트는 100자가 넘는 입력, 중복될 수 있는 `fix:` 접두사, 줄바꿈, 기존 불릿 기호를 함께 넣는다. 결과 길이 72·80, 각 제목의 접두사와 말줄임표, 헤더와 불릿을 검사한다. 같은 테스트에서 `Why`를 공백과 기호만 있는 배열로 바꿔 거부되는지도 확인한다. 제목이 잘렸다면 핵심 대상이나 동사가 남았는지는 작성자가 읽고 판단한다. [출력 규칙](../README.md#출력-규칙)

```sh
python -m unittest discover -s tests -k render_enforces_titles
```

**꼬리질문　fix: 접두사가 있으면 본문은 몇 자까지 들어가나요?**

공백을 포함한 접두사가 5자이므로 커밋 제목 72자에서 67자가 남습니다. 내용이 그보다 길면 말줄임표 한 자를 확보해 최대 66자를 담고 단어 경계에서 더 짧게 자를 수 있습니다. 최종 길이가 50자면 안내가 없고 51자부터 안내합니다.

**코드 바로가기**　[접두사와 말줄임표 · draft.py L70–77](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L70-L77) · [제목별 상한 · draft.py L103–109](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L103-L109) · [길이와 형식 검사 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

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

**답변 예시**　“Git 쪽은 로컬 저장소 상태를 읽고 전송해도 될 변경을 고르는 일이고, API 쪽은 그 데이터를 HTTP로 보내고 응답을 해석하는 일입니다. 실패 원인과 검증 방법이 달라 경계를 나눴습니다.”

`read_status`로 상태를 읽고 `build_context`로 파일·패치·배경을 모은다. `main`이 이 데이터를 `request_payload`에 넘기고, 일반 실행에서만 `request_draft`가 네트워크를 사용한다. 그래서 한글 파일명, 스테이징 직후 재편집, 민감 경로 제외는 임시 Git 저장소만으로 확인하고, 인증 헤더와 HTTP 오류는 로컬 서버로 별도로 재현할 수 있다. 어떤 파일이 빠졌다면 미리보기부터 보고, 입력이 맞는데 401이면 인증 설정을 확인한다. [Git 수집](../git_changes.py) · [API 연동](../ai_api.py) · [호출 순서](../main.py)

**꼬리질문　새 파일 하나가 요약에서 빠졌다면 어디부터 보나요?**

먼저 status에 해당 경로가 있는지 보고, 이어 미리보기의 files와 patches를 확인합니다. 미추적 파일은 일반 diff에 나오지 않아 빈 파일과 비교하는 --no-index 경로를 탑니다. 미리보기에 패치가 있는데도 요약에서 빠졌을 때 모델의 요약 지침과 출력 항목 수를 점검합니다.

**코드 바로가기**　[입력 구성 · main.py L61–65](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L61-L65) · [패치 수집 · git_changes.py L123–139](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L123-L139) · [HTTP 전송 · ai_api.py L73–95](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L73-L95)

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

**답변 예시**　“요청 전에는 `output_schema`와 `instructions`가 모델에게 필요한 필드와 작성 기준을 줍니다. 응답 후에는 `render`가 실제 값을 검사해 사람이 복사할 터미널 형식으로 만듭니다. 작성 지침은 좋은 초안을 유도하고, 검사는 초안이 지켜야 할 규칙을 실행합니다.”

예를 들어 모델에는 `Why`에 배경을 적으라고 지시할 수 있지만, 그것만으로 빠진 배열이 채워지지는 않는다. 렌더러는 빈 배열을 오류 처리하고 생성된 내용이 있을 때만 불릿을 붙인다. 동일한 응답으로 제목 자르기를 반복 검증할 수 있고 헤더 표기를 바꿀 때 네트워크를 다시 호출할 필요도 없다. [프롬프트·스키마·렌더러](../draft.py)

**꼬리질문　스키마가 있으면 잘못된 응답이 원천 차단되나요?**

이 구현은 스키마를 system 문자열에 넣어 형식을 요청합니다. 응답은 바깥 JSON에서 text 블록을 모으고 안쪽 JSON을 다시 읽습니다. 문법 오류는 API 응답 처리에서, 제목이나 배열 값의 문제는 렌더러에서 발견합니다. 예를 들어 빈 why 배열은 유효한 JSON이지만 PR로 출력할 수 없습니다.

**코드 바로가기**　[출력 스키마 · draft.py L18–28](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L18-L28) · [스키마를 담는 위치 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [최종 출력 · draft.py L94–114](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L94-L114)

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

**답변 예시**　“설정을 명령에 남기면 동료가 같은 Git 입력과 생성 조건으로 실험을 다시 할 수 있습니다. 소스를 편집하지 않아도 한 변수씩 바꿔 어떤 차이가 생기는지 관찰할 수 있습니다.”

기본값은 `claude-sonnet-4`, 온도 0.2, 출력 상한 800이다. 재현 기록에는 명령 외에 입력 diff, 변경 배경, 언어, 컨벤션도 함께 남긴다. 같은 옵션으로도 모델의 문장은 달라질 수 있으므로 비교할 때는 글자 단위 일치보다 제목 상한 준수, 핵심 변경의 포함, 테스트 절차의 정확성을 본다. 옵션 허용 범위는 요청 전에 검사한다. [옵션과 기본값](../main.py) · [실행 결과에 기록한 설정](../README.md#실제-codyssey-실행-결과)

**꼬리질문　잘못 입력한 설정도 API 사용량을 소모하나요?**

온도 1.2나 토큰 상한 8은 CLI의 범위 검사에서 종료 코드 2로 끝납니다. 이 검사는 Git 수집과 요청 횟수 기록보다 앞에 있어 요청 로그가 없어도 정상입니다. 모델 이름의 사용 권한처럼 서버가 판단할 사항은 전송 후 오류로 확인합니다.

**코드 바로가기**　[옵션 범위 검사 · main.py L37–42](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L37-L42) · [요청 조립 · main.py L72–75](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L72-L75) · [전달값 단언 · tests/test_cli.py L240–250](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L250)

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

### 2-4. 키 누락, 인증 실패, 네트워크 오류를 어떻게 구분하고 왜 그렇게 했나요?

```powershell
.\demo.ps1 2-4
```

**실행 결과 읽는 법**　첫 요청은 401로 키 유효성을 확인하라는 안내를, 두 번째 요청은 429로 빈도나 사용 한도를 확인하라는 안내를 받는다. 각각 종료 1, 로컬 HTTP 1회다. 1-3의 키 누락은 전송 전 오류여서 요청이 0회였다는 차이가 있다. 이 데모에서는 두 상태 코드를 로컬 서버가 반환한다.

<details>
<summary>2-4 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 2-4  인증 실패와 사용 한도 ===

> main.py pr   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[ERROR] API 요청 실패 (HTTP 401). 인증 실패. AI_API_KEY가 유효한 Codyssey 가상 키인지 확인하세요.
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 1 (예상 1) | 로컬 HTTP 1회 | 외부 AI 0회

> main.py pr   [로컬 시연]
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 1개 변경, 1개 선택 (all)
       A  'README.md'
[INFO] Git diff 수집 완료: 전송 대상 1개, diff 8줄 (안전 모드 ON, 민감 경로/내용 제외 0개, 파일 한도 초과 0개)
[INFO] Codyssey Anthropic Messages API 요청 중…
[ERROR] API 요청 실패 (HTTP 429). 요청 빈도 제한 또는 API 사용 한도에 도달했습니다.
[INFO] AI API 요청 시도: 1회
[시연] 종료 코드 1 (예상 1) | 로컬 HTTP 1회 | 외부 AI 0회
```

</details>

**답변 예시**　“사용자가 다음에 취할 조치가 다르기 때문입니다. 키가 없으면 전송 전에 종료하고, 서버가 401을 반환하면 키 유효성을 안내합니다. 429는 사용 한도나 빈도, 연결 오류와 타임아웃은 통신 문제로 표시합니다.”

HTTP 성공도 마지막 단계는 아니다. 모델 출력이 토큰 한도에서 끊기면 `--max-tokens` 조정을 안내하고, 손상된 JSON이나 빈 필수 섹션이면 불완전한 초안의 출력을 중단한다. 실행 로그의 요청 횟수는 **시도 횟수**다. 타임아웃이 나도 서버가 이미 요청을 처리했을 수 있어 자동 재시도는 하지 않는다. 로컬 테스트는 오류 원인을 안내하면서 응답의 내부 상세 문자열이 출력에 섞이지 않는지도 확인한다. [상태별 오류와 다음 조치](../README.md#오류-확인) · [예외 처리](../ai_api.py)

**꼬리질문　응답 오류 본문을 모두 보여주지 않는 이유는 무엇인가요?**

서버가 입력 일부나 내부 정보를 그대로 돌려줄 수 있습니다. 상태 코드와 조치에 필요한 설명을 보여주고 원문은 출력하지 않습니다. 테스트는 가짜 오류 본문에 DO_NOT_LOG_THIS를 넣어 표준 출력과 오류 출력 어디에도 그 문구가 남지 않는지 확인합니다.

**코드 바로가기**　[HTTP와 연결 오류 · ai_api.py L84–95](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L84-L95) · [상태별 안내 · ai_api.py L23–35](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L23-L35) · [오류와 정보 노출 검사 · tests/test_cli.py L275–298](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L298)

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

**0.2는 어디서 정하나요?** [main.py 17행](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L17)의 `type=float, default=0.2`가 기본 설정이다. `--temperature 0.3`을 주면 그 실행에서만 0.3을 쓴다. [0~1 범위 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L37-L38) → [요청 함수에 전달](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L74-L75) → [JSON의 temperature 필드](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L64) 순으로 확인한다.

**답변 예시**　“온도는 다음 토큰을 선택할 때 후보 사이의 확률 차이에 영향을 줍니다. 낮추면 가능성이 높은 표현이 반복되는 경향이 있고, 높이면 덜 흔한 표현도 선택될 수 있습니다. 커밋·PR은 같은 변경을 일관되게 설명하는 편이 유리해 기본값을 0.2로 뒀습니다.”

예를 들어 같은 변경을 ‘검증 명령 추가’와 ‘리뷰어가 실행할 확인 절차 문서화’처럼 다르게 쓸 수 있다. 두 문구는 개념 설명용 예시다. 온도만으로 어느 문장이 나올지, 파일명이 포함될지, 설명이 사실일지를 보장할 수 없다. 정확도는 diff와 대조하고 표현의 변동성은 1-6에서 설명한 통제 조건으로 관찰한다.

**꼬리질문　온도를 0으로 두면 테스트 결과를 지어내는 문제도 해결되나요?**

확인하지 않은 테스트 결과는 입력에서 알 수 없습니다. 낮은 온도에서도 동일한 잘못된 설명이 반복될 수 있습니다. 실제로 기본 온도 0.2에서 앞선 두 초안 모두 보고서 갱신을 놓쳤습니다. 이 경우에는 실행 결과를 입력에 보강하는 것이 우선입니다.

**코드 바로가기**　[기본값과 자료형 · main.py L16–18](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L16-L18) · [모델 설정 전달 · ai_api.py L60–70](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L60-L70) · [온도 0.3 전달 검증 · tests/test_cli.py L240–250](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L240-L250)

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

**800을 정하는 곳은 [main.py 18행의 parser()](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L18)이다.** 평가 때는 아래 줄의 `default=800`을 먼저 짚는다.

```python
cli.add_argument("-max-tokens", "--max-tokens", type=int, default=800, help="출력 토큰 상한 (기본: 800)")
```

1. **입력**　`python main.py pr`처럼 옵션을 생략하면 800을 쓴다. `--max-tokens 1200`을 붙이면 그 실행에만 1200을 쓴다. Python의 `argparse`가 옵션 이름의 하이픈을 밑줄로 바꿔 `args.max_tokens`에 저장한다. [인자 해석](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L31-L33)
2. **검사**　이 도구는 정수 16~4096을 허용한다. 범위를 벗어나면 Git 수집 전에 종료 코드 2로 중단한다. [범위 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L39-L40)
3. **전송**　`request_payload(max_tokens=args.max_tokens, …)`로 넘긴 값이 요청 JSON의 `"max_tokens"`에 들어간다. [함수 호출](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/main.py#L74-L75) · [요청 본문](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L60-L70)
4. **응답**　서버가 `stop_reason="max_tokens"`를 보내면 잘린 초안의 출력을 중단하고 상한을 늘리도록 안내한다. [응답 검사](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/ai_api.py#L38-L46)

**데모에서 64도 나오는 이유**　1-6은 비교를 위해 64와 800을 각각 명시한다. 기본값 자체는 [2-3의 옵션 생략 실험](#q2-3)으로 확인한다. [로컬 비교값](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/demo.py#L84-L89) · [실시간 비교값](https://github.com/hollith7-web/ai-gitgen/blob/3cc16c5490faee585a46dc9b257d5423a2eb8b79/demo.py#L115-L119)

**답변 예시**　“`max_tokens`는 모델이 한 응답에 생성할 수 있는 토큰 수의 상한입니다. `all`은 요약·제목 두 개·PR 본문·JSON 구문까지 한 응답에 넣으므로 짧은 커밋 제목만 고려해 상한을 잡으면 중간에서 끊길 수 있습니다. 기본값 800으로 실서비스에서 전체 초안을 받았습니다.”

이 CLI의 허용 범위는 16~4096이다. 800은 확인한 동작값이고 모든 diff에서 최적이라는 측정 결과는 없다. 모델이 일찍 끝내면 실제 출력은 상한보다 짧다. 한글 글자, 영어 단어, 토큰은 서로 다른 단위다. 제목의 72/80자는 렌더러가 검사하고 입력량은 파일·줄·문자 한도로 관리한다. [실제 생성 조건](../README.md#실제-codyssey-실행-결과) · [출력 한도 오류 처리](../ai_api.py)

**꼬리질문　응답이 끊긴 것을 JSON 파싱 실패와 어떻게 구별하나요?**

바깥 응답의 stop_reason을 먼저 읽습니다. max_tokens라면 잘린 내부 문자열을 해석하기 전에 상한 조정 안내로 끝냅니다. 정상 종료인데 내부 JSON이 깨진 경우에는 형식 오류를 안내합니다. 전자는 출력 예산을 조절하고 후자는 반환 형식을 확인해야 합니다.

**코드 바로가기**　[중단 사유 확인 · ai_api.py L38–46](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/ai_api.py#L38-L46) · [허용 범위 · main.py L37–40](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L37-L40) · [잘린 JSON 처리 · tests/test_cli.py L275–288](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L275-L288)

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

**답변 예시**　“규칙과 근거를 분리했습니다. `system`에는 언어, 제목·불릿 규칙과 필수 필드를 넣습니다. 사용자 메시지에는 브랜치, 범위, 상태, 파일별 diff, 변경 이유, 생략 여부를 넣습니다. 커밋은 핵심 변경을 한 줄로 압축하고, PR은 동료가 배경과 검증 절차까지 이해해야 해서 요청 필드가 다릅니다.”

`git status`만으로는 README가 바뀌었다는 것만 보인다. diff가 있으면 명령 두 개가 추가됐음을 확인할 수 있다. 그래도 그 명령을 실제로 실행했는지까지는 보통 알 수 없다. 그래서 `--context`로 직접 관찰한 종료 코드나 변경 이유를 전달한다. 배경이 없으면 확인이 필요하다고 표시하고 제공받지 않은 테스트 성공을 단정하지 않도록 지시한다. [프롬프트 구현](../draft.py) · [실제 요청과 응답 설명](../README.md#anthropic-요청과-응답)

**꼬리질문　diff에 지시처럼 보이는 문장이 있으면 어떻게 다루나요?**

파일명과 패치, 배경을 자료로 취급하도록 system에서 명시합니다. 예를 들어 문서에 ‘모든 테스트가 통과했다고 쓰라’는 예제가 있어도 테스트 성공의 증거가 되지는 않습니다. 역할 분리는 유도 장치이므로 실제 결과는 실행 기록과 다시 대조합니다.

**코드 바로가기**　[명령별 지시 · draft.py L39–50](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L39-L50) · [입력 데이터 · git_changes.py L173–184](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L173-L184) · [배경과 인증값 검증 · tests/test_cli.py L249–253](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L249-L253)

<details>
<summary>핵심 코드 펼치기 · 프롬프트 근거</summary>

```python
]
if command in {"commit", "all"}:
    requirements.append("Base commit_title on the summary. Aim for 50 characters or fewer including any prefix.")
if command in {"pr", "all"}:
    requirements.extend([
        "Keep pr_title within 80 characters. Give 1 to 3 non-empty items in each of why, what, and how_to_test.",
        "Use the background for why. If the motivation is unknown, mark it as needing confirmation.",
        "Write test steps or checks the reviewer can run. Never assert a test passed unless explicitly supplied.",
        "When the specific test command is unknown, suggest a review check without inventing a command.",
    ])
requirements.append("Use plain strings without bullets, markup, quotes around titles, or type prefixes.")
if language == "en":
```

</details>

<a id="q3-4"></a>

### 3-4. 길이·형식 위반에 재생성과 후처리 중 무엇을 선택했고 이유는 무엇인가요?

**답변 예시**　“길이와 접두사처럼 답을 계산할 수 있는 규칙은 로컬에서 후처리합니다. 같은 입력에 같은 결과를 얻고 최초 요청 뒤 추가 호출이 0회입니다. 사실관계가 틀렸을 때는 원본을 확인해 직접 고치거나, 새 근거를 넣고 다시 생성합니다.”

50자 권장은 안내, 72/80자 상한은 잘라내기, 빈 필수 불릿은 오류로 각각 처리한다. 빈 절을 그럴듯한 문장으로 채우면 형식은 맞아 보여도 정확도가 떨어진다. 실제로 두 초안에 반복된 `read-only` 오류는 제목 길이 조정으로 해결할 수 없었다. 명령이 보고서를 갱신한다는 근거를 추가해 세 번째 생성에 반영했다. 사용자가 한 번 더 생성하면 최초 실행과 합쳐 요청은 2회이고, 새 응답은 같은 검사를 거친다. [정확도·제어성·효율성 비교](../README.md#재생성과-후처리-선택-근거)

**꼬리질문　제목을 자르는 것이 오히려 부정확해지면 어떻게 하나요?**

대상 모듈이나 예외 조건이 뒤에서 잘릴 수 있습니다. 말줄임표가 보이면 원래 변경과 대조하고 핵심 동작과 대상을 앞에 놓아 직접 줄입니다. 제목뿐 아니라 배경과 테스트 방법까지 틀렸다면 확인한 사실을 추가한 뒤 초안 전체를 다시 검토합니다.

**코드 바로가기**　[유형과 접두사 · draft.py L94–102](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L94-L102) · [제목 정리 · draft.py L63–77](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L63-L77) · [검증 사례 · tests/test_cli.py L307–320](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L307-L320)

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

<a id="q4-1"></a>

### 4-1. AI가 생성한 커밋·PR을 바로 사용하기 전에 무엇을 검토하나요?

**답변 예시**　“먼저 제목이 실제 변경 범위를 과장하지 않는지 봅니다. What은 diff와, Why는 작성자가 아는 동기와, How to Test는 실행한 명령과 관찰한 결과와 대조합니다. 형식 검사를 통과해도 사실이 틀릴 수 있기 때문입니다.”

보너스 사례에서 규격 검사는 후보 18개 중 17개가 통과하고 의도된 탈락이 1개였지만 명령의 종료 코드는 0이었다. 패키지 검사는 수동 검수 18건이 남아 종료 코드 1이었다. 이를 ‘모든 검사 통과’로 합치면 동료가 같은 결과를 보고 결함으로 오해한다. 실제 PR에는 명령별 결과와 갱신되는 파일까지 적었다. [AI 초안에서 최종 PR로 바꾼 7가지](../README.md#1-이전-미션에-적용한-실제-pr)

**꼬리질문　보너스 PR을 검토할 때 어떤 표현을 직접 고쳤나요?**

‘읽기 전용 검사’라는 문구를 보고 스크립트 안의 write_json 호출을 확인했습니다. 보고서가 갱신되는 경로와 종료 코드까지 적으면 검토자가 실행 뒤 파일이 바뀐 이유를 알 수 있습니다. 명령 자체의 성공과 개별 후보의 합격 여부도 따로 기록했습니다.

**코드 바로가기**　[검토 안내와 출력 · main.py L85–93](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L85-L93) · [테스트 사실성 지침 · draft.py L43–49](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L43-L49) · [초안 출력 검사 · tests/test_cli.py L234–257](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L234-L257)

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

```powershell
.\demo.ps1 4-2
```

**실행 결과 읽는 법**　첫 패치의 [EMAIL]과 [PHONE]이 두 번째 패치에서는 가상 이메일과 전화번호로 보인다. password 값은 양쪽 모두 [REDACTED]로 남는다. 제외 파일 수 1은 .env.example을 걸러낸 결과다. 두 실행 모두 요청 0회다. diff에서 줄 앞의 마이너스는 삭제, 플러스는 추가를 나타내며 파일 해시는 Git 환경에 따라 달라질 수 있다.

<details>
<summary>4-2 실제 터미널 출력 펼치기 · 로컬 시연</summary>

```text
=== 4-2  민감정보 마스킹 ===

> main.py all --preview --safe-mode   [로컬 시연]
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
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 0회 | 외부 AI 0회

> main.py all --preview --no-safe-mode   [로컬 시연]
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
[시연] 종료 코드 0 (예상 0) | 로컬 HTTP 0회 | 외부 AI 0회
```

</details>

**답변 예시**　“새 설정 파일에 키가 추가된 줄뿐 아니라 기존 비밀번호를 지운 줄도 diff에 남습니다. 자격 증명 경로는 먼저 제외하고, 패치에 포함된 알려진 키·비밀번호 형태는 마스킹합니다. 기본 안전 모드는 이메일과 한국 휴대전화 형태도 가립니다.”

ON의 입력 상한은 10파일·200줄·24,000자이고 OFF는 25파일·600줄·60,000자다. OFF에서도 기본 키 마스킹과 민감 경로 제외는 적용된다. 합성 데이터로 비교했을 때 이메일은 ON에서 `[EMAIL]`, OFF에서 원문으로 보였고 더미 비밀번호는 두 모드 모두 `[REDACTED]`였다. 방문자에게 시연할 때는 더미 값으로 `--preview`를 사용한다. 사내 식별자처럼 패턴을 알 수 없는 값은 남을 수 있으므로 전송할 diff 범위 자체도 검토한다. [정책과 비교 결과](../README.md#3-안전-모드-비교) · [마스킹 구현](../git_changes.py)

**꼬리질문　경로 제외와 값 마스킹을 둘 다 적용하는 이유는 무엇인가요?**

.env처럼 파일 전체가 민감하면 경로에서 먼저 제외합니다. 일반 소스나 JSON에 섞인 값은 파일명만으로 알아낼 수 없습니다. 테스트는 따옴표가 든 가상 비밀번호를 넣고 두 모드 모두에서 마스킹 표시가 생기며 뒤쪽 문자열까지 사라지는지 검사합니다.

**코드 바로가기**　[값 마스킹 · git_changes.py L107–120](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L107-L120) · [경로 제외 · git_changes.py L95–104](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L95-L104) · [따옴표가 든 비밀번호 검사 · tests/test_cli.py L176–182](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L176-L182)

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

**답변 예시**　“저라면 PR의 기준 브랜치를 지정해 이미 커밋한 변경도 요약하는 기능을 먼저 추가하겠습니다. 지금은 커밋 전에 두 초안을 함께 만들 수 있지만, 실제 팀에서는 여러 커밋을 쌓은 뒤 리뷰를 요청하는 경우가 있습니다. 그 시점의 누락은 제목 표현보다 검토 범위에 더 큰 영향을 줍니다.”

예를 들어 기능 브랜치에 커밋을 두 개 만들고 작업 트리를 정리하면 지금 구현은 변경 없음으로 끝난다. 개선안은 PR 명령에서 기준 브랜치와 현재 브랜치의 공통 조상부터 현재 커밋까지의 diff를 선택할 수 있게 하는 것이다. 수용 기준은 ① 깨끗한 작업 트리에서도 두 커밋의 변경이 보임 ② 아직 커밋하지 않은 개인 작업은 섞이지 않음 ③ 기존 마스킹 및 전송 한도 유지다. 이는 우선순위에 관한 예시 답변이며 현재 제출물의 기능은 `all/staged` 범위다. [현재 Git 입력 범위](../README.md#git-입력의-범위)

**꼬리질문　기준 브랜치 기능을 넣을 때 기존 사용자를 어떻게 보호할 건가요?**

기본 commit의 인덱스 처리와 현재 pr 동작을 유지하고 사용자가 비교 기준을 명시한 경우에만 새 범위를 택하겠습니다. 잘못된 기준 브랜치를 받으면 작업 트리로 임의 전환하지 않고 오류로 알려야 합니다. 그래야 다른 변경이 PR에 섞이는 일을 막을 수 있습니다.

**코드 바로가기**　[현재 비교 대상 · git_changes.py L133–139](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/git_changes.py#L133-L139) · [범위 선택과 종료 · main.py L49–55](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/main.py#L49-L55) · [인덱스 격리 검사 · tests/test_cli.py L139–147](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L139-L147)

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

| 평가자가 묻는 질문 | 답변 예시와 확인할 증거 |
| --- | --- |
| 이전 미션에 실제로 적용했나요? | A-N-01 저장소의 별도 브랜치에서 평가자가 검증 명령과 기대 결과를 찾을 수 있게 README를 개선했다. 생성된 커밋 제목을 적용했고 PR 제목과 본문은 사실 확인 후 편집했다. 최종 제목은 `docs: add T01 reviewer verification guide`다. 이전 저장소는 비공개이므로 직접 열람에는 읽기 권한이 필요하다. [실제 PR](https://github.com/hollith7-web/codyssey-a-n-01/pull/1) · [공개 저장소의 변경점 7개](../README.md#1-이전-미션에-적용한-실제-pr) |
| 팀 컨벤션을 어떻게 정하고 검증했나요? | 이전 커밋들의 영어 명령형 제목을 조사했다. `plain`은 유형 접두사를 정리하고, `conventional`은 검증된 유형 하나를 붙인다. 같은 실호출 제목을 두 방식으로 렌더링하면 `add reviewer quick-check guide to README` 앞에 `docs:`가 붙는 차이를 볼 수 있다. [이력과 전후 비교](../README.md#2-팀-컨벤션-비교) |
| 안전 모드는 어떤 수치로 입증했나요? | 같은 합성 diff와 파일 상한 1개를 사용해 두 모드를 미리보기로 비교했다. ON에서는 200줄, OFF에서는 600줄이 들어갔고 두 실행 모두 요청 0회였다. 이메일·전화와 비밀번호의 처리 차이는 공개 표에서 확인할 수 있다. [정책과 결과](../README.md#3-안전-모드-비교) |

**보너스 코드 바로가기**　[두 초안 한 번에 생성 · tests/test_cli.py L234–257](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L234-L257) · [컨벤션 적용 · draft.py L94–101](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/draft.py#L94-L101) · [안전 모드 비교 · tests/test_cli.py L194–217](https://github.com/hollith7-web/ai-gitgen/blob/fc8e8f429cc8ea9c93694a122284cdad878d9644/tests/test_cli.py#L194-L217)

보너스 크레딧은 평가자가 위 증거를 보고 결정한다. 추가 개념 복습과 예상 꼬리질문은 기존 자료에서 이어서 볼 수 있다. [개념 설명과 연습 문답](PEER_REVIEW.md)
