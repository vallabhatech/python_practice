"use strict";
const list = document.querySelector("#files");
const search = document.querySelector("#search");
const code = document.querySelector("#code");
const status = document.querySelector("#status");
const copy = document.querySelector("#copy");
let files = [];
let selected = "";

function selectFile(path) {
  const file = files.find(item => item.path === path);
  if (!file) return;
  selected = path;
  document.querySelector("#filename").textContent = path;
  code.textContent = file.content;
  copy.disabled = false;
  status.textContent = "";
  history.replaceState(null, "", "#" + encodeURIComponent(path));
  renderList();
}

function renderList() {
  const query = search.value.trim().toLowerCase();
  const matches = files.filter(file =>
    file.path.toLowerCase().includes(query) || file.content.toLowerCase().includes(query));
  list.replaceChildren();
  for (const file of matches) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = file.path;
    button.setAttribute("aria-current", String(file.path === selected));
    button.addEventListener("click", () => selectFile(file.path));
    list.append(button);
  }
  document.querySelector("#count").textContent = matches.length + " files";
}

search.addEventListener("input", renderList);
copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(code.textContent);
    status.textContent = "Copied to clipboard.";
  } catch {
    status.textContent = "Clipboard unavailable. Select the code to copy it.";
  }
});

fetch("files.json").then(response => {
  if (!response.ok) throw new Error("Unable to load files");
  return response.json();
}).then(data => {
  files = data;
  const project = files.some(file => file.path.endsWith(".java")) ? "Java" :
    files.some(file => file.path.endsWith(".sql")) ? "SQL" : "Python";
  document.title = project + " Practice Lab";
  document.querySelector("#title").textContent = project + " Practice Lab";
  let requested = "";
  try { requested = decodeURIComponent(location.hash.slice(1)); } catch { requested = ""; }
  const initial = files.find(file => file.path === requested) ||
    files.find(file => /^usage\.md$/i.test(file.path)) ||
    files.find(file => /^readme\.md$/i.test(file.path)) || files[0];
  selectFile(initial.path);
}).catch(error => {
  document.querySelector("#filename").textContent = "Source browser unavailable";
  status.textContent = error.message;
});
