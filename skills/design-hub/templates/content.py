"""분석 · 설계 허브의 원본. HTML은 build.py가 만들므로 이 파일만 고친다.

빌드: python3 build.py <이 폴더>/content.py
글 표기: `코드`  **굵게**  [글자](#항목id)
status: 구현됨(source 필수) / 예정 / 확인 필요
필요 없는 장은 CHAPTERS에서 지운다. 아래 값은 모두 예시 자리이므로 실제 내용으로 바꾼다.
"""

SITE = {
    "name": "프로젝트 이름",
    "updated": "YYYY-MM-DD",
    "intro": "무엇을 하는 시스템인지 한두 문장으로 적습니다.",
}

CHAPTERS = [
    {"id": "screens", "title": "화면", "items": [
        {"id": "scr-main", "title": "화면 이름", "status": "확인 필요", "body": [
            "이 화면에서 사용자가 하는 일.",
            # {"image": "img/main.svg", "alt": "화면 그림. 번호는 아래 표와 대응"},
            [("번호", "보이는 것", "데이터", "동작"),
             ("1", "목록", "[API 이름](#api-list)", "누르면 일어나는 일")],
        ]},
    ]},
    {"id": "flows", "title": "흐름", "items": [
        {"id": "flow-main", "title": "흐름 이름", "status": "확인 필요", "body": [
            {"lanes": ["화면", "서버", "저장"],
             # 이름: (줄, 칸, 제목, 설명, 연결할 항목 id). 마지막 값은 생략할 수 있다
             "nodes": {"ui": (0, 0, "화면 이름", "", "scr-main"),
                       "api": (1, 0, "API 이름", "", "api-list"),
                       "db": (2, 0, "테이블 이름", "", "tb-main")},
             # (어디서, 어디로, 내용). 실패 경로는 네 번째 값에 "실패"
             "edges": [("ui", "api", "요청"), ("api", "db", "조회"), ("api", "ui", "오류 안내", "실패")]},
        ]},
    ]},
    {"id": "system", "title": "시스템", "items": [
        {"id": "sys-map", "title": "구성도", "status": "확인 필요", "body": [
            {"nodes": {"web": (0, 0, "웹", "실행 위치"), "server": (0, 1, "서버", "실행 위치")},
             "edges": [("web", "server", "통신 방식")]},
        ]},
    ]},
    {"id": "states", "title": "상태", "items": [
        {"id": "st-main", "title": "대상 이름", "status": "확인 필요", "body": [
            {"nodes": {"a": (0, 0, "처음 상태", "값"), "b": (0, 1, "다음 상태", "값")},
             "edges": [("a", "b", "바뀌는 조건")]},
        ]},
    ]},
    {"id": "api", "title": "API", "items": [
        {"id": "api-list", "title": "API 이름", "status": "확인 필요", "body": [
            "`GET /경로` 하는 일.",
            [("위치", "필드", "타입", "뜻"), ("응답", "`id`", "number", "설명")],
        ]},
    ]},
    {"id": "data", "title": "데이터", "items": [
        {"id": "tb-main", "title": "테이블 이름", "status": "확인 필요", "body": [
            [("열", "타입", "뜻"), ("`id`", "integer", "기본 키")],
        ]},
    ]},
    {"id": "rules", "title": "규칙", "items": [
        {"id": "rule-main", "title": "규칙 이름", "status": "확인 필요", "body": ["조건과 기준값. 경계값까지 적습니다."]},
    ]},
    {"id": "access", "title": "권한 · 오류", "items": [
        {"id": "acc-roles", "title": "권한", "status": "확인 필요", "body": [
            [("기능", "누가"), ("기능 이름", "역할")],
        ]},
        {"id": "err-codes", "title": "오류 응답", "status": "확인 필요", "body": [
            [("상태", "코드", "언제", "화면 문구"), ("404", "`not_found`", "조건", "문구")],
        ]},
    ]},
    # 선택: 실행 추적이나 품질 평가가 있는 프로젝트만 남긴다
    {"id": "trace", "title": "추적 · 평가", "items": [
        {"id": "trace-main", "title": "추적 항목", "status": "확인 필요", "body": ["무엇을 기록하고 무엇으로 합격을 판정하는지."]},
    ]},
    {"id": "plan", "title": "계획 · 결정", "items": [
        {"id": "D1", "title": "정해야 할 질문", "status": "확인 필요",
         "choice": "추천하는 선택", "reason": "추천하는 이유", "body": []},
        {"id": "plan-order", "title": "구현 순서", "status": "예정", "body": [
            [("순서", "만드는 것", "확인 기준"), ("1", "작업", "무엇을 보면 끝난 것인지")],
        ]},
    ]},
]
