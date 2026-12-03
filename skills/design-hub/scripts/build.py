"""content.py를 정적 HTML 허브로 만든다. 표준 라이브러리만 쓴다.

사용: python3 build.py <폴더>/content.py   → 같은 폴더에 HTML, hub.css, hub.js, data.js 생성
링크나 필수 항목이 잘못되면 목록을 출력하고 아무 파일도 쓰지 않은 채 종료 코드 1로 끝난다.
"""
import html
import json
import re
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

STATUS = {"구현됨": "done", "예정": "plan", "확인 필요": "open"}
MARK = "<!-- design-hub: content.py에서 생성. 직접 고치지 않는다 -->"
esc = html.escape
errors, page_of = [], {}   # page_of: 항목 id → 페이지 파일
where = ""                 # 지금 만드는 항목. 오류 메시지에 쓴다


def fail(message):
    errors.append(f"[{where}] {message}")


def link_attrs(target):
    if target.startswith("#"):
        if target[1:] not in page_of:
            fail(f"없는 항목으로 가는 링크: {target}")
        return f'href="{page_of.get(target[1:], "")}{esc(target)}" data-item="{esc(target[1:])}"'
    if not re.match(r"https?://", target) and target not in pages and (target in old_pages or not (OUT / target).is_file()):
        fail(f"없는 파일: {target}")
    return f'href="{esc(target)}"'


def tag(status):
    return f'<span class="tag {STATUS[status]}">{status}</span>'


def inline(text):
    """`코드`, **굵게**, [글자](#항목id)"""
    if text in STATUS:
        return tag(text)
    out = []
    for part in re.split(r"(`[^`]+`)", str(text)):
        if re.fullmatch(r"`[^`]+`", part):
            out.append(f"<code>{esc(part[1:-1])}</code>")
            continue
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(part))
        out.append(re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f"<a {link_attrs(html.unescape(m[2]))}>{m[1]}</a>", part))
    return "".join(out)


def table(head, *rows):
    for r in rows:
        if len(r) != len(head):
            fail(f"표의 칸 수가 머리글과 다름: {r}")
    body = "".join("<tr>" + "".join(f'<td data-th="{esc(h)}"><div>{inline(c)}</div></td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return "<table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + f"</tr></thead><tbody>{body}</tbody></table>"


# ---------- 그림 ----------
# 상자는 격자에 놓고 선은 상자 사이 틈으로만 지난다. 선마다 자리를 따로 주고
# 설명은 번호로 바꿔 아래 표에 적으므로 선과 글자가 겹치지 않는다.
BOX_H, EDGE, STEP = 56, 28, 14   # 상자 높이, 번호가 놓이는 여백, 나란한 선 간격
PORTS = [0, 24, -24, 48, -48, 72, -72]


def text_width(s, size):
    return sum(size if ord(c) > 0x1100 else size * .62 for c in s)


def diagram(d):
    nodes, lanes = d["nodes"], d.get("lanes", [])
    cells = {n[:2] for n in nodes.values()}
    if len(cells) < len(nodes):
        fail("그림에서 같은 줄, 같은 칸에 놓인 상자가 있음")
    unknown = {x for e in d["edges"] for x in e[:2]} - set(nodes)
    if unknown or (lanes and max(r for r, _ in cells) >= len(lanes)):
        fail(f"그림에 없는 상자나 레인을 씀: {', '.join(sorted(unknown)) or '레인 수보다 큰 줄 번호'}")
        return ""
    rows = len(lanes) or max(r for r, _ in cells) + 1
    cols = max(c for _, c in cells) + 1
    taken, tracks, channels = set(), defaultdict(list), Counter()

    def port(keys, choices):   # 모든 keys 에서 비어 있는 첫 자리
        for p in choices:
            if not taken & {(k, p) for k in keys}:
                taken.update((k, p) for k in keys)
                return p

    def track(gap, a, b):      # 가로 선이 쓸 줄. 구간이 안 겹치면 같은 줄을 나눠 쓴다
        lo, hi = sorted((a, b))
        for i, used in enumerate(tracks[gap]):
            if all(hi < l or h < lo for l, h in used):
                used.append((lo, hi))
                return i
        tracks[gap].append([(lo, hi)])
        return len(tracks[gap]) - 1

    def straight(a, b):
        (r1, c1), (r2, c2) = a, b
        if a != b and c1 == c2:
            lo, hi = sorted((r1, r2))
            if not any((r, c1) in cells for r in range(lo + 1, hi)):
                p = port([("v", g, c1) for g in range(lo + 1, hi + 1)], PORTS)
                return p is not None and ("v", p)
        if a != b and r1 == r2:
            lo, hi = sorted((c1, c2))
            if not any((r1, c) in cells for c in range(lo + 1, hi)):
                p = port([("h", r1, g) for g in range(lo + 1, hi + 1)], [0, 20, -20])
                return p is not None and ("h", p)

    def bent(a, b):
        (r1, c1), (r2, c2) = a, b
        g1, g2 = (r1 + 1, r2) if r1 < r2 else (r1, r2 + 1) if r1 > r2 else (r1 + 1, r1 + 1)
        side = 1 if c2 >= c1 else -1
        p1 = port([("v", g1, c1)], sorted(PORTS, key=lambda p: (p * side < 0, abs(p))))
        p2 = port([("v", g2, c2)], sorted(PORTS, key=lambda p: (p * side > 0, abs(p))))
        if p1 is None or p2 is None:
            fail("그림에서 한 상자에 선이 너무 많이 모임. 그림을 나누세요")
            return None
        if g1 == g2:
            return "b", p1, p2, (g1, track(g1, c1, c2)), None, None
        ch = c2 if c1 < c2 else c2 + 1
        channels[ch] += 1
        return "b", p1, p2, (g1, track(g1, c1, ch - .5)), (g2, track(g2, ch - .5, c2)), (ch, channels[ch] - 1)

    ends = [(nodes[e[0]][:2], nodes[e[1]][:2]) for e in d["edges"]]
    routes = [straight(a, b) for a, b in ends]   # 곧은 선이 가운데 자리를 먼저 쓴다
    routes = [r or bent(a, b) for r, (a, b) in zip(routes, ends)]
    if None in routes:
        return ""

    box_w = max([172] + [max(text_width(n[2], 14), text_width(n[3], 12)) + 28 for n in nodes.values()])
    busy_v, busy_h = {k[1] for k, _ in taken if k[0] == "v"}, {k[2] for k, _ in taken if k[0] == "h"}
    gap_h = [EDGE * 2 + STEP * len(tracks[g]) if g in busy_v else 32 for g in range(rows + 1)]
    gap_w = [EDGE * 2 + STEP * channels[g] if g in busy_h or channels[g] else 32 for g in range(cols + 1)]
    left = max([0] + [text_width(x, 13) + 24 for x in lanes])
    X = [left + sum(gap_w[:c + 1]) + box_w * c for c in range(cols)]
    Y = [sum(gap_h[:r + 1]) + BOX_H * r for r in range(rows)]
    width, height = X[-1] + box_w + gap_w[-1], Y[-1] + BOX_H + gap_h[-1]
    track_y = lambda t: (Y[t[0]] - gap_h[t[0]] if t[0] < rows else Y[-1] + BOX_H) + EDGE + STEP * (t[1] + .5)
    chan_x = lambda t: (X[t[0]] - gap_w[t[0]] if t[0] < cols else X[-1] + box_w) + EDGE + STEP * (t[1] + .5)

    out = []
    for i, lane in enumerate(lanes):
        top = Y[i] - gap_h[i] / 2 if i else 0
        bottom = Y[i] + BOX_H + gap_h[i + 1] / 2 if i + 1 < rows else height
        out.append(f'<rect class="lane{i % 2}" y="{top:g}" width="{width:g}" height="{bottom - top:g}"/><text class="lane" x="12" y="{Y[i] + BOX_H / 2 + 5:g}">{esc(lane)}</text>')
    badges = []
    for i, (edge, route, ((r1, c1), (r2, c2))) in enumerate(zip(d["edges"], routes, ends), 1):
        mid = lambda c: X[c] + box_w / 2
        if route[0] == "h":
            y, s = Y[r1] + BOX_H / 2 + route[1], 1 if c1 < c2 else -1
            pts = [(mid(c1) + s * box_w / 2, y), (mid(c2) - s * box_w / 2, y)]
            badge = pts[0][0] + s * 14, y
        else:
            p1, p2 = (route[1], route[1]) if route[0] == "v" else route[1:3]
            down = r1 <= r2
            y1 = Y[r1] + BOX_H * down
            y2 = Y[r2] + BOX_H * (r1 >= r2)
            x1, x2 = mid(c1) + p1, mid(c2) + p2
            pts = [(x1, y1)]
            if route[0] == "b":
                t1, t2, ch = route[3:]
                pts.append((x1, track_y(t1)))
                if ch:
                    pts += [(chan_x(ch), track_y(t1)), (chan_x(ch), track_y(t2))]
                pts.append((x2, track_y(t2 or t1)))
            pts.append((x2, y2))
            badge = x1, y1 + (14 if down else -14)
        kind = " fail" if "실패" in edge[3:] else ""
        out.append(f'<polyline class="edge{kind}" points="{" ".join(f"{x:g},{y:g}" for x, y in pts)}"/>')
        badges.append(f'<circle class="{kind}" cx="{badge[0]:g}" cy="{badge[1]:g}" r="9"/><text class="no" x="{badge[0]:g}" y="{badge[1] + 4:g}">{i}</text>')
    for r, c, name, sub, *target in nodes.values():
        x, y, cx = X[c], Y[r], X[c] + box_w / 2
        box = (f'<rect class="box" x="{x:g}" y="{y:g}" width="{box_w:g}" height="{BOX_H}" rx="4"/>'
               f'<text class="name" x="{cx:g}" y="{y + (24 if sub else 33)}">{esc(name)}</text><text class="sub" x="{cx:g}" y="{y + 43}">{esc(sub)}</text>')
        out.append(f"<a {link_attrs('#' + target[0])}>{box}</a>" if target else box)
    svg = f'<div class="figure"><svg width="{width:g}" height="{height:g}" viewBox="0 0 {width:g} {height:g}" role="group" aria-label="그림. 번호 설명은 아래 표">{"".join(out + badges)}</svg></div>'
    return svg + table(("번호", "연결", "내용"), *[(i, f"{nodes[e[0]][2]} → {nodes[e[1]][2]}", ("**실패** " if "실패" in e[3:] else "") + e[2]) for i, e in enumerate(d["edges"], 1)])


# ---------- 항목과 페이지 ----------
def block(b):
    if isinstance(b, str):
        return f"<p>{inline(b)}</p>"
    if isinstance(b, list):
        return table(*b)
    if "image" in b:
        return f'<a class="shot" {link_attrs(b["image"])}><img src="{esc(b["image"])}" alt="{esc(b["alt"])}"></a>'
    return diagram(b)


def label(item):
    return f'{item["id"]} {item["title"]}' if re.fullmatch(r"D\d+", item["id"]) else item["title"]


def render(item):
    global where
    where = item["id"]
    status, source = item.get("status"), item.get("source")
    if status not in STATUS:
        fail(f"status는 {', '.join(STATUS)} 중 하나여야 함: {status}")
        return ""
    if status == "구현됨" and not source:
        fail("구현됨 항목에 source(근거 파일)가 없음")
    out = f'<h2>{esc(label(item))} {tag(status)}</h2>' + (f'<p class="source">근거 {inline(source)}</p>' if source else "")
    if re.fullmatch(r"D\d+", item["id"]):
        if not (item.get("choice") and item.get("reason")):
            fail("결정 항목에 choice(추천 또는 결정)와 reason(이유)이 없음")
            return ""
        out += table(("추천" if status == "확인 필요" else "결정", "이유"), (item["choice"], item["reason"]))
    return out + "".join(block(b) for b in item.get("body", []))


def page(title, main, current=None):
    nav = f'<a href="index.html"{"" if current else " aria-current=page"}>개요</a>'
    for c in CHAPTERS:
        nav += f'<a href="{c["id"]}.html"{" aria-current=page" if c is current else ""}>{esc(c["title"])}</a>'
        if c is current:
            nav += "<div>" + "".join(f'<a href="#{i["id"]}">{esc(label(i))}</a>' for i in c["items"]) + "</div>"
    return f"""<!doctype html>{MARK}
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {esc(SITE["name"])}</title><link rel="stylesheet" href="hub.css"></head><body>
<header><b>{esc(SITE["name"])}</b><span>분석 · 설계 허브 · {esc(SITE["updated"])}</span></header>
<nav aria-label="장">{nav}</nav>
<main><h1>{esc(title)}</h1>{main}</main><div id="panels"></div>
<svg class="defs" aria-hidden="true"><marker id="arrow" viewBox="0 0 8 8" refX="8" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L8 4L0 8z"/></marker></svg>
<script src="data.js"></script><script src="hub.js"></script></body></html>
"""


if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
    sys.exit("사용: python3 build.py <폴더>/content.py")
OUT = Path(sys.argv[1]).resolve().parent
content = runpy.run_path(sys.argv[1])
SITE, CHAPTERS = content["SITE"], content["CHAPTERS"]
items = [(c, i) for c in CHAPTERS for i in c["items"]]
old_pages = {f.name for f in OUT.glob("*.html") if MARK in f.read_text("utf-8")}
pages = dict.fromkeys(["index.html"] + [c["id"] + ".html" for c in CHAPTERS])
for c, i in items:
    where = c["id"]
    if i["id"] in page_of:
        fail(f"id가 겹침: {i['id']}")
    page_of[i["id"]] = c["id"] + ".html"

rendered = {i["id"]: render(i) for _, i in items}
pages.update({c["id"] + ".html": page(c["title"], "".join(f'<section id="{i["id"]}">{rendered[i["id"]]}</section>' for i in c["items"]), c) for c in CHAPTERS})
where = "index"
undecided = [i for _, i in items if re.fullmatch(r"D\d+", i["id"]) and i.get("status") == "확인 필요"]
count = lambda c, s: str(sum(i.get("status") == s for i in c["items"]) or "-")
overview = f'<p>{inline(SITE["intro"])}</p>'
if undecided:
    overview += "<section><h2>결정이 필요한 것</h2>" + table(("번호", "내용", "추천"), *[(i["id"], f'[{i["title"]}](#{i["id"]})', i.get("choice", "")) for i in undecided]) + "</section>"
overview += "<section><h2>장별 항목 수</h2>" + table(("장", *STATUS), *[(f'[{c["title"]}]({c["id"]}.html)', *[count(c, s) for s in STATUS]) for c in CHAPTERS]) + "</section>"
pages["index.html"] = page("개요", overview)

if errors:
    sys.exit("빌드 실패. 파일을 쓰지 않았습니다.\n" + "\n".join("  " + e for e in errors))
for name in old_pages - set(pages):   # 지운 장의 페이지가 남지 않게 한다
    (OUT / name).unlink()
for name, text in pages.items():
    (OUT / name).write_text(text, "utf-8")
(OUT / "data.js").write_text("const ITEMS = " + json.dumps({k: [page_of[k], v] for k, v in rendered.items()}, ensure_ascii=False, indent=0) + ";\n", "utf-8")
for name in ("hub.css", "hub.js"):
    (OUT / name).write_bytes((Path(__file__).parent / name).read_bytes())
print(f"페이지 {len(pages)}개, 항목 {len(items)}개 → {OUT}")
for i in undecided:
    print(f"결정 필요 {i['id']} {i['title']} / 추천: {i['choice']}")
