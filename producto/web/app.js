const api = "/api";
let currentId = null;
let currentFilter = "todas";
let lastEvaluation = null;
let selectedKey = null;
const decisions = {};

const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const filesEl = document.getElementById("files");
const pastedEl = document.getElementById("pasted");
const fileListEl = document.getElementById("file-list");
const workerPill = document.getElementById("worker-pill");
const modelPill = document.getElementById("model-pill");
const filtersEl = document.getElementById("filters");
const navEl = document.getElementById("op-nav");
const diagnosticsEl = document.getElementById("diagnostics");
const cursorEl = document.getElementById("cursor-status");
const workspaceEl = document.getElementById("workspace");
const splitterEl = document.getElementById("splitter");
const contractSummaryEl = document.getElementById("contract-summary");

const editor = CodeMirror.fromTextArea(pastedEl, {
  mode: "yaml",
  theme: "material-darker",
  lineNumbers: true,
  lineWrapping: true,
  foldGutter: true,
  gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter"],
  matchBrackets: true,
  autoCloseBrackets: true,
  styleActiveLine: true,
  indentUnit: 2,
  tabSize: 2,
  indentWithTabs: false,
  extraKeys: {
    Tab: (cm) => cm.execCommand("indentMore"),
    "Shift-Tab": (cm) => cm.execCommand("indentLess"),
    "Cmd-F": "find",
    "Ctrl-F": "find",
    "Cmd-Alt-F": "replace",
    "Ctrl-H": "replace",
    "Cmd-/": "toggleComment",
    "Ctrl-/": "toggleComment",
  },
});

function editorValue() {
  return editor.getValue();
}

function setEditorValue(text) {
  editor.setValue(text);
  detectMode(text);
  validateEditor();
  updateCursor();
}

function detectMode(text) {
  const trimmed = text.trim();
  const json = trimmed.startsWith("{") || trimmed.startsWith("[");
  editor.setOption("mode", json ? { name: "javascript", json: true } : "yaml");
  return json ? "JSON" : "YAML";
}

function parseDocument(text) {
  const trimmed = text.trim();
  if (!trimmed) throw new Error("The editor is empty.");
  if (trimmed.startsWith("{") || trimmed.startsWith("[")) return JSON.parse(trimmed);
  return jsyaml.load(trimmed);
}

function validateEditor() {
  const text = editorValue();
  const language = detectMode(text);
  if (!text.trim()) {
    diagnosticsEl.hidden = true;
    diagnosticsEl.textContent = "";
    return true;
  }
  try {
    const doc = parseDocument(text);
    if (!doc || typeof doc !== "object" || Array.isArray(doc)) {
      throw new Error("The document must be an object.");
    }
    if (!doc.openapi && !doc.swagger) {
      diagnosticsEl.hidden = false;
      diagnosticsEl.className = "diagnostics";
      diagnosticsEl.textContent = language + " parsed, but the document has no openapi or swagger field.";
      return false;
    }
    diagnosticsEl.hidden = false;
    diagnosticsEl.className = "diagnostics ok";
    diagnosticsEl.textContent = language + " is valid. OpenAPI " + (doc.openapi || doc.swagger) + ".";
    return true;
  } catch (error) {
    diagnosticsEl.hidden = false;
    diagnosticsEl.className = "diagnostics";
    diagnosticsEl.textContent = error.message || String(error);
    return false;
  }
}

function updateCursor() {
  const cursor = editor.getCursor();
  cursorEl.textContent = "Ln " + (cursor.line + 1) + ", Col " + (cursor.ch + 1) + " · " + detectMode(editorValue());
}

function download(filename, text, type) {
  const blob = new Blob([text], { type });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}

function closeMenus() {
  for (const button of document.querySelectorAll(".menu-btn")) button.setAttribute("aria-expanded", "false");
  for (const list of document.querySelectorAll(".menu-list")) list.hidden = true;
}

function convertTo(format) {
  try {
    const doc = parseDocument(editorValue());
    if (format === "json") setEditorValue(JSON.stringify(doc, null, 2) + "\n");
    else setEditorValue(jsyaml.dump(doc, { lineWidth: 100, noRefs: true }));
    statusEl.textContent = "Converted to " + format.toUpperCase() + ".";
  } catch (error) {
    statusEl.textContent = "Could not convert: " + (error.message || error);
  }
}

async function loadExample() {
  const response = await fetch("contrato-demo.yaml");
  setEditorValue(await response.text());
  statusEl.textContent = "Demo contract loaded in the editor.";
}

async function importUrl() {
  const url = window.prompt("OpenAPI URL");
  if (!url) return;
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error("HTTP " + response.status);
    setEditorValue(await response.text());
    statusEl.textContent = "Imported " + url;
  } catch (error) {
    statusEl.textContent = "Could not import that URL. " + (error.message || error);
  }
}

function showFiles() {
  const names = [...filesEl.files].map((file) => file.name);
  fileListEl.hidden = names.length === 0;
  fileListEl.innerHTML = names.map((name) => "<span>" + esc(name) + "</span>").join("");
}

async function importFiles(fileList) {
  const files = [...fileList];
  if (!files.length) return;
  const first = await files[0].text();
  setEditorValue(first);
  showFiles();
  statusEl.textContent = files.length === 1
    ? "Loaded " + files[0].name + " into the editor."
    : "Loaded " + files[0].name + " into the editor. " + (files.length - 1) + " more file(s) will be evaluated with it.";
}

function foldAll(open) {
  editor.operation(() => {
    for (let line = 0; line < editor.lineCount(); line += 1) {
      if (open) editor.foldCode({ line, ch: 0 }, null, "unfold");
      else editor.foldCode({ line, ch: 0 }, null, "fold");
    }
  });
}

const actions = {
  "import-url": importUrl,
  "import-file": () => filesEl.click(),
  "load-example": loadExample,
  "save-yaml": () => {
    try {
      const doc = parseDocument(editorValue());
      download("openapi.yaml", jsyaml.dump(doc, { lineWidth: 100, noRefs: true }), "text/yaml");
    } catch (_error) {
      download("openapi.yaml", editorValue(), "text/yaml");
    }
  },
  "save-json": () => {
    try {
      download("openapi.json", JSON.stringify(parseDocument(editorValue()), null, 2) + "\n", "application/json");
    } catch (error) {
      statusEl.textContent = "Could not save JSON: " + (error.message || error);
    }
  },
  undo: () => editor.undo(),
  redo: () => editor.redo(),
  find: () => editor.execCommand("find"),
  replace: () => editor.execCommand("replace"),
  jump: () => editor.execCommand("jumpToLine"),
  comment: () => editor.execCommand("toggleComment"),
  fold: () => foldAll(false),
  unfold: () => foldAll(true),
  "convert-json": () => convertTo("json"),
  "convert-yaml": () => convertTo("yaml"),
  clear: () => {
    setEditorValue("");
    statusEl.textContent = "Editor cleared.";
  },
};

document.querySelector(".menubar").onclick = (event) => {
  const menuButton = event.target.closest(".menu-btn");
  if (menuButton) {
    const open = menuButton.getAttribute("aria-expanded") === "true";
    closeMenus();
    if (!open) {
      menuButton.setAttribute("aria-expanded", "true");
      document.querySelector('[data-menu-list="' + menuButton.dataset.menu + '"]').hidden = false;
    }
    return;
  }
  const action = event.target.closest("[data-action]");
  if (!action) return;
  closeMenus();
  actions[action.dataset.action]();
};

document.addEventListener("click", (event) => {
  if (!event.target.closest(".menu")) closeMenus();
});

editor.on("change", () => {
  validateEditor();
  updateCursor();
});
editor.on("cursorActivity", updateCursor);

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));
}

filesEl.onchange = () => importFiles(filesEl.files);
document.getElementById("demo").onclick = loadExample;

function statusLabel(status, progress) {
  const labels = { pendiente: "queued", corriendo: "running", lista: "ready", error: "error" };
  return (labels[status] || status) + " · " + progress;
}

function levelLabel(level) {
  return { Alta: "High", Media: "Medium", Baja: "Low", Nula: "None" }[level] || level;
}

function rankerLabel(version) {
  if (!version || version === "protocol-2" || version === "protocolo-2") return "Reviewer ranker: not trained";
  return "Reviewer ranker: " + version;
}

function fixed(value) {
  return Number(value).toFixed(4);
}

function eFormula(file) {
  const ops = file.operations || [];
  if (!ops.length) return "";
  const parts = ops.map((op) => op.sugerencia ? fixed(op.sugerencia.e_pair) : "0");
  return "E = (" + parts.join(" + ") + ") / " + ops.length + ". ";
}

function openedLabel(name) {
  return {
    resource: "resource Jaccard",
    head: "domain head",
    same_verb: "same-verb rule, which also requires the domain head",
  }[name] || name;
}

async function watchReady() {
  try {
    const response = await fetch(api + "/health");
    const body = await response.json();
    if (!body.worker_listo) {
      workerPill.textContent = "Preparing BIAN and MiniLM";
      workerPill.className = "pill busy";
      if (!currentId) statusEl.textContent = "The worker is preparing the BIAN reference and MiniLM.";
      setTimeout(watchReady, 1500);
      return;
    }
    workerPill.textContent = "Worker ready";
    workerPill.className = "pill ready";
    if (!currentId && statusEl.textContent.startsWith("The worker")) {
      statusEl.textContent = "Ready to evaluate.";
    }
  } catch (_error) {
    workerPill.textContent = "API not responding";
    workerPill.className = "pill busy";
    if (!currentId) statusEl.textContent = "The API is not responding yet.";
    setTimeout(watchReady, 1500);
  }
}

watchReady();
validateEditor();
updateCursor();
editor.refresh();
editor.focus();

document.getElementById("run").onclick = async () => {
  const data = new FormData();
  if (filesEl.files.length > 1) {
    for (let index = 1; index < filesEl.files.length; index += 1) {
      data.append("files", filesEl.files[index]);
    }
  }
  const pasted = editorValue();
  if (pasted.trim()) data.append("pasted", pasted);
  if (![...filesEl.files].length && !pasted.trim()) {
    statusEl.textContent = "Load a file or paste a contract.";
    return;
  }
  statusEl.textContent = "Sending…";
  const created = await fetch(api + "/evaluations", { method: "POST", body: data });
  const body = await created.json();
  if (!created.ok) {
    statusEl.textContent = body.detail || "Could not create the evaluation.";
    return;
  }
  currentId = body.id;
  selectedKey = null;
  modelPill.textContent = rankerLabel(body.model_version);
  await poll();
};

document.getElementById("train").onclick = async () => {
  const response = await fetch(api + "/training", { method: "POST" });
  const body = await response.json();
  document.getElementById("train-status").textContent = response.ok
    ? "New version: " + body.model_version + ". Earlier evaluations were not recomputed."
    : body.detail;
  if (response.ok) modelPill.textContent = rankerLabel(body.model_version);
};

filtersEl.onclick = (event) => {
  const button = event.target.closest("[data-filter]");
  if (!button || !lastEvaluation) return;
  currentFilter = button.dataset.filter;
  for (const chip of filtersEl.querySelectorAll(".chip")) {
    chip.classList.toggle("active", chip === button);
  }
  render(lastEvaluation);
};

navEl.onclick = (event) => {
  const button = event.target.closest("[data-key]");
  if (!button || !lastEvaluation) return;
  selectedKey = button.dataset.key;
  render(lastEvaluation);
};

async function poll() {
  const response = await fetch(api + "/evaluations/" + currentId);
  const body = await response.json();
  statusEl.textContent = statusLabel(body.status, body.progress);
  if (body.status === "lista") {
    lastEvaluation = body;
    render(body);
    return;
  }
  if (body.status === "error") {
    resultEl.innerHTML = "<div class='empty'><h2>The evaluation failed</h2><p>" + esc(body.error || "") + "</p></div>";
    return;
  }
  setTimeout(poll, 1500);
}

function correctionKey(filename, method, path) {
  return filename + "|" + method + "|" + path;
}

function rememberCorrections(evaluation) {
  for (const item of evaluation.corrections || []) {
    decisions[correctionKey(item.filename, item.method, item.path)] = item.decision;
  }
}

function visibleOps(file) {
  return (file.operations || []).filter((op) => {
    if (currentFilter === "todas") return true;
    if (currentFilter === "corregida") return Boolean(decisions[correctionKey(file.filename, op.method, op.path)]);
    return op.estado === currentFilter;
  });
}

function findSelected(evaluation) {
  for (const file of evaluation.result.files) {
    for (const op of file.operations || []) {
      const key = correctionKey(file.filename, op.method, op.path);
      if (key === selectedKey) return { file, op, key };
    }
  }
  return null;
}

function render(evaluation) {
  const result = evaluation.result;
  rememberCorrections(evaluation);
  modelPill.textContent = rankerLabel(evaluation.model_version);
  renderContractSummary(result);
  filtersEl.hidden = false;
  renderNav(result);
  const selected = findSelected(evaluation);
  if (!selected) {
    const first = firstVisible(result);
    if (first) {
      selectedKey = first.key;
      renderNav(result);
      renderDetail(result, first);
      return;
    }
    resultEl.innerHTML = "<p class='aviso'>" + esc(result.aviso) + "</p><div class='empty'><h2>No operations in this filter</h2></div>";
    return;
  }
  renderDetail(result, selected);
}

function firstVisible(result) {
  for (const file of result.files) {
    const ops = visibleOps(file);
    if (ops.length) {
      const op = ops[0];
      return { file, op, key: correctionKey(file.filename, op.method, op.path) };
    }
  }
  return null;
}

function renderNav(result) {
  const parts = [];
  for (const file of result.files) {
    parts.push("<p class='nav-file'>" + esc(file.filename) + "</p>");
    if (!file.signed) {
      parts.push("<p class='nav-empty'>Did not sign.</p>");
      continue;
    }
    const ops = visibleOps(file);
    if (!ops.length) {
      parts.push("<p class='nav-empty'>No operations in this filter.</p>");
      continue;
    }
    for (const op of ops) {
      const key = correctionKey(file.filename, op.method, op.path);
      const corrected = Boolean(decisions[key]);
      const pair = op.sugerencia;
      const outcome = op.estado === "alineada" ? "structural pair" : unpairedLabel(op);
      const scores = pair
        ? "E " + fixed(pair.e_pair) + " · MiniLM S " + (pair.s_minilm == null ? "n/a" : fixed(pair.s_minilm))
        : "S not computed";
      parts.push(
        "<button type='button' class='nav-item" + (key === selectedKey ? " active" : "") + "' data-key='" + esc(key) + "'>" +
        "<span><span class='nav-title'><i class='dot " + op.estado + (corrected ? " corrected" : "") + "'></i>" + esc(op.operation_id || op.summary || op.path) + "</span>" +
        "<span class='nav-path'>" + esc(op.path) + "</span>" +
        "<span class='nav-score'>" + esc((corrected ? "corrected · " : "") + outcome + " · " + scores) + "</span></span>" +
        "<span class='method " + esc(op.method) + "'>" + esc(op.method) + "</span></button>"
      );
    }
  }
  navEl.innerHTML = parts.join("") || "<p class='nav-empty'>No operations.</p>";
}

function fileSummary(file) {
  const reported = file.reported[0];
  if (!file.signed) {
    return "<p class='aviso'>Did not sign. " + esc(file.note || "") + "</p>";
  }
  if (!reported) {
    return "<div class='summary'>" +
      metric("File", file.filename, "No domain opened a pair") +
      metric("AlignmentScore", "0.00", "Level None") +
      metric("S", "—", "MiniLM") + metric("E", "—", "Structure") + metric("C", "—", "Catalog") +
      "</div>";
  }
  const paired = reported.n_pairs == null ? "—" : reported.n_pairs + " of " + (reported.contract_operations || file.operation_count || "—") + " operations paired";
  const catalog = reported.covered_tags == null || reported.tags_bian == null
    ? "Catalog coverage"
    : reported.covered_tags + " of " + reported.tags_bian + " BIAN CR/BQ tags covered by a pair";
  const next = (file.runners_up || [])[0];
  const tie = (file.reported || []).length > 1
    ? "<p class='score-note'>" + file.reported.length + " domains tied. Showing the first: " +
      esc(file.reported.map((item) => item.bian).join(", ")) + ".</p>"
    : "";
  const nextLine = next
    ? " Reported domain is the highest E among domains with a pair. Next: " + next.bian + " (E " + next.E + ")."
    : "";
  const sValue = reported.S_minilm == null ? reported.S_lexical : reported.S_minilm;
  const sNote = reported.S_minilm == null
    ? "MiniLM unavailable. Official S used lexical overlap"
    : "MiniLM, paired operations only";
  return "<div class='summary'>" +
    metric("Reported domain", reported.bian, file.filename + " · BIAN v14") +
    metric("AlignmentScore", fixed(reported.AlignmentScore), "Level " + levelLabel(reported.level), "level-" + reported.level) +
    metric("S", sValue, sNote) +
    metric("E", reported.E, "Structure, all operations") +
    metric("C", reported.C, catalog) +
    "</div>" +
    "<p class='score-note'>(S + E + C) / 3 = (" + fixed(sValue) + " + " + fixed(reported.E) + " + " + fixed(reported.C) + ") / 3. " +
    eFormula(file) +
    esc(paired) + ". S is averaged over paired operations only. E averages over every contract operation. C counts BIAN catalog tags covered by pairs. " +
    "The level applies to the contract score. An operation can be an aligned structural pair while the contract level is None. " +
    "Levels are design conventions, not calibrated cuts." + esc(nextLine) + "</p>" + tie;
}

function renderContractSummary(result) {
  const files = result.files || [];
  contractSummaryEl.hidden = files.length === 0;
  contractSummaryEl.innerHTML = files.map((file) => {
    const heading = files.length > 1 ? "<p class='contract-file-name'>" + esc(file.filename) + "</p>" : "";
    return "<div class='contract-file'>" + heading + fileSummary(file) + "</div>";
  }).join("");
}

function unpairedLabel(op) {
  const outcome = (op.explicacion || {}).outcome;
  if (outcome === "assignment_lost") return "lost assignment";
  if (outcome === "zero_e") return "gate opened, E was 0";
  if (outcome === "no_domain") return "no domain opened a pair";
  if (outcome === "unavailable" || !outcome) return "evidence unavailable";
  return "gate closed";
}

function bar(value, kind) {
  const width = Math.max(0, Math.min(100, Number(value || 0) * 100));
  return "<span class='bar " + kind + "'><i style='width:" + width + "%'></i></span>";
}

function yesNo(flag) {
  return flag ? "yes" : "no";
}

function gateRows(gate) {
  if (!gate) return "";
  const heads = (gate.head || []).join(", ") || "none";
  const last = gate.last_token || "none";
  const compared = gate.compared_with
    ? gate.compared_with.method + " " + gate.compared_with.path
    : "";
  const rows = [
    ["Resource Jaccard " + gate.resource_jaccard + " ≥ " + gate.resource_threshold, yesNo(gate.resource_pass), gate.resource_pass, false],
    ["Last path token \"" + last + "\" is the domain head (" + heads + ")", yesNo(gate.head_pass), gate.head_pass, false],
    ["Same HTTP verb" + (compared ? " as " + compared : ""), yesNo(gate.same_verb), gate.same_verb, true],
    ["Resource Jaccard " + gate.resource_jaccard + " ≥ " + gate.verb_jaccard_threshold, yesNo(gate.verb_jaccard_pass), gate.verb_jaccard_pass, true],
  ];
  if (gate.same_verb_requires_head) {
    rows.push(["Same-verb rule also needs the domain head", yesNo(gate.head_pass), gate.head_pass, true]);
  }
  rows.push(["Same-verb gate (same verb + Jaccard ≥ " + gate.verb_jaccard_threshold + (gate.same_verb_requires_head ? " + head" : "") + ")", gate.verb_pass ? "opened" : "closed", gate.verb_pass, false]);
  rows.push(["Gate opened by any rule", yesNo(gate.opened), gate.opened, false]);
  return "<ul class='gate'>" + rows.map((row) => {
    const failedOpen = gate.opened && !row[2] && row[0] !== "Gate opened by any rule";
    const kind = row[2] ? "pass" : (failedOpen ? "neutral" : "fail");
    const value = failedOpen ? row[1] + " · another rule opened the gate" : row[1];
    return "<li class='" + kind + (row[3] ? " sub" : "") + "'><span>" + esc(row[0]) + "</span><strong>" + esc(value) + "</strong></li>";
  }).join("") + "</ul>";
}

function contributionStack(components) {
  const parts = (components || []).map((item) => {
    const width = Math.max(0, Number(item.contribution || 0) * 100);
    return "<i class='c-" + esc(item.key) + "' style='width:" + width + "%' title='" +
      esc(item.label + " " + item.contribution) + "'></i>";
  }).join("");
  return "<div class='stack' aria-hidden='true'>" + parts + "</div>" +
    "<p class='token-line'>The stacked bar is the contribution of each component to E. A full bar would be E = 1. Widths are value × weight. The swatch on each row matches the segment.</p>";
}

function pathNote(item) {
  if (!item || item.key !== "path") return "";
  if (item.floor_applied) {
    return " Floor " + item.floor + " because the last token matches the domain head. Raw path Jaccard " + item.raw_value + ".";
  }
  if (item.raw_value != null) return " Raw path Jaccard " + item.raw_value + ".";
  return "";
}

function structureBlock(op) {
  const evidence = op.explicacion || {};
  const structure = evidence.structure;
  if (!structure) return "";
  const components = (structure.components || []).map((item) =>
    "<div class='component'><div><span><i class='swatch c-" + esc(item.key) + "'></i>" + esc(item.label) + "</span><small>" +
    esc(item.value) + " × " + esc(item.weight) + " = " + esc(item.contribution) +
    esc(pathNote(item)) +
    "</small></div>" + bar(item.value, "structure") + "</div>"
  ).join("");
  const runners = (structure.runners_up || []).map((item) => {
    const assigned = item.assigned_to
      ? " · assigned to " + item.assigned_to.method + " " + item.assigned_to.path
      : " · not assigned";
    return "<li>" + esc(item.operation_id || item.path) + " · " + esc(item.method) + " " + esc(item.path) +
      " · E " + esc(item.e_pair) + esc(assigned) + "</li>";
  }).join("");
  const margin = structure.runner_margin == null
    ? ""
    : "<p class='aviso'>Margin over the next gate candidate: " + esc(structure.runner_margin) +
      ". A higher E can appear here when the global assignment gave that operation to another contract operation.</p>";
  const opened = (structure.opened_by || []).map(openedLabel).join("; ") || "none";
  const last = structure.gate && structure.gate.last_token ? structure.gate.last_token : "none";
  const passers = structure.gate_passers == null
    ? ""
    : (structure.opened_by || []).includes("head")
      ? "<p class='aviso'>" + esc(structure.gate_passers) + " of " + esc(structure.domain_operations) +
        " BIAN operations in this domain passed the gate. That is expected: the domain-head rule depends only on this operation's last path token (\"" +
        esc(last) + "\"), not on the BIAN operation, so it opens every operation in the domain. The gate does not rank them. E did, and MiniLM was not used.</p>"
      : "<p class='aviso'>" + esc(structure.gate_passers) + " of " + esc(structure.domain_operations) +
        " BIAN operations passed the gate. E chose the assigned pair.</p>";
  const otherPassers = structure.gate_passers == null ? 0 : Math.max(0, structure.gate_passers - 1);
  const headNote = "<p class='aviso'>Domain head = last word of the first path segment of the BIAN domain. It is a name rule. " +
    (structure.gate && structure.gate.head_pass
      ? "This operation opened because its last path token is that head. Operations whose last token is not the head stay closed unless another gate rule opens. "
      : "") +
    "E then decided which BIAN operation was paired. Schema similarity is part of E and does not open the gate. Action compares verb families, not a collection versus one resource.</p>";
  return "<section class='section'><h3>Why a pair was possible</h3>" +
    "<p>Opened by: " + esc(opened) + ".</p>" +
    passers +
    gateRows(structure.gate) +
    headNote +
    "</section>" +
    "<section class='section'><h3>Structure · E " + esc(structure.e_pair) + "</h3>" +
    "<p class='aviso'>Weighted sum of six components. These bars compare structure. They are not a conformance check, and they do not use the contract level colours.</p>" +
    contributionStack(structure.components) +
    "<div class='components'>" + components + "</div>" +
    "<p class='token-line'>Contract tokens: " + esc((structure.contract_tokens || []).join(", ") || "none") + "</p>" +
    "<p class='token-line'>BIAN tokens: " + esc((structure.bian_tokens || []).join(", ") || "none") +
    " <span title='BIAN tag tokens are not split on camel case, so a tag such as virtualaccountfacility does not match account.'>Tag tokens are not camel-split.</span></p>" +
    "<p class='token-line'>Shared tokens: " + esc((structure.shared_tokens || []).join(", ") || "none") + "</p>" +
    "<p class='token-line'>BIAN tag: " + esc(structure.bian_tag || "none") + " · action term: " + esc(structure.action_term || "none") +
    ". This tag counts once toward C, however many pairs use it.</p>" +
    (runners ? "<h4>Top " + Math.min(3, otherPassers) + " of " + otherPassers + " other gate passers, by E</h4>" + margin + "<ul class='plain'>" + runners + "</ul>" : "") +
    "</section>";
}

function truncationNote(semantics) {
  const notes = [];
  if (semantics.contract_truncated === true) notes.push("The contract text exceeds the model input length and was truncated.");
  if (semantics.bian_truncated === true) notes.push("The BIAN text exceeds the model input length and was truncated.");
  if (semantics.contract_truncated == null || semantics.bian_truncated == null) {
    notes.push("Truncation could not be checked for this pair.");
  }
  return notes.length ? "<p class='aviso'>" + esc(notes.join(" ")) + "</p>" : "";
}

function semanticsBlock(op) {
  const semantics = (op.explicacion || {}).semantics;
  if (!semantics) {
    return "<section class='section'><h3>Semantics</h3><p>No evidence is available for this operation.</p></section>";
  }
  if (!semantics.computed) {
    const text = semantics.contract_text
      ? "<div class='texts single'><div><h4>Contract text, MiniLM input if this operation had a pair</h4><p>" +
        esc(semantics.contract_text) + "</p><small>" + esc(semantics.contract_source || "") + "</small></div></div>"
      : "";
    return "<section class='section'><h3>Semantics · not computed</h3><p>" +
      esc(semantics.note || "Not computed.") + "</p>" + text + "</section>";
  }
  if (semantics.s_minilm == null) {
    return "<section class='section'><h3>Semantics · MiniLM not available</h3><p>MiniLM was unavailable. Official S used lexical overlap for this run: " +
      esc(semantics.s_lexical) + ".</p></section>";
  }
  const contractWords = String(semantics.contract_text || "").trim().split(/\s+/).filter(Boolean).length;
  const bianWords = String(semantics.bian_text || "").trim().split(/\s+/).filter(Boolean).length;
  return "<section class='section'><h3>Semantics · MiniLM cosine " + esc(semantics.s_minilm) + "</h3>" +
    "<p class='aviso'>Scored after the pair was assigned. It did not choose or reject this pair. The official S is the raw cosine. This screen applies no cut. The bar is not coloured as good or bad. Cosine is not a probability.</p>" +
    "<div class='component'><div><span>MiniLM cosine</span><small>this pair's cosine · official S is the mean over paired operations · " + esc(semantics.s_minilm) + "</small></div>" + bar(semantics.s_minilm, "semantic") + "</div>" +
    "<div class='texts'><div><h4>Contract text compared</h4><p>" + esc(semantics.contract_text || "") + "</p><small>" + esc(semantics.contract_source || "") + " · " + contractWords + " words</small></div>" +
    "<div><h4>BIAN text compared</h4><p>" + esc(semantics.bian_text || "") + "</p><small>" + esc(semantics.bian_source || "") + " · " + bianWords + " words</small></div></div>" +
    "<p class='aviso'>Model: paraphrase-multilingual-MiniLM-L12-v2. MiniLM reads only summary and description, or operationId if both are empty. Parameters and schemas are not in this text. E uses them. Lexical overlap " + esc(semantics.s_lexical) + " is not part of the official score.</p>" +
    truncationNote(semantics) +
    "</section>";
}

function diagnosticBlock(op) {
  const evidence = op.explicacion || {};
  if (evidence.outcome === "paired" || evidence.outcome === "no_domain" || evidence.outcome === "unavailable") return "";
  if (evidence.outcome === "assignment_lost") {
    const items = (evidence.candidates || []).map((item) => {
      const assigned = item.assigned_to ? " · assigned to " + item.assigned_to.method + " " + item.assigned_to.path : "";
      return "<li><strong>" + esc(item.operation_id || item.path) + "</strong> · " + esc(item.method) + " " + esc(item.path) +
        " · E " + esc(item.e_pair) + esc(assigned) + "</li>";
    }).join("");
    return items
      ? "<section class='section'><h3>Gate candidates assigned to another contract operation</h3><ul class='plain'>" + items + "</ul></section>"
      : "";
  }
  const diagnostic = evidence.diagnostic;
  if (!diagnostic) return "";
  const heads = (diagnostic.heads || []).join(", ") || "none";
  const tie = diagnostic.tie_count > 1
    ? diagnostic.tie_count + " operations tie at resource Jaccard " + diagnostic.top_resource_jaccard +
      ". The rows below are examples of that tie, not a ranking of meaning."
    : "Highest resource Jaccard in this domain: " + diagnostic.top_resource_jaccard + ".";
  const items = (diagnostic.examples || []).map((item) =>
    "<li><strong>" + esc(item.operation_id || item.path) + "</strong> · " + esc(item.method) + " " + esc(item.path) +
    " · resource Jaccard " + esc(item.resource_jaccard) +
    " · shared tokens: " + esc((item.shared_tokens || []).join(", ") || "none") +
    " · same verb: " + esc(yesNo(item.same_verb)) +
    " · gate: " + esc(item.gate_opened ? "opened" : "closed") + "</li>"
  ).join("");
  const sample = (diagnostic.examples || []).find((item) => item.same_verb) || (diagnostic.examples || [])[0];
  const sampleGate = sample && sample.gate;
  const sameVerbLines = sampleGate
    ? "<li class='sub " + (sampleGate.same_verb ? "pass" : "fail") + "'><span>Same HTTP verb as " +
      esc(sample.method + " " + sample.path) + "</span><strong>" + esc(yesNo(sampleGate.same_verb)) + "</strong></li>" +
      "<li class='sub " + (sampleGate.verb_jaccard_pass ? "pass" : "fail") + "'><span>Resource Jaccard " +
      esc(sampleGate.resource_jaccard) + " ≥ " + esc(sampleGate.verb_jaccard_threshold) +
      "</span><strong>" + esc(yesNo(sampleGate.verb_jaccard_pass)) + "</strong></li>" +
      (sampleGate.same_verb_requires_head
        ? "<li class='sub " + (sampleGate.head_pass ? "pass" : "fail") + "'><span>Same-verb rule also needs the domain head</span><strong>" +
          esc(yesNo(sampleGate.head_pass)) + "</strong></li>"
        : "") +
      "<li class='" + (sampleGate.verb_pass ? "pass" : "fail") + "'><span>Same-verb gate for this example</span><strong>" +
      esc(sampleGate.verb_pass ? "opened" : "closed") + "</strong></li>"
    : "";
  const heading = evidence.outcome === "zero_e" ? "Why no pair was assigned" : "Why the gate stayed closed";
  return "<section class='section'><h3>" + heading + "</h3>" +
    "<p class='aviso'>Unaligned means no structural pair in the reported domain. This operation enters the contract E as 0 and is not in S. Another BIAN domain may fit this operation.</p>" +
    "<ul class='gate'>" +
    "<li class='" + (diagnostic.head_pass ? "pass" : "fail") + "'><span>Last path token \"" +
    esc(diagnostic.last_token || "none") + "\" is the domain head (" + esc(heads) + ")</span><strong>" +
    esc(yesNo(diagnostic.head_pass)) + "</strong></li>" +
    "<li class='" + (Number(diagnostic.top_resource_jaccard) >= Number(diagnostic.resource_threshold) ? "pass" : "fail") +
    "'><span>Best resource Jaccard " + esc(diagnostic.top_resource_jaccard) + " ≥ " + esc(diagnostic.resource_threshold) +
    "</span><strong>" + esc(Number(diagnostic.top_resource_jaccard) >= Number(diagnostic.resource_threshold) ? "yes" : "no") +
    "</strong></li>" +
    sameVerbLines + "</ul>" +
    "<p class='token-line'>Contract tokens: " + esc((diagnostic.contract_tokens || []).join(", ") || "none") + "</p>" +
    "<p class='aviso'>" + esc(tie) + " These rows are diagnostic. They are not pairs, and MiniLM did not score them.</p>" +
    (items ? "<ul class='plain diagnostic'>" + items + "</ul>" : "") +
    "</section>";
}

function renderDetail(result, selected) {
  const { file, op, key } = selected;
  const corrected = Boolean(decisions[key]);
  const stateClass = corrected ? "corregida" : op.estado;
  const structural = op.estado === "alineada"
    ? "Aligned (structural pair; this does not assert semantic agreement)"
    : "Unaligned (no structural pair)";
  const stateLabel = corrected ? "Corrected · " + structural : structural;
  const suggestion = op.sugerencia
    ? op.sugerencia.bian_operation_id + " · " + op.sugerencia.bian_method + " " + op.sugerencia.bian_path
    : "No pair";
  const learned = op.sugerencia && op.sugerencia.probabilidad_aprendida != null
    ? "<p class='aviso'>Learned probability " + esc(op.sugerencia.probabilidad_aprendida) +
      ". Reviewer-trained ranker over MiniLM S, E and lexical S. It is not the official score and not a semantic verdict.</p>"
    : "";
  const reviewText = op.sugerencia
    ? "Do you agree with this structural pair? The correction is stored and does not change this evaluation score."
    : "Do you agree there is no structural pair in this domain? The correction is stored and is not used for training.";
  resultEl.innerHTML =
    "<p class='aviso'>" + esc(result.aviso) + "</p>" +
    "<div class='detail-head'><span class='verb " + esc(op.method) + "'>" + esc(op.method) + "</span>" +
    "<div><h2>" + esc(op.path) + "</h2><p>" + esc(op.operation_id || op.summary || file.filename) +
    " · <span class='state " + stateClass + "'>" + esc(stateLabel) + "</span></p></div></div>" +
    "<section class='section'><h3>BIAN pair</h3><p>" + esc(suggestion) + "</p><p class='aviso'>" + esc(op.razon) + "</p></section>" +
    structureBlock(op) +
    diagnosticBlock(op) +
    semanticsBlock(op) +
    "<section class='section'><h3>Review</h3><p>" + esc(reviewText) + "</p>" +
    learned + "<div class='actions'></div></section>";
  const actionBox = resultEl.querySelector(".actions");
  const choices = op.sugerencia
    ? [["aceptar", "Agree with pair"], ["rechazar", "Disagree with pair"], ["no_puedo_decirlo", "Cannot say"]]
    : [["aceptar", "Agree there is no pair"], ["rechazar", "A pair was expected"], ["no_puedo_decirlo", "Cannot say"]];
  for (const [decision, label] of choices) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    if (decisions[key] === decision) button.classList.add("chosen");
    button.onclick = () => correct(file.filename, op, decision, key);
    actionBox.appendChild(button);
  }
}

function metric(label, value, note, extra) {
  return "<div class='metric'><span>" + esc(label) + "</span><strong class='" + esc(extra || "") + "'>" +
    esc(value) + "</strong><small>" + esc(note) + "</small></div>";
}

async function correct(filename, op, decision, key) {
  const reviewer = document.getElementById("reviewer").value.trim();
  if (!reviewer) {
    statusEl.textContent = "Enter the reviewer name before correcting.";
    document.getElementById("reviewer").focus();
    return;
  }
  const response = await fetch(api + "/evaluations/" + currentId + "/corrections", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      filename,
      method: op.method,
      path: op.path,
      decision,
      reviewer,
      bian_operation_id: op.sugerencia ? op.sugerencia.bian_operation_id : null,
    }),
  });
  const body = await response.json();
  if (response.ok) {
    decisions[key] = decision;
    statusEl.textContent = "Correction saved.";
    if (lastEvaluation) render(lastEvaluation);
  } else {
    statusEl.textContent = body.detail;
  }
}

function applyEditorWidth(width) {
  const max = Math.max(320, window.innerWidth - 420);
  const next = Math.min(max, Math.max(280, width));
  document.documentElement.style.setProperty("--editor-width", next + "px");
  splitterEl.setAttribute("aria-valuenow", String(Math.round(next)));
  localStorage.setItem("editor-width", String(Math.round(next)));
  editor.refresh();
}

const savedWidth = Number(localStorage.getItem("editor-width"));
if (savedWidth) applyEditorWidth(savedWidth);

splitterEl.addEventListener("pointerdown", (event) => {
  event.preventDefault();
  splitterEl.setPointerCapture(event.pointerId);
  document.body.classList.add("resizing");
});
splitterEl.addEventListener("pointermove", (event) => {
  if (!document.body.classList.contains("resizing")) return;
  applyEditorWidth(event.clientX);
});
splitterEl.addEventListener("pointerup", () => document.body.classList.remove("resizing"));
splitterEl.addEventListener("dblclick", () => {
  localStorage.removeItem("editor-width");
  document.documentElement.style.setProperty("--editor-width", "38%");
  editor.refresh();
});
splitterEl.addEventListener("keydown", (event) => {
  const current = document.querySelector(".editor-pane").getBoundingClientRect().width;
  if (event.key === "ArrowLeft") applyEditorWidth(current - 24);
  if (event.key === "ArrowRight") applyEditorWidth(current + 24);
});
window.addEventListener("resize", () => editor.refresh());
