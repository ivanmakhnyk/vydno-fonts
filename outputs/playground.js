"use strict";

const byId = id => document.getElementById(id);
const sample = byId("sample");
const board = byId("board");
const presets = {
  Digits: "0123456789",
  "Look-alikes": "0Oo 1Ilі 8B",
  Timer: "01:18 / 23:59",
  HUD: "HP 87/100  +250",
  Cyrillic: "Видно  Час  Рахунок",
  Mixed: "Vydno  Видно  2026"
};
const rows = [];
const compact = matchMedia("(max-width: 760px)");
byId("choices").parentElement.open = !compact.matches;

function element(tag, parent, className = "", text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  parent.append(node);
  return node;
}

function updateStatus(row) {
  const missing = [...new Set([...sample.value].filter(ch => {
    const code = ch.codePointAt(0);
    return !row.font.coverage.some(([lo, hi]) => code >= lo && code <= hi);
  }))];
  row.badge.classList.toggle("warn", row.failed || missing.length > 0);
  row.badge.textContent = row.failed ? "Font unavailable" :
    missing.length ? "Fallback for " + missing.join(" ") :
    row.loaded ? (row.font.vydno ? "Vydno" : "Reference") : "Loading…";
}

function syncScroll(source) {
  const width = source.scrollWidth - source.clientWidth;
  if (width <= 0) return;
  const fraction = source.scrollLeft / width;
  for (const {scroll} of rows) {
    if (scroll === source) continue;
    const target = fraction * (scroll.scrollWidth - scroll.clientWidth);
    if (Math.abs(scroll.scrollLeft - target) > 1) scroll.scrollLeft = target;
  }
}

function addFont(font, index) {
  const label = element("label", byId("choices"));
  const toggle = element("input", label);
  toggle.type = "checkbox";
  toggle.checked = true;
  label.append(font.name);
  const article = element("article", byId("rows"));
  const head = element("div", article, "rowHead");
  element("span", head, "number", String(index + 1).padStart(2,"0"));
  element("span", head, "", font.name);
  const badge = element("span", head, "badge");
  const scroll = element("div", article, "scroll");
  const preview = element("div", scroll, "preview");
  const row = {font, toggle, article, badge, scroll, preview};
  rows.push(row);
  scroll.onscroll = () => syncScroll(scroll);
  toggle.onchange = updateVisibility;
  const face = new FontFace("Sample" + index, 'url("' + font.file + '")');
  face.load().then(loaded => {
    document.fonts.add(loaded);
    preview.style.fontFamily = loaded.family + ", sans-serif";
    row.loaded = true;
    updateStatus(row);
  }).catch(() => {
    row.failed = true;
    preview.hidden = true;
    updateStatus(row);
  });
}

function updateVisibility() {
  const visible = rows.filter(row => row.toggle.checked);
  for (const row of rows) {
    row.toggle.disabled = visible.length === 1 && row.toggle.checked;
    row.article.hidden = !row.toggle.checked;
    row.scroll.scrollLeft = 0;
  }
}

function updateText() {
  for (const row of rows) {
    row.preview.textContent = sample.value;
    row.scroll.scrollLeft = 0;
    updateStatus(row);
  }
  for (const button of byId("presets").children) {
    button.setAttribute("aria-pressed", String(presets[button.textContent] === sample.value));
  }
}

function updateStyle() {
  const px = byId("size").value;
  const em = (byId("tracking").value / 100).toFixed(2);
  byId("px").value = px + " px";
  byId("em").value = em + " em";
  board.style.setProperty("--size", px + "px");
  board.style.setProperty("--spacing", em + "em");
  board.classList.toggle("guides", byId("guides").checked);
}

function setTheme(tone) {
  board.dataset.tone = tone;
  for (const button of byId("themes").children) {
    button.setAttribute("aria-pressed", String(button.dataset.tone === tone));
  }
}

function reset() {
  sample.value = presets.Digits;
  byId("size").value = Math.min(96, Math.floor((byId("rows").clientWidth - 54) / 6.5));
  byId("tracking").value = 0;
  byId("guides").checked = false;
  rows.forEach(row => row.toggle.checked = true);
  setTheme("white");
  updateStyle();
  updateText();
  updateVisibility();
}

catalog.forEach(addFont);
for (const [label, value] of Object.entries(presets)) {
  element("button", byId("presets"), "", label).onclick = () => {
    sample.value = value;
    updateText();
  };
}
for (const button of byId("themes").children) {
  button.onclick = () => setTheme(button.dataset.tone);
}
sample.oninput = updateText;
for (const id of ["size", "tracking", "guides"]) byId(id).oninput = updateStyle;
byId("reset").onclick = reset;
reset();
