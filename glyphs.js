"use strict";

const $ = id => document.getElementById(id);
const code = ch => "U+" + ch.codePointAt(0).toString(16).toUpperCase().padStart(4, "0");
const space = ch => /^\s$/u.test(ch);
const groups = Object.entries(inventory.groups);
const chars = new Map(inventory.characters.map(([ch, name, width]) => [ch, {
  ch, name, width, supported: width !== null,
  groups: groups.filter(([,letters]) => letters.includes(ch)).map(([key]) => key)
}]));
const total = [...chars.values()].filter(item => item.supported).length;
$("subtitle").textContent = "Vydno Pilot " + inventory.version + " · " + total + " supported code points";
for (const [label, letters] of groups) {
  $("group").add(new Option(label + " (" + [...letters].length + ")", label));
}

let selected = "Ї";
let shown = [];
const tiles = new Map();
const display = item => item.supported ? (space(item.ch) ? "Space" : item.ch === "\u00ad" ? "-" : item.ch) : "—";

function inspect(ch) {
  const item = chars.get(ch);
  tiles.get(selected)?.setAttribute("aria-pressed", "false");
  selected = ch;
  tiles.get(ch)?.setAttribute("aria-pressed", "true");
  $("code").textContent = code(ch);
  $("large").textContent = display(item);
  $("large").classList.toggle("space", space(ch));
  $("name").textContent = item.name;
  $("state").textContent = item.supported ? "✓ Supported" : "× Missing";
  $("members").textContent = item.groups.join(" · ");
  $("width").textContent = item.supported ? "Advance " + item.width + " / 1000 em" : "";
  $("try").href = "./index.html?text=" + encodeURIComponent(ch);
  $("feedback").textContent = "";
}

function filter() {
  const group = $("group").value;
  const query = $("search").value;
  const term = query.trim().toUpperCase();
  const status = $("status").value;
  const pool = group ? [...inventory.groups[group]] : [...chars.keys()];
  shown = pool.filter(ch => {
    const item = chars.get(ch);
    if (status && item.supported !== (status === "Supported")) return false;
    if ([...query].length === 1) return query === ch;
    return item.name.includes(term) || code(ch).includes(term);
  });
  $("count").textContent = shown.length + " of " + pool.length + " characters";
  $("empty").hidden = shown.length !== 0;
  $("empty").textContent = status === "Missing" && !query
    ? "Every character in this set is supported." : "No characters match these filters.";
  $("grid").replaceChildren();
  tiles.clear();
  for (const ch of shown) {
    const item = chars.get(ch);
    const button = document.createElement("button");
    button.className = item.supported ? "tile" : "tile missing";
    button.title = [item.name, code(ch), item.supported ? "Supported" : "Missing"].join(" · ");
    button.setAttribute("aria-label", button.title);
    button.setAttribute("aria-pressed", "false");
    const letter = document.createElement("span");
    letter.textContent = display(item);
    if (space(ch)) letter.className = "space";
    const caption = document.createElement("small");
    caption.textContent = code(ch);
    const state = document.createElement("b");
    state.textContent = item.supported ? "✓" : "×";
    button.append(letter, caption, state);
    button.onclick = () => inspect(ch);
    tiles.set(ch, button);
    $("grid").append(button);
  }
  document.querySelector(".inspector").hidden = !shown.length;
  if (shown.length) inspect(tiles.has(selected) ? selected : shown[0]);
}

function step(delta) {
  const i = shown.indexOf(selected);
  inspect(shown[(i + delta + shown.length) % shown.length]);
  tiles.get(selected).scrollIntoView({block:"nearest"});
}
$("next").onclick = () => step(1);
$("prev").onclick = () => step(-1);
$("copy").onclick = async () => {
  const value = selected;
  try {
    await navigator.clipboard.writeText(value);
    $("feedback").textContent = "Copied " + code(value);
  } catch {
    $("feedback").textContent = "Select the character in the blue panel to copy it manually.";
  }
};
$("check").oninput = () => {
  const text = [...new Set($("check").value)];
  const missing = text.filter(ch => !chars.get(ch)?.supported);
  $("result").classList.toggle("error", !!missing.length);
  $("result").textContent = !text.length ? "Checks each character, including punctuation and spaces."
    : missing.length ? "Missing " + missing.map(ch => ch + " (" + code(ch) + ")").join(", ")
    : "✓ All " + text.length + " distinct characters are supported.";
};
$("clear").onclick = () => {
  for (const id of ["group","search","status","check"]) $(id).value = "";
  $("check").oninput();
  selected = "Ї";
  filter();
};
for (const id of ["group","search","status"]) $(id).oninput = filter;
filter();
