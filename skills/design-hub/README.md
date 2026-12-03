# design-hub

코드베이스와 앞으로 만들 설계를 **여러 페이지짜리 정적 HTML 허브**로 정리하는 [Claude Code](https://claude.com/claude-code) 스킬입니다.

## 하는 일

- 화면, 흐름, 시스템, 상태, API, 데이터, 규칙, 권한 · 오류, 계획 · 결정을 장으로 나누고 서로 연결
- 항목마다 구현됨 / 예정 / 확인 필요 표시, 정해야 할 것은 D 번호와 추천안으로 정리
- 링크를 누르면 옆 패널로 열리고, 패널 안의 링크는 다음 패널로 이어짐
- 끊긴 링크가 있으면 위치를 알려 주고 빌드 실패
- 서버와 인터넷 없이 파일로 열림. 빌드에는 Python 3.9 이상만 필요

## 설치

```bash
npx skills add dahun428-fx/work_tools --skill design-hub -g -a claude-code -y
```

npx를 쓸 수 없으면 이 폴더를 `~/.claude/skills/design-hub`(개인 전역) 또는 `<프로젝트>/.claude/skills/design-hub`(프로젝트 공유)에 복사합니다.

## 사용 예

```
이 저장소를 분석해서 설계 허브로 만들어 줘.
예약 기능 설계를 설계 허브에 예정으로 추가해 줘.
```

## 예시

[`examples/book-loan`](examples/book-loan)은 가상의 도서관 대출 앱으로 채운 허브입니다. 저장소를 내려받아 `index.html`을 브라우저로 엽니다. 추적 · 평가 장은 이 앱에 필요 없어 뺐습니다.

```bash
python3 scripts/build.py examples/book-loan/content.py   # 다시 만들기
```
