// 항목 링크를 누르면 오른쪽에 패널을 연다. 패널 안의 링크는 그 옆에 새 패널을 연다.
const strip = document.getElementById("panels");

function closeFrom(index) {
  const opener = strip.children[index]?.opener;
  while (strip.children.length > index) strip.lastElementChild.remove();
  opener?.focus();
}

function openPanel(id, opener) {
  const [page, html] = ITEMS[id];
  const panel = document.createElement("aside");
  panel.className = "panel";
  panel.tabIndex = -1;
  panel.opener = opener;
  panel.innerHTML = `<div class="bar"><a href="${page}#${id}">페이지에서 보기</a><button type="button">닫기</button></div>${html}`;
  panel.setAttribute("aria-label", panel.querySelector("h2").textContent);
  strip.append(panel);
  panel.focus({ preventScroll: true });
  strip.scrollLeft = strip.scrollWidth;
}

document.addEventListener("click", (event) => {
  const depth = [...strip.children].indexOf(event.target.closest(".panel"));
  if (event.target.closest(".bar button")) return closeFrom(depth);
  if (event.target.closest(".bar a")) return closeFrom(0);
  const link = event.target.closest("a[data-item]");
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey) return;
  event.preventDefault();
  closeFrom(depth + 1);
  openPanel(link.dataset.item, link);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && strip.children.length) closeFrom(strip.children.length - 1);
});

// 좁은 화면에서는 장 목록이 가로로 넘치므로 현재 장을 보이게 한다
const nav = document.querySelector("nav");
const current = nav.querySelector("[aria-current]");
nav.scrollLeft = current.offsetLeft - 16;
