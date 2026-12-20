# VRC-Resources-Manager

[English](./README.md) · [简体中文](./README.zh-CN.md) · [日本語](./README.ja.md) · **한국어**

사용 중인 아바타에 맞는 의상을 찾고 카드를 눌러 Windows 탐색기에서 바로 열어 보세요. 같은 상품의 버전별 파일과 아바타별 패키지를 한 폴더에 모으고, 월드 리소스와 자작 프로젝트는 따로 관리할 수 있습니다.

[ZIP 다운로드](https://github.com/Abandio/VRC-Resources-Manager/archive/refs/heads/main.zip) · [일괄 등록 스킬](./.agents/skills/vrc-resource-import/SKILL.md) · [MIT 라이선스](./LICENSE)

![의상과 월드 리소스, Blender 프로젝트가 포함된 예시 화면](./docs/ko.png)

*화면에는 가상의 항목과 직접 제작한 일러스트를 사용했습니다. 다운로드 파일에는 관리 프로그램만 포함됩니다.*

## Windows에서 시작하기

1. [Python 3.12 이상](https://www.python.org/downloads/windows/)을 설치하세요. Python 런처를 설치하거나 Python을 PATH에 추가합니다. 쓰기 권한이 있는 폴더에 ZIP 파일 전체를 압축 해제하세요.
2. 처음 한 번 **Setup.cmd**를 실행하세요. 프로젝트 전용 `.venv`를 만들고 Pillow와 Requests를 다운로드합니다. 일괄 등록을 사용하려면 숨김 폴더인 `.agents`도 보관하세요.
3. **Start.cmd**를 실행한 뒤 창을 열어 두세요. 브라우저가 열리지 않으면 [로컬 라이브러리](http://127.0.0.1:17861/)에 접속하세요. 오른쪽 위 지구본에서 선택한 언어는 브라우저에 저장됩니다.
4. **리소스 추가**에서 이름, 구역, 분류를 입력하세요. 의상이라면 지원 아바타에 `Chiffon, Lime`처럼 입력할 수 있습니다. 새로 열린 폴더에 패키지와 선택 사항인 `cover.jpg`를 넣고 상단에서 새로고침을 누르세요.

설치 후에는 오프라인으로 이용할 수 있습니다. 일반적인 검색과 관리에는 Unity, 계정, AI 에이전트가 필요하지 않습니다.

## 리소스 찾기

**Ctrl K**로 검색창에 이동하세요. `#1`을 입력하면 지정한 번호를 찾습니다. 이름, 파일명, 메모, 아바타의 다른 이름도 검색할 수 있습니다. 지원 아바타와 분류, 파일 형식, 출처를 함께 필터링하세요. **상세**에서 호환성 판단 근거를 확인하고 탐색기에서 개별 파일을 선택할 수 있습니다. 표시 이름을 수정해도 실제 파일 이름은 유지됩니다.

## 폴더 구성

```text
Library/
  Avatar/1 Cloud Knit/
    Cloud_Knit_Chiffon.zip
    Cloud_Knit_Lime.zip
    cover.jpg
  World/2 Pine Retreat/
    Pine_Retreat.unitypackage
  Originals/3 Prism Study/
    prism.blend
    Textures/
```

세 구역 전체에서 각 번호를 한 번만 사용합니다. 압축 파일은 번호가 붙은 폴더 바로 아래에 두고, 프로젝트의 텍스처와 상대 경로는 유지하세요. 기존 번호 폴더는 새로고침하면 표시됩니다.

저장 위치를 바꾸려면 첫 실행 전에 [config.example.json](./config.example.json)을 `config.json`으로 복사하세요. `root`에 `E:/VRLibrary` 같은 전용 폴더의 절대 경로를 지정합니다. 포트가 충돌하면 `port`를 변경하고 다시 실행하세요. 라이브러리마다 해당 `data/` 폴더를 따로 보관하세요.

## 에이전트로 일괄 등록하기

다운로드한 파일을 `Inbox/`에 넣으세요. 로컬 폴더에 접근할 수 있는 에이전트에게 [AGENTS.md](./AGENTS.md)와 [등록 스킬](./.agents/skills/vrc-resource-import/SKILL.md)을 읽고 다음과 같이 작업하도록 요청할 수 있습니다.

> Inbox를 정리하고 같은 상품의 버전별 파일과 아바타별 패키지를 묶어 줘. 미리보기를 확인한 뒤 확실한 항목만 등록하고, 나머지는 따로 알려 줘.

프로젝트 폴더에서 PowerShell을 열면 먼저 검색과 확인만 할 수도 있습니다.

```powershell
$cli = '.\.agents\skills\vrc-resource-import\scripts\vrc_import.py'
& .\.venv\Scripts\python.exe $cli scan
& .\.venv\Scripts\python.exe $cli verify
```

에이전트는 계획을 검토한 후 등록합니다. 기본적으로 Inbox와 라이브러리에 흩어진 일반 패키지는 **이동**하고 외부 경로의 파일과 의존성이 있는 프로젝트는 복사합니다. 먼저 백업하세요. 지원 아바타는 파일명과 패키지 내부 경로에서 추정하므로 애매한 경우 확인이 필요합니다. 7z 및 RAR 목록을 읽으려면 [7-Zip](https://www.7-zip.org/)을 설치하세요.

미리보기는 BOOTH의 해당 상품 대표 이미지, 패키지에 포함된 이미지, 실제 Blender 또는 Prefab 화면 순으로 확인합니다. 적절한 이미지가 없으면 비워 둡니다. BOOTH 검색은 인터넷을 사용하며, 로컬 파일만 사용하도록 요청할 수도 있습니다. 프로그램은 백그라운드에서 폴더를 감시하지 않습니다.

## 유지 관리와 개인정보

- 리소스 폴더, `data/`, `config.json`을 백업하세요. 일괄 등록을 되돌리려면 외부 원본과 `work/import-previews/`도 보관하세요. 목록 정보만으로 삭제된 리소스를 복구할 수 없습니다.
- 서비스는 `127.0.0.1`에서만 연결을 받으며 요청이 30분 동안 없으면 종료됩니다. **Start.cmd**로 다시 연결하세요. 실행에 실패하면 `manager.log`를 확인하세요.
- 구매한 리소스, 표지, 등록 계획, 로그를 공개 저장소나 이슈에 첨부하지 마세요. 리소스에는 제작자별 이용 약관이 적용됩니다. 이 프로젝트는 VRChat 및 BOOTH와 독립적으로 운영됩니다.
- 설치 후 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`로 오프라인 테스트를 실행합니다. 화면 번역은 [web/i18n.js](./web/i18n.js)에서 수정할 수 있습니다.
