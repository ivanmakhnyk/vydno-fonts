"use strict";

const byId = id => document.getElementById(id);
const sample = byId("sample");
const board = byId("board");
const presets = {
  Digits: "0123456789",
  "Look-alikes": "0Oo 1Ilі 8B 5S",
  "Ukrainian dots": "ІЇ ії Їжак Київ Україна",
  Timer: "01:18 / 23:59",
  HUD: "HP 87/100  +250",
  Cyrillic: "Видно  Час  Рахунок",
  Ukrainian: "Їжак і ґедзь. Єдність, щастя й любов.",
  Polish: "Zażółć gęślą jaźń. Źródło światła.",
  English: "Sphinx of black quartz, judge my vow.",
  Symbols: "₴ € $ £ № × ÷ ± ≠ ≤ ≥ ↔ →",
  "Letter pairs": "АаБбВвГгДдЖжЗзІі",
  Western: "Æsir, Straße, cœur, smørrebrød, Þingvellir, ação",
  Math: "∀x ∈ A  ∑ ∏ ∫ ∮ √ ∛ ∜ ∞ α β π σ x² + y₂",
  Keyboard: "⌘ ⌥ ⇧ ⌫ ⏎ ⎋ ⇥ ⇤ ⇪ ␣",
  Interface: "▲ ▼ ◀ ▶ ● ◉ ◎ ◆ ★ ✓ ✕ ⚙ ⚡ ⏻ ⌂",
  Games: "♔♕♖♗♘♙ ♚♛♜♝♞♟ ♥♦♣♠",
  Boxes: "┌─┬─┐ ╔═╦═╗ ░▒▓█ ▏▎▍▌▋▊▉",
  Operators: "!= == === !== <= >= => -> <- <-> :: ++ -- && || ?? ?. ** // /* */",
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
    return !row.coverage.some(([lo, hi]) => code >= lo && code <= hi);
  }))];
  row.badge.classList.toggle("warn", row.failed || missing.length > 0);
  row.badge.textContent = row.failed ? "Font unavailable" :
    missing.length ? "Fallback for " + missing.join(" ") :
    row.loaded ? (row.font.vydno ? "Vydno" : "Reference") : "Loading…";
  if (row.synthetic && !row.failed) {
    row.badge.textContent = "Simulated style · " + row.badge.textContent;
  }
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
  const choice = element("div", byId("choices"), "choice");
  const label = element("label", choice);
  const toggle = element("input", label);
  toggle.type = "checkbox";
  toggle.checked = true;
  label.append(font.name);
  const article = element("article", byId("rows"));
  const head = element("div", article, "rowHead");
  const number = element("span", head, "number", String(index + 1).padStart(2,"0"));
  const name = element("span", head, "", font.name);
  if (font.vydno) {
    const kind = font.name.split(" ")[1];
    const get = element("button", head, "rowDownload", "↓ Download");
    get.setAttribute("aria-label", "Download Vydno " + kind);
    get.onclick = () => openDownloads(kind);
  }
  const badge = element("span", head, "badge");
  const scroll = element("div", article, "scroll");
  const preview = element("div", scroll, "preview");
  if (font.vydno) preview.classList.add("vydno");
  const row = {font, toggle, article, badge, scroll, preview, name, number, choice,
               index, coverage:font.coverage, faces:new Map()};
  addGrip(row, head, "article");
  addGrip(row, choice, "choice");
  rows.push(row);
  scroll.onscroll = () => syncScroll(scroll);
  toggle.onchange = updateVisibility;
}

function applyFace(row) {
  const {font, preview} = row;
  const bold = pressed("bold"), italic = pressed("italic");
  const style = (bold ? "bold" : "") + (italic ? "italic" : "");
  const face = font.styles[style] || (italic && font.styles.italic) || font;
  const key = face.file;
  row.synthetic = (italic && face === font) || (bold && !face.variable && face !== font.styles[style]);
  row.name.textContent = row.synthetic ? font.name :
    font.name.replace(/ Regular$/, "") + (style ? (bold ? " Bold" : "") + (italic ? " Italic" : "") : "");
  row.coverage = face.coverage || font.coverage;
  const weight = face.variable ? Number(byId("weight").value) : (bold ? 700 : 400);
  if (weight > 400 && weight < 700) row.name.textContent += " · " + weight;
  preview.style.fontWeight = weight;
  preview.style.fontStyle = italic ? "italic" : "normal";
  preview.style.fontSynthesis = row.synthetic ? "weight style" : "none";
  if (row.key === key) return updateStatus(row);
  row.key = key;
  row.loaded = row.failed = false;
  preview.hidden = true;
  updateStatus(row);
  if (!row.faces.has(key)) {
    const family = "Sample" + row.index + "_" + row.faces.size;
    const resource = new FontFace(family, 'url("' + key + (font.vydno ? "?v=50" : "") + '")', {
      weight: face.variable ? "400 700" : (bold && !row.synthetic ? "700" : "400"),
      style: italic && !row.synthetic ? "italic" : "normal"
    });
    row.faces.set(key, resource.load().then(loaded => {
      document.fonts.add(loaded);
      return loaded.family;
    }));
  }
  row.faces.get(key).then(family => {
    if (row.key !== key) return;
    preview.style.fontFamily = family + ", sans-serif";
    preview.hidden = false;
    row.loaded = true;
    updateStatus(row);
  }).catch(() => {
    row.faces.delete(key);
    if (row.key !== key) return;
    row.failed = true;
    updateStatus(row);
  });
}

function renderOrder() {
  for (const row of rows) {
    byId("rows").append(row.article);
    byId("choices").append(row.choice);
  }
  updateVisibility();
}

function addGrip(row, parent, field) {
  const handle = element("button", parent, "grip", "⠿");
  parent.prepend(handle);
  handle.setAttribute("aria-label", "Reorder " + row.font.name);
  handle.setAttribute("aria-describedby", "hint");
  handle.title = "Drag or use ↑ and ↓ to move";
  const candidates = () => rows.filter(r => field === "choice" || r.toggle.checked);
  function move(target) {
    if (!target || target === row) return;
    const destination = rows.indexOf(target);
    rows.splice(rows.indexOf(row), 1);
    rows.splice(destination, 0, row);
    renderOrder();
    byId("announcement").textContent = row.font.name + " moved to position " + (candidates().indexOf(row)+1);
  }
  handle.onkeydown = event => {
    if (!["ArrowUp","ArrowDown"].includes(event.key)) return;
    event.preventDefault();
    const list = candidates();
    move(list[list.indexOf(row) + (event.key === "ArrowUp" ? -1 : 1)]);
    handle.focus();
  };
  handle.onpointerdown = event => {
    if (!event.isPrimary || event.button !== 0) return;
    const id = event.pointerId;
    handle.setPointerCapture(id);
    const list = candidates();
    const start = list.indexOf(row);
    let y = event.clientY, frame, target = row;
    row[field].classList.add("dragging");
    function locate() {
      target[field].classList.remove("before","after");
      target = row;
      list.forEach((item, i) => {
        const rect = item[field].getBoundingClientRect();
        const margin = Math.min(12, rect.height / 3);
        if ((i < start && y <= rect.bottom - margin && target === row) ||
            (i > start && y >= rect.top + margin)) target = item;
      });
      if (target !== row) target[field].classList.add(list.indexOf(target) < start ? "before" : "after");
    }
    function tick() {
      if (y < 45 || y > innerHeight - 45) window.scrollBy(0, y < 45 ? -12 : 12);
      locate();
      frame = requestAnimationFrame(tick);
    }
    handle.onpointermove = e => { if (e.pointerId === id) y = e.clientY };
    handle.onpointerup = handle.onlostpointercapture = e => {
      if (e.pointerId !== id) return;
      cancelAnimationFrame(frame);
      handle.onpointermove = handle.onpointerup = handle.onlostpointercapture = null;
      const drop = e.type === "pointerup";
      if (drop) { y = e.clientY; locate() }
      target[field].classList.remove("before","after");
      row[field].classList.remove("dragging");
      if (drop) move(target);
    };
    frame = requestAnimationFrame(tick);
  };
}

function updateVisibility() {
  const visible = rows.filter(row => row.toggle.checked);
  visible.forEach((r,i) => r.number.textContent = String(i+1).padStart(2,"0"));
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
  board.dataset.profile = byId("profile").value;
  board.classList.toggle("ligatures", byId("ligatures").checked);
  board.classList.toggle("timer-spacing", byId("timerSpacing").checked);
  board.classList.toggle("guides", byId("guides").checked);
}

function setTheme(tone) {
  board.dataset.tone = tone;
  for (const button of byId("themes").children) {
    button.setAttribute("aria-pressed", String(button.dataset.tone === tone));
  }
}

const pressed = id => byId(id).getAttribute("aria-pressed") === "true";
byId("weight").oninput = () => {
  byId("bold").setAttribute("aria-pressed", String(byId("weight").value === "700"));
  setStyles();
};
function setStyles() {
  byId("weightValue").value = byId("weight").value;
  board.classList.toggle("underline", pressed("underline"));
  rows.forEach(applyFace);
}
for (const button of byId("styles").children) {
  button.onclick = () => {
    button.setAttribute("aria-pressed", String(!pressed(button.id)));
    if (button.id === "bold") byId("weight").value = pressed("bold") ? 700 : 400;
    setStyles();
  };
}

function reset() {
  byId("weight").value = 400;
  sample.value = presets.Digits;
  byId("size").value = Math.min(96, Math.floor((byId("rows").clientWidth - 54) / 6.5));
  byId("tracking").value = 0;
  byId("ligatures").checked = false;
  byId("timerSpacing").checked = false;
  byId("profile").value = "";
  byId("guides").checked = false;
  rows.forEach(row => row.toggle.checked = true);
  setTheme("white");
  updateStyle();
  rows.sort((a,b) => a.index - b.index);
  for (const button of byId("styles").children) button.setAttribute("aria-pressed","false");
  renderOrder();
  setStyles();
  updateText();
}

const familyChoice = byId("familyChoice");
const fontType = byId("fontType");
const fontStyle = byId("fontStyle");
const fontFormat = byId("fontFormat");
byId("allZip").href = "downloads/" + downloads.all;
for (const kind of Object.keys(downloads.families)) {
  familyChoice.add(new Option("Vydno " + kind, kind));
}

function showFile() {
  const kind = familyChoice.value;
  const format = fontFormat.value;
  const prefix = kind === "Pilot" ? "" : "family/" + kind + "/";
  const file = "Vydno" + kind + "-" + fontStyle.value + "." + format.toLowerCase();
  byId("singleFile").href = prefix + file;
  byId("singleFile").textContent = "↓ " + file;
  byId("fileHint").textContent = (format === "TTF" ? "Install on your device." : "Use on your website.") +
    (fontType.value === "Variable" ? " Adjustable weight from 400 to 700." : " One fixed weight.");
}

function showStyles() {
  const kind = familyChoice.value;
  const data = downloads.families[kind];
  fontType.disabled = kind === "Pilot";
  if (fontType.disabled) fontType.value = "Static";
  fontStyle.replaceChildren();
  for (const style of data.styles) {
    if (style.endsWith("Variable") !== (fontType.value === "Variable")) continue;
    const label = style === "Variable" ? "Upright" : style.replace("Variable", "").replace(/(.)Italic$/, "$1 Italic");
    fontStyle.add(new Option(label, style));
  }
  byId("familyZip").href = "downloads/" + data.zip;
  byId("familyZip").textContent = "↓ Vydno " + kind + " " + data.version + " · all files (.zip)";
  showFile();
}

function openDownloads(kind) {
  familyChoice.value = kind;
  fontType.value = "Variable";
  showStyles();
  byId("downloads").showModal();
}

familyChoice.onchange = fontType.onchange = showStyles;
fontStyle.onchange = fontFormat.onchange = showFile;
byId("getFonts").onclick = () => openDownloads("Sans");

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
for (const id of ["size", "tracking", "guides", "ligatures"]) byId(id).oninput = updateStyle;
byId("timerSpacing").oninput = () => {
  byId("profile").value = "";
  updateStyle();
};
byId("profile").oninput = () => {
  byId("timerSpacing").checked = false;
  updateStyle();
};
byId("reset").onclick = reset;
reset();
const initial = new URLSearchParams(location.search).get("text");
if (initial) {
  sample.value = initial.slice(0, sample.maxLength);
  updateText();
}
