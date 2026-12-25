/* Page web de contrôle de PS5 Fedora - Base.
 * Tout passe par l'API JSON du serveur local (app/ps5base/webserver.py).
 * Chaque section reprend les paramètres et actions de l'application :
 * un changement ici s'applique tout de suite dans la fenêtre GTK.
 */

"use strict";

const state = {
  texts: {},
  lang: "en",
  dir: "ltr",
  languages: [],
  appName: "PS5 Fedora - Base",
  version: "",
  data: null,
  schema: null,
  values: null,
  account: null,
  logs: [],
  logSeq: 0,
  section: "dashboard",
  rendered: null,
  settingsLoading: false,
  timer: null,
  auth: { required: false, logged_in: true, user: "" },
};

const SECTIONS = [
  ["dashboard", "web.nav.dashboard", "▦"],
  ["settings", "web.nav.settings", "⚙"],
  ["actions", "web.nav.actions", "▶"],
  ["downloads", "downloads.title", "⬇"],
  ["terminal", "terminal.title", ">_"],
  ["updates", "home.tab.updates", "⟳"],
  ["account", "settings.section.account", "☺"],
  ["app", "web.nav.app", "ℹ"],
];

const STATUS_KEYS = {
  queued: "downloads.status.queued",
  running: "downloads.status.running",
  paused: "downloads.status.paused",
  done: "downloads.status.done",
  error: "downloads.status.error",
  cancelled: "downloads.status.cancelled",
};

/* ------------------------------------------------------------------ outils */

function t(key, vars) {
  let text = state.texts[key] || key;
  if (vars) {
    for (const name of Object.keys(vars)) {
      text = text.split("{" + name + "}").join(String(vars[name]));
    }
  }
  return text;
}

function esc(value) {
  return String(value === null || value === undefined ? "" : value).replace(/[&<>"']/g, (ch) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]
  ));
}

function toast(message) {
  const el = document.getElementById("toast");
  el.textContent = String(message);
  el.classList.remove("hidden");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.add("hidden"), 3500);
}

function humanSize(value) {
  const size = Number(value || 0);
  if (!size) return "0 o";
  const units = ["o", "Ko", "Mo", "Go"];
  let index = 0;
  let current = size;
  while (current >= 1024 && index < units.length - 1) {
    current /= 1024;
    index += 1;
  }
  return index === 0 ? `${current.toFixed(0)} o` : `${current.toFixed(1)} ${units[index]}`;
}

async function api(path, options) {
  const opts = options || {};
  const init = {
    method: opts.method || "GET",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
  };
  if (opts.body !== undefined) init.body = JSON.stringify(opts.body);
  const response = await fetch(path, init);
  let data = {};
  try {
    data = await response.json();
  } catch (err) {
    data = { ok: false, error: "HTTP " + response.status };
  }
  if (response.status === 401) {
    showLogin();
    throw new Error(data.error || "auth");
  }
  if (!response.ok || data.ok === false) {
    throw new Error(data.error || ("HTTP " + response.status));
  }
  return data;
}

/* ------------------------------------------------------------- connexion */

async function loadTextsOnly() {
  try {
    const response = await fetch("/api/lang", { credentials: "same-origin" });
    const data = await response.json();
    // Garde les textes actuels si la réponse n'est pas valide.
    if (!response.ok || !data || !data.texts) return;
    state.texts = data.texts;
    state.lang = data.code || "en";
    state.dir = data.dir || "ltr";
    state.languages = data.languages || [];
    state.appName = data.app_name || state.appName;
    state.version = data.version || "";
    state.schema = null;
  } catch (err) {
    /* garde les textes actuels */
  }
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.dir;
}

function showLogin() {
  stopPolling();
  document.getElementById("app").classList.add("hidden");
  const login = document.getElementById("login");
  login.classList.remove("hidden");
  loadTextsOnly().then(() => {
    document.getElementById("login-title").textContent = t("web.login.title");
    document.getElementById("login-sub").textContent = t("web.login.subtitle");
    document.getElementById("login-user-label").textContent = t("web.login.user");
    document.getElementById("login-pass-label").textContent = t("web.login.password");
    document.getElementById("login-submit").textContent = t("web.login.submit");
    document.getElementById("login-error").textContent = "";
  });
}

async function submitLogin(event) {
  event.preventDefault();
  const user = document.getElementById("login-user").value.trim();
  const password = document.getElementById("login-pass").value;
  try {
    const response = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: JSON.stringify({ user, password }),
    });
    const data = await response.json();
    if (!response.ok || !data.ok) {
      document.getElementById("login-error").textContent = data.error || t("web.login.error");
      return;
    }
    document.getElementById("login-pass").value = "";
    await startApp();
  } catch (err) {
    document.getElementById("login-error").textContent = t("web.login.error");
  }
}

async function logout() {
  try {
    await fetch("/api/logout", { method: "POST", credentials: "same-origin" });
  } catch (err) { /* rien */ }
  showLogin();
}

/* ------------------------------------------------------------ démarrage */

async function startApp() {
  const authResponse = await fetch("/api/auth", { credentials: "same-origin" });
  state.auth = await authResponse.json();
  if (state.auth.required && !state.auth.logged_in) {
    showLogin();
    return;
  }
  document.getElementById("login").classList.add("hidden");
  document.getElementById("app").classList.remove("hidden");
  await loadLang();
  await refreshState(true);
  startPolling();
}

async function loadLang() {
  const data = await api("/api/lang");
  state.texts = data.texts || {};
  state.lang = data.code || "en";
  state.dir = data.dir || "ltr";
  state.languages = data.languages || [];
  state.appName = data.app_name || state.appName;
  state.version = data.version || state.version;
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.dir;
  renderChrome();
}

function renderChrome() {
  document.getElementById("app-name").textContent = state.appName;
  document.getElementById("version").textContent = "v" + state.version;
  const select = document.getElementById("lang-select");
  select.title = t("settings.language");
  select.innerHTML = state.languages
    .map((item) => `<option value="${esc(item[0])}" ${item[0] === state.lang ? "selected" : ""}>${esc(item[1])}</option>`)
    .join("");
  const userChip = document.getElementById("user-chip");
  const logoutButton = document.getElementById("logout-btn");
  if (state.auth && state.auth.required) {
    userChip.textContent = state.auth.user || "";
    userChip.classList.remove("hidden");
    logoutButton.textContent = t("login.logout");
    logoutButton.classList.remove("hidden");
  } else {
    userChip.classList.add("hidden");
    logoutButton.classList.add("hidden");
  }
  renderNav();
}

function renderNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = SECTIONS.map((item) => (
    `<button type="button" data-section="${item[0]}" class="${item[0] === state.section ? "active" : ""}">` +
    `<span class="nav-icon">${item[2]}</span><span>${esc(t(item[1]))}</span></button>`
  )).join("");
  nav.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => openSection(button.dataset.section));
  });
}

function openSection(section) {
  state.section = section;
  renderNav();
  renderPanel();
  if (section === "settings") loadSettings();
  if (section === "terminal") pollLogs();
}

/* --------------------------------------------------------------- état */

async function refreshState(first) {
  try {
    const data = await api("/api/state");
    state.data = data.state;
    // Ne reconstruire le panneau que s'il a changé de section ou de langue.
    // Sinon une saisie en cours (compte, URL, terminal) serait effacée.
    const rendered = state.rendered || {};
    const settingsStale = state.section === "settings" && !state.schema && !state.settingsLoading;
    if (first || rendered.section !== state.section || rendered.lang !== state.lang || settingsStale) {
      renderChrome();
      renderPanel();
    } else {
      updateLive();
    }
  } catch (err) {
    /* 401 déjà traité */
  }
}

function startPolling() {
  stopPolling();
  state.timer = setInterval(async () => {
    await refreshState(false);
    if (state.section === "terminal") await pollLogs();
  }, 1500);
}

function stopPolling() {
  if (state.timer) {
    clearInterval(state.timer);
    state.timer = null;
  }
}

async function loadSettings() {
  if (state.settingsLoading) return;
  state.settingsLoading = true;
  try {
    const data = await api("/api/settings");
    state.schema = data.schema;
    state.values = data.values;
    state.account = data.account;
  } catch (err) {
    return;
  } finally {
    state.settingsLoading = false;
  }
  renderSettings();
}

async function setSetting(key, value) {
  try {
    const data = await api("/api/settings", { method: "POST", body: { key, value } });
    state.values = data.values;
    toast(t("web.settings.saved"));
    if (key === "language") {
      await loadLang();
      await loadSettings();
      renderPanel();
    }
  } catch (err) {
    toast(err.message);
    await loadSettings();
  }
}

/* -------------------------------------------------------------- panneaux */

function renderPanel() {
  const panel = document.getElementById("panel");
  const section = state.section;
  state.rendered = { section, lang: state.lang };
  if (section === "dashboard") {
    panel.innerHTML = dashboardHtml();
  } else if (section === "settings") {
    panel.innerHTML = `<h1>${esc(t("web.nav.settings"))}</h1><p class="sub">${esc(t("web.settings.sub"))}</p><div id="settings-body"><div class="card">${esc(t("common.loading"))}</div></div>`;
    if (state.schema) renderSettings();
    else loadSettings();
  } else if (section === "actions") {
    panel.innerHTML = `<h1>${esc(t("web.nav.actions"))}</h1><p class="sub">${esc(t("web.actions.sub"))}</p><div id="actions-body" class="card"></div>`;
    renderActions();
  } else if (section === "downloads") {
    panel.innerHTML = `<h1>${esc(t("downloads.title"))}</h1>` +
      `<div class="card"><h2>${esc(t("downloads.add"))}</h2><div class="inline">` +
      `<input type="url" id="download-url" placeholder="${esc(t("web.downloads.url_placeholder"))}">` +
      `<button type="button" id="download-add" class="btn primary">${esc(t("downloads.add.button"))}</button>` +
      `<button type="button" id="downloads-clear" class="btn">${esc(t("downloads.clear"))}</button></div></div>` +
      `<div class="card" id="downloads-body"></div>`;
    document.getElementById("download-add").addEventListener("click", addDownload);
    document.getElementById("download-url").addEventListener("keydown", (event) => {
      if (event.key === "Enter") addDownload();
    });
    document.getElementById("downloads-clear").addEventListener("click", () => downloadsAction("clear"));
    renderDownloads();
  } else if (section === "terminal") {
    panel.innerHTML = `<h1>${esc(t("terminal.title"))}</h1><p class="sub">${esc(t("web.terminal.sub"))}</p>` +
      `<div class="card"><div class="terminal-log" id="terminal-log"></div>` +
      `<div class="inline" style="margin-top:10px">` +
      `<input type="text" id="terminal-input" placeholder="${esc(t("web.terminal.placeholder"))}" style="flex:1 1 240px">` +
      `<button type="button" id="terminal-send" class="btn primary">${esc(t("web.terminal.send"))}</button>` +
      `<button type="button" id="terminal-stop" class="btn danger">${esc(t("terminal.stop"))}</button>` +
      `<button type="button" id="terminal-clear" class="btn">${esc(t("terminal.clear"))}</button></div></div>`;
    renderTerminalLogs();
    document.getElementById("terminal-send").addEventListener("click", sendCommand);
    document.getElementById("terminal-input").addEventListener("keydown", (event) => {
      if (event.key === "Enter") sendCommand();
    });
    document.getElementById("terminal-stop").addEventListener("click", async () => {
      try { await api("/api/command/stop", { method: "POST", body: {} }); } catch (err) { toast(err.message); }
    });
    document.getElementById("terminal-clear").addEventListener("click", async () => {
      try {
        await api("/api/logs/clear", { method: "POST", body: {} });
        state.logs = [];
        state.logSeq = 0;
        renderTerminalLogs();
      } catch (err) { toast(err.message); }
    });
  } else if (section === "updates") {
    panel.innerHTML = `<h1>${esc(t("home.tab.updates"))}</h1><div id="updates-body"></div>`;
    renderUpdates();
  } else if (section === "account") {
    panel.innerHTML = `<h1>${esc(t("settings.section.account"))}</h1><p class="sub">${esc(t("account.sub"))}</p>` +
      `<div class="card"><div class="row"><div class="row-text"><strong>${esc(t("account.status"))}</strong><small id="account-status"></small></div></div>` +
      `<div class="row"><div class="row-text"><strong>${esc(t("account.user"))}</strong></div><input type="text" id="account-user" autocomplete="username"></div>` +
      `<div class="row"><div class="row-text"><strong>${esc(t("account.password"))}</strong><small>${esc(t("web.account.password_hint"))}</small></div><input type="password" id="account-password" autocomplete="new-password"></div>` +
      `<div class="inline" style="margin-top:12px"><button type="button" id="account-save" class="btn primary">${esc(t("account.save"))}</button>` +
      `<button type="button" id="account-remove" class="btn danger">${esc(t("account.remove"))}</button></div></div>`;
    fillAccount(true);
    document.getElementById("account-save").addEventListener("click", saveAccount);
    document.getElementById("account-remove").addEventListener("click", removeAccount);
  } else if (section === "app") {
    panel.innerHTML = appHtml();
    document.getElementById("uninstall-button").addEventListener("click", uninstallApp);
  }
}

/* ------------------------------------------------------------ tableau de bord */

function dashboardHtml() {
  const data = state.data;
  if (!data) return `<div class="card">${esc(t("common.loading"))}</div>`;
  const app = data.app || {};
  const update = data.update || {};
  const task = data.task || {};
  const web = data.web || {};
  const languageName = state.languages.find((item) => item[0] === data.language);
  const updateText = (update.status && update.status !== "idle" && update.message)
    ? update.message
    : t("updates.status.idle");
  const cards = [
    [t("web.nav.app"), app.name || "", "v" + (app.version || "") + " · " + t("info.mode." + (app.install_mode || "dev")), ""],
    [t("web.dashboard.task"), task.running ? t("web.dashboard.task.running") : t("web.dashboard.task.idle"), "", ""],
    [t("settings.api_enabled"), web.running ? (window.location.origin + "/") : t("info.web.off"), "", ""],
    [t("home.tab.updates"), updateText, "", ""],
    [t("info.language"), languageName ? languageName[1] : (data.language || ""), data.account && data.account.protected ? t("account.protected", { user: data.account.user }) : t("account.open"), ""],
  ];
  let html = `<h1>${esc(t("web.nav.dashboard"))}</h1><div class="cards">`;
  for (const card of cards) {
    html += `<div class="card card-tile"><span class="label">${esc(card[0])}</span><span class="value">${esc(card[1])}</span>` +
      (card[2] ? `<span class="detail">${esc(card[2])}</span>` : "") +
      (card[3] ? `<span class="detail">${esc(card[3])}</span>` : "") + `</div>`;
  }
  html += `</div>`;
  const appState = data.app_state || {};
  const keys = Object.keys(appState);
  if (keys.length) {
    html += `<div class="card"><h2>${esc(t("web.dashboard.state"))}</h2><div class="state-list">` +
      keys.map((key) => {
        const label = key.replace(/_/g, " ").replace(/^./, (ch) => ch.toUpperCase());
        const raw = appState[key];
        const value = typeof raw === "boolean" ? t(raw ? "common.yes" : "common.no") : raw;
        return `<div class="state-item"><small>${esc(label)}</small><span>${esc(value)}</span></div>`;
      }).join("") +
      `</div></div>`;
  }
  return html;
}

/* -------------------------------------------------------------- réglages */

function controlHtml(entry, value) {
  const title = `<span class="row-text"><strong>${esc(entry.title)}</strong>${entry.subtitle ? `<small>${esc(entry.subtitle)}</small>` : ""}</span>`;
  const attrs = `data-key="${esc(entry.key)}" data-type="${esc(entry.type)}"`;
  if (entry.type === "bool") {
    return `<label class="row">${title}<input type="checkbox" ${attrs} ${value ? "checked" : ""}></label>`;
  }
  if (entry.type === "choice" || entry.type === "language") {
    const options = (entry.choices || []).map((item) => (
      `<option value="${esc(item[0])}" ${String(item[0]) === String(value) ? "selected" : ""}>${esc(item[1])}</option>`
    )).join("");
    return `<label class="row">${title}<select ${attrs}>${options}</select></label>`;
  }
  if (entry.type === "int") {
    const min = entry.min !== undefined ? entry.min : 0;
    const max = entry.max !== undefined ? entry.max : 99999;
    return `<label class="row">${title}<input type="number" ${attrs} min="${esc(min)}" max="${esc(max)}" value="${esc(value)}"></label>`;
  }
  return `<label class="row">${title}<input type="text" ${attrs} value="${esc(value)}"></label>`;
}

function renderSettings() {
  const body = document.getElementById("settings-body");
  if (!body || !state.schema) return;
  const groups = [];
  const bySection = {};
  for (const entry of state.schema) {
    if (!bySection[entry.section]) {
      bySection[entry.section] = { title: entry.section_title || entry.section, entries: [] };
      groups.push(bySection[entry.section]);
    }
    bySection[entry.section].entries.push(entry);
  }
  let html = "";
  for (const group of groups) {
    html += `<div class="card" style="margin-bottom:14px"><p class="row-group-title">${esc(group.title)}</p>` +
      group.entries.map((entry) => controlHtml(entry, state.values ? state.values[entry.key] : "")).join("") +
      `</div>`;
  }
  body.innerHTML = html;
  body.querySelectorAll("[data-key]").forEach((input) => {
    input.addEventListener("change", () => {
      const key = input.dataset.key;
      const type = input.dataset.type;
      let value;
      if (type === "bool") value = input.checked;
      else if (type === "int") value = parseInt(input.value, 10);
      else value = input.value;
      setSetting(key, value);
    });
  });
}

/* ---------------------------------------------------------------- actions */

function renderActions() {
  const body = document.getElementById("actions-body");
  if (!body) return;
  const actions = (state.data && state.data.actions) || [];
  if (!actions.length) {
    body.innerHTML = `<p class="sub">${esc(t("web.actions.empty"))}</p>`;
    return;
  }
  body.innerHTML = `<div class="inline">` + actions.map((action) => (
    `<button type="button" class="btn ${action.danger ? "danger" : "primary"}" data-action="${esc(action.name)}">${esc(action.label || action.name)}</button>`
  )).join("") + `</div>`;
  body.querySelectorAll("button[data-action]").forEach((button) => {
    button.addEventListener("click", () => runAction(button.dataset.action, button.textContent, button.classList.contains("danger")));
  });
}

async function runAction(name, label, danger) {
  if (danger && !window.confirm(t("web.confirm", { action: label }))) return;
  try {
    const data = await api("/api/action", { method: "POST", body: { name } });
    const result = data.result || {};
    toast(result.message || t("common.done"));
    await refreshState(false);
  } catch (err) {
    toast(err.message);
  }
}

/* ---------------------------------------------------------- téléchargements */

async function addDownload() {
  const input = document.getElementById("download-url");
  const url = input.value.trim();
  if (!url) return;
  try {
    await api("/api/downloads/add", { method: "POST", body: { url } });
    input.value = "";
    toast(t("web.downloads.added"));
    await refreshState(false);
  } catch (err) {
    toast(err.message);
  }
}

async function downloadsAction(action, id) {
  try {
    const body = action === "clear" ? {} : { id };
    await api("/api/downloads/" + action, { method: "POST", body });
    await refreshState(false);
  } catch (err) {
    toast(err.message);
  }
}

function renderDownloads() {
  const body = document.getElementById("downloads-body");
  if (!body) return;
  const items = (state.data && state.data.downloads) || [];
  if (!items.length) {
    body.innerHTML = `<p class="sub">${esc(t("downloads.empty"))}</p>`;
    return;
  }
  body.innerHTML = items.map((item) => {
    const status = item.status || "queued";
    const received = Number(item.received || 0);
    const total = Number(item.total || 0);
    const percent = total ? Math.min(100, Math.round((received / total) * 100)) : 0;
    let detail = t(STATUS_KEYS[status] || "downloads.status.queued");
    if (total) detail += ` · ${humanSize(received)} / ${humanSize(total)}`;
    else if (received) detail += ` · ${humanSize(received)}`;
    if (item.error) detail += " — " + item.error;
    let buttons = "";
    if (status === "running" || status === "queued") {
      buttons = `<button type="button" class="btn small" data-dl="pause" data-id="${item.id}">${esc(t("downloads.pause"))}</button>` +
        `<button type="button" class="btn small danger" data-dl="cancel" data-id="${item.id}">${esc(t("downloads.cancel"))}</button>`;
    } else if (status === "paused" || status === "error" || status === "cancelled") {
      buttons = `<button type="button" class="btn small" data-dl="resume" data-id="${item.id}">${esc(t("downloads.resume"))}</button>` +
        `<button type="button" class="btn small" data-dl="remove" data-id="${item.id}">${esc(t("downloads.remove"))}</button>`;
    } else if (status === "done") {
      buttons = `<button type="button" class="btn small" data-dl="remove" data-id="${item.id}">${esc(t("downloads.remove"))}</button>`;
    }
    return `<div class="download-row"><div class="download-main"><strong>${esc(item.name)}</strong><small>${esc(detail)}</small></div>` +
      (status === "running" || status === "paused" ? `<div class="progress"><span style="width:${percent}%"></span></div>` : "") +
      `<div class="inline">${buttons}</div></div>`;
  }).join("");
  body.querySelectorAll("button[data-dl]").forEach((button) => {
    button.addEventListener("click", () => downloadsAction(button.dataset.dl, parseInt(button.dataset.id, 10)));
  });
}

/* -------------------------------------------------------------- terminal */

function logLineHtml(entry) {
  const tag = entry.tag || "out";
  return `<span class="${esc(tag)}">${esc(entry.line)}</span>`;
}

function renderTerminalLogs() {
  const log = document.getElementById("terminal-log");
  if (!log) return;
  log.innerHTML = state.logs.map(logLineHtml).join("\n");
  log.scrollTop = log.scrollHeight;
}

async function pollLogs() {
  try {
    const data = await api("/api/logs?since=" + state.logSeq);
    if (data.seq < state.logSeq) {
      state.logs = [];
      state.logSeq = 0;
    }
    if (data.lines && data.lines.length) {
      state.logs = state.logs.concat(data.lines).slice(-500);
      state.logSeq = data.seq;
      if (state.section === "terminal") renderTerminalLogs();
    }
  } catch (err) { /* rien */ }
}

async function sendCommand() {
  const input = document.getElementById("terminal-input");
  const command = input.value.trim();
  if (!command) return;
  try {
    await api("/api/command", { method: "POST", body: { command } });
    input.value = "";
  } catch (err) {
    toast(err.message);
  }
}

/* -------------------------------------------------------------- mises à jour */

function renderUpdates() {
  const body = document.getElementById("updates-body");
  if (!body) return;
  const data = state.data || {};
  const update = data.update || {};
  const info = update.info || {};
  const app = data.app || {};
  const status = update.status || "idle";
  const busy = status === "checking" || status === "installing";
  const message = update.message || t("updates.status.idle");
  let badge = "";
  if (update.available) badge = `<span class="badge warn">${esc(t("updates.version_available", { version: info.version || "" }))}</span>`;
  else if (status === "error") badge = `<span class="badge err">${esc(t("downloads.status.error"))}</span>`;
  else if (status === "checking" || status === "installing") badge = `<span class="chip">${esc(message)}</span>`;
  body.innerHTML = `<div class="card">` +
    `<div class="row"><div class="row-text"><strong>${esc(t("updates.installed"))}</strong><small>${esc(app.version || "")}</small></div></div>` +
    `<div class="row"><div class="row-text"><strong>${esc(t("updates.latest"))}</strong><small>${esc(info.version || (status === "done" ? app.version : "—"))}</small></div>${badge}</div>` +
    `<div class="row"><div class="row-text"><strong>${esc(t("updates.state"))}</strong><small>${esc(message)}</small></div></div>` +
    `<div class="inline" style="margin-top:12px">` +
    `<button type="button" id="update-check" class="btn" ${busy ? "disabled" : ""}>${esc(t("updates.check"))}</button>` +
    `<button type="button" id="update-install" class="btn primary" ${(!update.available || busy) ? "disabled" : ""}>${esc(t("updates.install"))}</button>` +
    `</div></div>`;
  document.getElementById("update-check").addEventListener("click", async () => {
    try { await api("/api/update/check", { method: "POST", body: {} }); } catch (err) { toast(err.message); }
  });
  document.getElementById("update-install").addEventListener("click", async () => {
    try { await api("/api/update/install", { method: "POST", body: {} }); toast(t("updates.installing")); } catch (err) { toast(err.message); }
  });
}

/* ---------------------------------------------------------------- compte */

function fillAccount(syncUser) {
  const account = (state.data && state.data.account) || state.account || { user: "", protected: false };
  const status = document.getElementById("account-status");
  const user = document.getElementById("account-user");
  const removeButton = document.getElementById("account-remove");
  if (!status || !user) return;
  status.textContent = account.protected ? t("account.protected", { user: account.user }) : t("account.open");
  // Le champ n'est rempli qu'à l'ouverture du panneau : le rafraîchissement
  // automatique ne doit jamais effacer une saisie en cours.
  if (syncUser === true) user.value = account.user || "";
  if (removeButton) removeButton.disabled = !account.protected;
}

async function saveAccount() {
  const user = document.getElementById("account-user").value.trim();
  const password = document.getElementById("account-password").value;
  try {
    await api("/api/account", { method: "POST", body: { user, password } });
    document.getElementById("account-password").value = "";
    toast(t("account.saved"));
    showLogin();
  } catch (err) {
    toast(err.message);
  }
}

async function removeAccount() {
  try {
    await api("/api/account", { method: "POST", body: { clear: true } });
    toast(t("account.removed"));
    await refreshState(false);
    fillAccount(true);
  } catch (err) {
    toast(err.message);
  }
}

/* ---------------------------------------------------------------- app */

function appHtml() {
  const app = (state.data && state.data.app) || {};
  return `<h1>${esc(t("web.nav.app"))}</h1>` +
    `<div class="card">` +
    `<div class="row"><div class="row-text"><strong>${esc(t("info.version"))}</strong></div><span>${esc(app.version || "")}</span></div>` +
    `<div class="row"><div class="row-text"><strong>${esc(t("info.mode"))}</strong></div><span>${esc(t("info.mode." + (app.install_mode || "dev")))}</span></div>` +
    `<div class="row"><div class="row-text"><strong>${esc(t("info.license"))}</strong></div><span>${esc(app.license || "")}</span></div>` +
    `<div class="row"><div class="row-text"><strong>${esc(t("info.repo"))}</strong><small><a href="${esc(app.repo || "#")}" target="_blank" rel="noopener">${esc(app.repo || "")}</a></small></div></div>` +
    `</div>` +
    `<div class="card"><h2>${esc(t("uninstall.title"))}</h2><p class="sub">${esc(t("uninstall.sub"))}</p>` +
    `<div class="inline" style="margin-top:12px"><button type="button" id="uninstall-button" class="btn danger">${esc(t("uninstall.button"))}</button></div></div>`;
}

async function uninstallApp() {
  if (!window.confirm(t("uninstall.confirm.body"))) return;
  try {
    await api("/api/uninstall", { method: "POST", body: {} });
    toast(t("uninstall.start"));
  } catch (err) {
    toast(err.message);
  }
}

/* ---------------------------------------------------------- mises à jour live */

function updateLive() {
  const section = state.section;
  if (section === "dashboard") {
    const panel = document.getElementById("panel");
    if (panel) panel.innerHTML = dashboardHtml();
  } else if (section === "actions") {
    renderActions();
  } else if (section === "downloads") {
    renderDownloads();
  } else if (section === "updates") {
    renderUpdates();
  } else if (section === "account") {
    fillAccount();
  }
}

/* --------------------------------------------------------------- langue */

async function onLanguageChange() {
  const select = document.getElementById("lang-select");
  await setSetting("language", select.value);
  state.schema = null;
  await refreshState(true);
}

/* --------------------------------------------------------------- init */

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("login-form").addEventListener("submit", submitLogin);
  document.getElementById("logout-btn").addEventListener("click", logout);
  document.getElementById("lang-select").addEventListener("change", onLanguageChange);
  startApp().catch(() => showLogin());
});
