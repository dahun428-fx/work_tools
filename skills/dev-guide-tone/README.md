# dev-guide-tone

한국어 개발자 문서(개발자 가이드, 온보딩, 기술 표준, API·아키텍처 문서, README)의 **용어와 문체**를 개발자 기술 가이드 수준으로 쓰고 검수하는 [Claude Code](https://claude.com/claude-code) 스킬입니다.

## 하는 일

- 제목·메뉴는 기술 개념 명사구, 본문은 "합니다/입니다"로 통일
- 공식 명칭은 원문 유지, 일반 기술 개념은 한국어 + 최초 영문 병기 (예: 멱등성(Idempotency))
- 생활 비유·구어체를 실제 개념으로 교체 (예: Manifest "신분증" → "Agent 선언 명세")
- 인증/인가, Identity/Credential/Secret, 등록/승인/배포, 관측성/실행 추적/감사 구분
- MUST 강도, 구현 범위, 상태값·명령어는 그대로 보존
- 용어 사전 항목 형식(개념 ID / 권장 한국어 / 영문 / 정의 / 피할 표현 / 예외 / 근거)과 검수 결과 표 제공

비개발자용 기획서·보고서의 문체는 [`spec-tone`](../spec-tone)을 씁니다.

## 설치

```bash
npx skills add dahun428-fx/work_tools --skill dev-guide-tone -g -a claude-code -y
```

npx를 쓸 수 없으면 이 폴더를 `~/.claude/skills/dev-guide-tone`(개인 전역) 또는 `<프로젝트>/.claude/skills/dev-guide-tone`(프로젝트 공유)에 복사합니다.

## 사용 예

```
이 개발자 가이드 문체가 입문서 같아. dev-guide-tone으로 검수해 줘.
온보딩 문서 제목이랑 용어 정리해 줘.
```

## 예시

| 원문 | 변경 |
|---|---|
| 내 Agent가 production까지 가는 길 | Agent 수명주기와 프로덕션 승인 |
| 일부러 실패시켜 보기 | 인증 실패 및 멱등성 충돌 검증 |
| 비밀값 | 시크릿(Secret) 또는 자격증명(Credential), 문맥에 따라 |
| 필요한 증거 | 보안 검토 기록, 평가 결과, 롤백 검증 결과 |
