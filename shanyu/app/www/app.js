/* 山屿智控 · Web 控制面板 */
(function () {
  "use strict";

  /* ---------------------------- 图标库（线性 SVG） ---------------------------- */
  var ICONS = {
    power: '<path d="M12 3.2v8.6"/><path d="M7.2 6.6a7.6 7.6 0 1 0 9.6 0"/>',
    grid: '<rect x="3.6" y="3.6" width="7" height="7" rx="2.4"/><rect x="13.4" y="3.6" width="7" height="7" rx="2.4"/><rect x="3.6" y="13.4" width="7" height="7" rx="2.4"/><rect x="13.4" y="13.4" width="7" height="7" rx="2.4"/>',
    folder: '<path d="M3.6 7.6a2.2 2.2 0 0 1 2.2-2.2h3.1l2 2.2h7.3a2.2 2.2 0 0 1 2.2 2.2v6.6a2.2 2.2 0 0 1-2.2 2.2H5.8a2.2 2.2 0 0 1-2.2-2.2z"/>',
    wifi: '<path d="M4.4 10.2a11 11 0 0 1 15.2 0"/><path d="M7.8 13.7a6.3 6.3 0 0 1 8.4 0"/><circle cx="12" cy="17.4" r="1.2" fill="currentColor" stroke="none"/>',
    refresh: '<path d="M20 12a8 8 0 1 1-2.5-5.8"/><path d="M20 3.8v4.6h-4.6"/>',
    gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    moon: '<path d="M20.4 15.3A8.8 8.8 0 0 1 8.7 3.6a8.8 8.8 0 1 0 11.7 11.7z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M18.4 5.6l-1.6 1.6M7.2 16.8l-1.6 1.6"/>',
    search: '<circle cx="11" cy="11" r="6.6"/><path d="M15.8 15.8l4.6 4.6"/>',
    chevron: '<path d="M6.6 9.4L12 14.8l5.4-5.4"/>',
    close: '<path d="M6.6 6.6l10.8 10.8M17.4 6.6L6.6 17.4"/>',
    plus: '<path d="M12 6.2v11.6M6.2 12h11.6"/>',
    more: '<circle cx="5.6" cy="12" r="1.4" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/><circle cx="18.4" cy="12" r="1.4" fill="currentColor" stroke="none"/>',
    monitor: '<rect x="2.9" y="4" width="18.2" height="12" rx="2.4"/><path d="M8.6 19.8h6.8"/>',
    pc: '<rect x="4" y="3.8" width="16" height="11.2" rx="2"/><path d="M2.8 18.6h18.4M8.2 21.2h7.6"/>',
    server: '<rect x="3.4" y="4" width="17.2" height="6.2" rx="2"/><rect x="3.4" y="13.8" width="17.2" height="6.2" rx="2"/><path d="M6.8 7.1h.01M6.8 16.9h.01"/>',
    lock: '<rect x="4.8" y="10.6" width="14.4" height="9.6" rx="2.6"/><path d="M8.4 10.6V8a3.6 3.6 0 0 1 7.2 0v2.6"/><path d="M12 14.4v2.2"/>',
    logout: '<path d="M15.4 4.6H6.2a2.6 2.6 0 0 0-2.6 2.6v9.6a2.6 2.6 0 0 0 2.6 2.6h9.2"/><path d="M12.6 12h8.2"/><path d="M17.6 8.8l3.2 3.2-3.2 3.2"/>',
    sliders: '<path d="M4 7.4h8.6M18.2 7.4H20M4 16.6h2.6M12.2 16.6H20"/><circle cx="15.4" cy="7.4" r="2.3"/><circle cx="9.4" cy="16.6" r="2.3"/>',
    thermo: '<path d="M13.8 14.4V5.6a1.8 1.8 0 1 0-3.6 0v8.8a3.6 3.6 0 1 0 3.6 0z"/>',
    plug: '<path d="M9 2.8v4.4M15 2.8v4.4"/><path d="M6.4 7.2h11.2v3.2a5.6 5.6 0 0 1-11.2 0z"/><path d="M12 16v5.2"/>',
    bulb: '<path d="M9.8 18.2h4.4M10.8 21h2.4"/><path d="M12 2.8a6.2 6.2 0 0 0-3.6 11.2c.4.3.6.7.6 1.2v.8h6v-.8c0-.5.2-.9.6-1.2A6.2 6.2 0 0 0 12 2.8z"/>',
    pin: '<path d="M12 21.2s6.9-6.6 6.9-11.2a6.9 6.9 0 1 0-13.8 0C5.1 14.6 12 21.2 12 21.2z"/><circle cx="12" cy="9.9" r="2.6"/>',
    gauge: '<path d="M3.8 16.6a8.6 8.6 0 1 1 16.4 0"/><path d="M12 16.6l3.8-4.8"/><circle cx="12" cy="16.6" r="1.2" fill="currentColor" stroke="none"/>',
    speaker: '<path d="M4.4 9.6h3l4.2-3.6v12L7.4 14.4h-3z"/><path d="M15.4 9.4a4 4 0 0 1 0 5.2"/><path d="M18 7a7.4 7.4 0 0 1 0 10"/>',
    printer: '<path d="M7 8.6V3.8h10v4.8"/><rect x="4" y="8.6" width="16" height="8.4" rx="2.4"/><path d="M7.6 17h8.8v3.2H7.6z"/>',
    gamepad: '<rect x="2.9" y="7.4" width="18.2" height="9.6" rx="4.4"/><path d="M7.5 10.6v3.2M5.9 12.2h3.2"/><circle cx="16.2" cy="11.4" r="1" fill="currentColor" stroke="none"/><circle cx="18.3" cy="13.6" r="1" fill="currentColor" stroke="none"/>',
    tv: '<rect x="3" y="4.4" width="18" height="12.4" rx="2.4"/><path d="M8.6 20.4h6.8"/>',
    box: '<path d="M12 2.9l8.4 4.6v9L12 21.1l-8.4-4.6v-9z"/><path d="M3.6 7.5L12 12l8.4-4.5M12 12v9.1"/>',
    clock: '<circle cx="12" cy="12" r="8.4"/><path d="M12 7.4V12l3.2 2.1"/>',
    bell: '<path d="M6.6 10.4a5.4 5.4 0 0 1 10.8 0v3.4l1.4 2.6H5.2l1.4-2.6z"/><path d="M10.4 19.2a1.8 1.8 0 0 0 3.2 0"/>',
    camera: '<rect x="3" y="6.6" width="18" height="12.4" rx="2.6"/><circle cx="12" cy="12.8" r="3.4"/><path d="M8.6 6.6l1.2-2.2h4.4l1.2 2.2"/>',
    cpu: '<rect x="5.6" y="5.6" width="12.8" height="12.8" rx="2.4"/><rect x="9.6" y="9.6" width="4.8" height="4.8" rx="1"/><path d="M10 2.8v2.8M14 2.8v2.8M10 18.4v2.8M14 18.4v2.8M2.8 10h2.8M2.8 14h2.8M18.4 10h2.8M18.4 14h2.8"/>',
    router: '<rect x="2.9" y="13.4" width="18.2" height="6.8" rx="2.4"/><path d="M6.6 16.8h.01M9.8 16.8h.01"/><path d="M9.2 9.2L7 7M14.8 9.2L17 7"/><circle cx="12" cy="9.8" r="2.4"/>',
    fridge: '<rect x="6" y="2.9" width="12" height="18.2" rx="2.4"/><path d="M6 10.4h12M9.4 6.6v1.8M9.4 13.6v2.4"/>',
    fan: '<circle cx="12" cy="12" r="8.4"/><path d="M12 12c.4-2.6 1.4-3.8 2.8-3.4 1.2.4 1.4 1.8.6 2.8-.8 1-2.2 1.2-3.4.6z"/><path d="M12 12c-2.4.8-4 .4-4.2-1-.2-1.2.9-2 2.2-1.8 1.3.2 2.2 1.4 2 2.8z"/><path d="M12 12c1.6 2 1.8 3.6.6 4.4-1 .6-2.2 0-2.4-1.2-.2-1.2.6-2.4 1.8-3.2z"/>',
    shield: '<path d="M12 3l7 2.8v5.4c0 4-2.9 7.4-7 9-4.1-1.6-7-5-7-9V5.8z"/><path d="M9.2 12.2l2 2 3.6-4"/>',
    user: '<circle cx="12" cy="8.4" r="3.6"/><path d="M5.4 20.2a6.6 6.6 0 0 1 13.2 0"/>',
    droplet: '<path d="M12 3.2c3.3 3.7 5.5 6.4 5.5 9a5.5 5.5 0 0 1-11 0c0-2.6 2.2-5.3 5.5-9z"/>',
    layers: '<path d="M12 3.6l8.4 4.2-8.4 4.2L3.6 7.8z"/><path d="M3.6 12.2l8.4 4.2 8.4-4.2"/><path d="M3.6 16.4l8.4 4.2 8.4-4.2"/>',
    flask: '<path d="M9.6 3.4h4.8M10.6 3.4v5.2L5.8 17a2.4 2.4 0 0 0 2.1 3.6h8.2a2.4 2.4 0 0 0 2.1-3.6l-4.8-8.4V3.4"/><path d="M7.9 14.6h8.2"/>',
    cloud: '<path d="M7.4 18.6h9.6a3.8 3.8 0 0 0 .3-7.6 5.4 5.4 0 0 0-10.4-1.4 4 4 0 0 0 .5 9z"/>',
    leaf: '<path d="M20.2 3.6C11.4 3.8 5.4 8.2 5.4 15c0 1.6.5 3.1 1.3 4.3"/><path d="M20.2 3.6c0 8.6-3.5 13.9-10.1 14.7"/><path d="M8 20.6c1.6-2.2 3.5-4.1 5.7-5.5"/>',
    sprout: '<path d="M12 21v-7.2"/><path d="M12 13.8c0-3.4 2.7-6.1 6.1-6.1 0 3.4-2.7 6.1-6.1 6.1z"/><path d="M12 13.8c0-3.4-2.7-6.1-6.1-6.1 0 3.4 2.7 6.1 6.1 6.1z"/>',
    code: '<path d="M9.4 7.2L4.6 12l4.8 4.8M14.6 7.2l4.8 4.8-4.8 4.8"/>',
    book: '<path d="M4.6 5.2A2.4 2.4 0 0 1 7 2.8h11.4v15H7a2.4 2.4 0 0 0-2.4 2.4z"/><path d="M4.6 18.2A2.4 2.4 0 0 1 7 15.8h11.4"/>',
    activity: '<path d="M3.6 12.4h3.4l2.2-6 3.6 12 2.4-6h5.2"/>'
  };

  var ICON_KEYS = ["monitor", "pc", "server", "lock", "sliders", "thermo", "plug", "bulb",
    "pin", "gauge", "speaker", "printer", "gamepad", "tv", "box", "clock", "bell", "camera",
    "cpu", "router", "fridge", "fan", "shield", "wifi", "user", "power", "grid", "folder"];

  var COLORS = ["#2f6bff", "#5b8cff", "#7c5cff", "#00b894", "#22b573", "#f59f0b",
    "#ef4b57", "#ec4899", "#0ea5e9", "#64748b"];

  var SVG_OPEN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" '
    + 'stroke-linecap="round" stroke-linejoin="round">';

  function svgHTML(key) {
    if (!key || !ICONS[key]) return "";
    return SVG_OPEN + ICONS[key] + "</svg>";
  }

  /* ---------------------------- 状态 ---------------------------- */
  var state = {
    app: {},
    settings: {},
    devices: [],
    online: {},
    onlineMethod: {},
    onlinePort: {},
    onlineNote: {},
    statusAt: "",
    statusLoaded: false,
    statusError: "",
    statusWarned: false,
    selectedId: null,
    view: "home",
    scope: "all",
    room: "all",
    query: "",
    // 智慧农场
    farm: { nodes: [], latest: {}, metrics: [], presets: [], queue: [], updatedAt: "" },
    farmNode: "",
    farmMetric: "",
    farmHistory: [],
    // 远程关机（SSH）
    osPresets: [],
    // API 文档
    docs: null,
    apiGroup: "all",
    apiQuery: "",
    apiSample: "esp32",
    // 内置使用文档
    docId: "wol-bios"
  };

  var draft = null;
  var confirmResolver = null;

  /* ---------------------------- 基础工具 ---------------------------- */
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function esc(str) {
    return String(str == null ? "" : str).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function iconSpan(key, cls) {
    var span = el("span", cls || "");
    span.innerHTML = svgHTML(key);
    return span;
  }
  function fillIcons(root) {
    (root || document).querySelectorAll("[data-icon]").forEach(function (node) {
      var key = node.getAttribute("data-icon");
      var size = node.getAttribute("data-size");
      node.innerHTML = svgHTML(key);
      if (size) {
        node.style.width = size + "px";
        node.style.height = size + "px";
      }
    });
  }

  function rawRequest(method, path, body) {
    var opts = { method: method, headers: {}, credentials: "same-origin" };
    if (body !== undefined) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    return fetch(path, opts).then(function (res) {
      return res.json().catch(function () { return { ok: false }; });
    });
  }

  function api(method, path, body) {
    return rawRequest(method, path, body).then(function (json) {
      if (!json || json.ok !== true) {
        var err = (json && json.error) || {};
        if (err.code === "unauthorized" || err.code === "setup_required") {
          authState.initialized = err.code !== "setup_required";
          authState.me = "";
          showGate(err.code === "setup_required" ? "尚未设置管理员账号" : "登录状态已失效，请重新登录");
        }
        throw new Error(err.message || "请求失败");
      }
      return json.data;
    });
  }

  /* ---------------------------- 登录与鉴权 ---------------------------- */
  var authState = { required: false, initialized: false, setupAllowed: false,
    username: "", me: "", deviceToken: "" };
  var gateWaiter = null;

  function showGate(message) {
    fillIcons($("loginGate"));
    $("gateFoot").textContent = "山屿智控"
      + (state.app && state.app.version ? " · v" + state.app.version : "");
    renderGate(message || "");
    $("loginGate").hidden = false;
  }

  function gateError(message) {
    if (message) {
      $("gateNotice").hidden = false;
      $("gateNotice").textContent = message;
    }
  }

  function clearGateInputs() {
    $("loginPass").value = "";
    $("setupPass").value = "";
    $("setupPass2").value = "";
    $("gateNotice").hidden = true;
  }

  function renderGate(message) {
    var setupMode = !authState.initialized && authState.setupAllowed;
    var locked = !authState.initialized && !authState.setupAllowed;
    $("setupForm").hidden = !setupMode;
    $("loginForm").hidden = setupMode || locked;
    $("gateSub").textContent = setupMode
      ? "首次使用 · 请创建管理员账号"
      : (locked ? "需要初始化管理员账号" : "智控面板 · 请登录后操作");
    if (locked) {
      $("gateNotice").hidden = false;
      $("gateNotice").textContent = "尚未设置管理员账号，且初始化窗口已关闭：请在飞牛「应用中心」停止再启动本应用，"
        + "然后在 30 分钟内重新打开页面完成设置（在 NAS 本机用 127.0.0.1 或 [::1] 访问不受此限制）。";
    } else {
      gateError(message);
    }
    try {
      if (setupMode) $("setupUser").focus();
      else if (!locked) $("loginUser").focus();
    } catch (e) { /* ignore */ }
  }

  function gateBusy(on) {
    $("loginSubmit").disabled = !!on;
    $("setupSubmit").disabled = !!on;
    $("loginSubmit").textContent = on ? "请稍候…" : "登 录";
    $("setupSubmit").textContent = on ? "请稍候…" : "创建并进入";
  }

  function afterSignedIn(data) {
    authState.initialized = true;
    authState.required = true;
    authState.setupAllowed = false;
    authState.username = (data && data.username) || authState.username;
    authState.me = (data && data.username) || "";
    $("loginGate").hidden = true;
    clearGateInputs();
    var waiter = gateWaiter;
    gateWaiter = null;
    if (waiter) waiter();
    else bootApp();
  }

  function submitLogin(ev) {
    if (ev) ev.preventDefault();
    var user = $("loginUser").value.trim();
    var pass = $("loginPass").value;
    if (!user || !pass) { gateError("请输入账号和密码"); return; }
    gateBusy(true);
    rawRequest("POST", "/api/login", {
      username: user, password: pass, remember: $("loginRemember").checked
    }).then(function (json) {
      gateBusy(false);
      if (!json || json.ok !== true) {
        gateError((json && json.error && json.error.message) || "登录失败");
        return;
      }
      afterSignedIn(json.data);
    }).catch(function () {
      gateBusy(false);
      gateError("网络异常，请稍后重试");
    });
  }

  function submitSetup(ev) {
    if (ev) ev.preventDefault();
    var user = $("setupUser").value.trim();
    var pass = $("setupPass").value;
    var pass2 = $("setupPass2").value;
    if (pass.length < 8) { gateError("密码至少需要 8 位"); return; }
    if (pass !== pass2) { gateError("两次输入的密码不一致"); return; }
    gateBusy(true);
    rawRequest("POST", "/api/auth/setup", { username: user, password: pass, confirm: pass2 })
      .then(function (json) {
        gateBusy(false);
        if (!json || json.ok !== true) {
          gateError((json && json.error && json.error.message) || "创建账号失败");
          return;
        }
        afterSignedIn(json.data);
      }).catch(function () {
        gateBusy(false);
        gateError("网络异常，请稍后重试");
      });
  }

  function doLogout() {
    rawRequest("POST", "/api/logout", {}).then(function () {
      location.reload();
    }).catch(function () {
      location.reload();
    });
  }

  function refreshAuthState() {
    return rawRequest("GET", "/api/auth/state").then(function (json) {
      if (!json || json.ok !== true) {
        // 旧版本服务端没有鉴权接口，保持原有无登录行为
        authState.required = false;
        return authState;
      }
      var data = json.data || {};
      authState.required = data.required !== false;
      authState.initialized = !!data.initialized;
      authState.setupAllowed = !!data.setupAllowed;
      authState.username = data.username || authState.username;
      authState.me = data.me || "";
      authState.deviceToken = data.deviceToken || authState.deviceToken;
      return authState;
    }).catch(function () { return authState; });
  }

  function toast(message, kind) {
    var wrap = $("toastWrap");
    var node = el("div", "toast " + (kind || ""), message);
    var tag = String(kind || "");
    if (tag.indexOf("long") >= 0) node.style.whiteSpace = "pre-line";
    wrap.appendChild(node);
    var wait = tag.indexOf("err") >= 0 ? 4600 : (tag.indexOf("long") >= 0 ? 9000 : 2400);
    setTimeout(function () {
      node.style.transition = "opacity .25s ease";
      node.style.opacity = "0";
      setTimeout(function () { node.remove(); }, 260);
    }, wait);
    if (wrap.children.length > 4) wrap.firstChild.remove();
  }

  function confirmBox(title, text) {
    return new Promise(function (resolve) {
      confirmResolver = resolve;
      $("confirmTitle").textContent = title;
      $("confirmText").textContent = text;
      $("confirmModal").hidden = false;
    });
  }
  $("btnConfirmYes").addEventListener("click", function () {
    $("confirmModal").hidden = true;
    if (confirmResolver) { confirmResolver(true); confirmResolver = null; }
  });
  $("btnConfirmNo").addEventListener("click", function () {
    $("confirmModal").hidden = true;
    if (confirmResolver) { confirmResolver(false); confirmResolver = null; }
  });

  /* ---------------------------- 主题 ---------------------------- */
  function systemTheme() {
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function applyTheme() {
    var mode = state.settings.theme || "auto";
    var real = mode === "auto" ? systemTheme() : mode;
    document.documentElement.setAttribute("data-theme", real);
    var key = real === "dark" ? "sun" : "moon";
    var railTheme = $("railTheme");
    if (railTheme) railTheme.innerHTML = svgHTML(key);
    var btnTheme = $("btnTheme");
    if (btnTheme) btnTheme.innerHTML = svgHTML(key);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", real === "dark" ? "#080b14" : "#eef3fd");
    try { localStorage.setItem("shanyu.theme", mode); } catch (e) { /* ignore */ }
  }
  function toggleTheme() {
    var real = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    state.settings.theme = real;
    applyTheme();
    api("PUT", "/api/settings", { theme: real }).then(function (d) {
      state.settings = d.settings;
    }).catch(function (e) { toast(e.message, "err"); });
  }
  $("railTheme").addEventListener("click", toggleTheme);
  $("btnTheme").addEventListener("click", toggleTheme);
  if (window.matchMedia) {
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
      if ((state.settings.theme || "auto") === "auto") applyTheme();
    });
  }

  /* ---------------------------- 数据视图 ---------------------------- */
  function roomsOf() {
    var map = [];
    state.devices.forEach(function (d) {
      var room = d.room || "默认";
      if (map.indexOf(room) < 0) map.push(room);
    });
    return map;
  }

  // 分组显示顺序：先按设置里保存的顺序，再补充设备实际使用的分组
  function allRooms() {
    var list = [];
    var saved = state.settings ? state.settings.roomOrder : null;
    if (Object.prototype.toString.call(saved) === "[object Array]") {
      saved.forEach(function (name) {
        var text = String(name == null ? "" : name).trim().slice(0, 24);
        if (text && list.indexOf(text) < 0) list.push(text);
      });
    }
    roomsOf().forEach(function (room) {
      if (list.indexOf(room) < 0) list.push(room);
    });
    return list;
  }
  function deviceById(id) {
    for (var i = 0; i < state.devices.length; i++) {
      if (state.devices[i].id === id) return state.devices[i];
    }
    return null;
  }
  function selectedDevice() {
    return state.selectedId ? deviceById(state.selectedId) : null;
  }
  function isOnline(d) {
    // 只要填了检测主机就参与探测（端口可留空，服务端会回落到 ping）
    return !!(d.host && state.online[d.id]);
  }
  function deviceIconHTML(d) {
    var html = svgHTML(d.icon);
    return html || esc(d.icon || "🔌");
  }

  function visibleDevices() {
    var q = state.query.trim().toLowerCase();
    return state.devices.filter(function (d) {
      if (state.scope === "online" && (!d.host || !isOnline(d))) return false;
      if (state.room !== "all" && (d.room || "默认") !== state.room) return false;
      if (!q) return true;
      return [d.name, d.mac, d.room, d.note, d.broadcast].join(" ").toLowerCase().indexOf(q) >= 0;
    });
  }

  /* ---------------------------- 渲染：磁贴 ---------------------------- */
  function buildTile(d) {
    var tile = el("button", "tile" + (state.selectedId === d.id ? " on" : ""));
    tile.type = "button";
    tile.dataset.id = d.id;

    // 状态文案：拿到结果前是「检测中」，拿到后是「在线 / 离线」，
    // 探测失败或这台设备没赶上时间则给出可重试的提示（不会一直卡在「检测中」）
    var known = !d.host || Object.prototype.hasOwnProperty.call(state.online, d.id);
    var online = known && isOnline(d);
    var stateText = "";
    var badgeCls = "";
    if (d.host && !known) {
      if (state.statusError) {
        stateText = "探测失败";
        badgeCls = " off";
      } else if (state.statusLoaded) {
        stateText = "未确认";
      } else {
        stateText = "检测中…";
        badgeCls = " wait";
      }
    } else if (d.host) {
      badgeCls = online ? " on" : " off";
    }
    tile.appendChild(el("i", "tile-badge" + badgeCls));

    var more = el("span", "tile-more");
    more.innerHTML = svgHTML("more");
    more.setAttribute("role", "button");
    more.setAttribute("aria-label", "更多操作");
    more.addEventListener("click", function (e) {
      e.stopPropagation();
      var exist = tile.querySelector(".pop-menu");
      document.querySelectorAll(".pop-menu").forEach(function (m) { m.remove(); });
      if (exist) return;
      var menu = el("div", "pop-menu");
      var items = [];
      if (d.host) items.push(["检测在线状态", function () { refreshDeviceStatus(d); }]);
      items.concat([["编辑按钮", function () { openEditor(d); }],
       ["复制按钮", function () { duplicateDevice(d); }],
       ["上移", function () { moveDevice(d, -1); }],
       ["下移", function () { moveDevice(d, 1); }],
       ["远程关机", function () { shutdownDevice(d); }],
       ["删除", function () { removeDevice(d); }]]).forEach(function (pair) {
        var danger = pair[0] === "删除" || pair[0] === "远程关机";
        var btn = el("button", danger ? "danger" : "", pair[0]);
        btn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          menu.remove();
          pair[1]();
        });
        menu.appendChild(btn);
      });
      tile.appendChild(menu);
    });
    tile.appendChild(more);

    var icon = el("span", "tile-icon");
    icon.innerHTML = deviceIconHTML(d);
    tile.appendChild(icon);

    var power = el("span", "tile-power");
    power.innerHTML = svgHTML("power");
    power.setAttribute("role", "button");
    power.setAttribute("aria-label", "立即唤醒");
    power.addEventListener("click", function (e) {
      e.stopPropagation();
      quickWake(d, tile);
    });
    tile.appendChild(power);

    tile.appendChild(el("span", "tile-name", d.name));
    var method = online ? (state.onlineMethod[d.id] || "") : "";
    var hitPort = online ? (state.onlinePort[d.id] || 0) : 0;
    var methodText = method
      ? " · " + method.toUpperCase() + (hitPort ? " " + hitPort : "")
      : "";
    var sub = d.host
      ? (known ? (online ? "在线" : "离线") + methodText : stateText) + " · " + d.host
      : (d.mode === "raw" ? "自定义指令" : (d.mac || "未设置 MAC"));
    tile.appendChild(el("span", "tile-sub", sub));
    if (d.host && state.onlineNote[d.id]) {
      tile.title = (online ? "在线判定" : "离线判定") + "：" + state.onlineNote[d.id]
        + "\n（磁贴右上角 ⋯ 菜单 →「检测在线状态」可重新测试）";
    } else if (d.host && state.statusError) {
      tile.title = "在线状态探测失败：" + state.statusError
        + "\n点右上角「刷新状态」重试";
    } else if (d.host && !known) {
      tile.title = "还没有拿到探测结果，点右上角「刷新状态」重试";
    }

    tile.addEventListener("click", function () { selectDevice(d.id); });
    tile.addEventListener("dblclick", function (e) { e.preventDefault(); selectDevice(d.id, true); });
    return tile;
  }

  function buildAddTile() {
    var tile = el("button", "tile add");
    tile.type = "button";
    var icon = el("span", "tile-icon");
    icon.innerHTML = svgHTML("plus");
    tile.appendChild(icon);
    tile.appendChild(el("span", "tile-name", "新增按钮"));
    tile.addEventListener("click", function () { openEditor(null); });
    return tile;
  }

  function renderTiles() {
    var wrap = $("tiles");
    wrap.innerHTML = "";
    var list = visibleDevices();
    wrap.classList.toggle("stacked", state.scope === "rooms" && state.room === "all");

    if (state.scope === "rooms" && state.room === "all") {
      var rooms = allRooms();
      var any = false;
      rooms.forEach(function (room) {
        var group = list.filter(function (d) { return (d.room || "默认") === room; });
        if (!group.length) return;
        any = true;
        var block = el("div", "tiles-group");
        block.appendChild(el("h4", "", room + " · " + group.length));
        var grid = el("div", "tiles");
        group.forEach(function (d) { grid.appendChild(buildTile(d)); });
        block.appendChild(grid);
        wrap.appendChild(block);
      });
      if (!any) wrap.appendChild(emptyNode());
      var addBlock = el("div", "tiles");
      addBlock.appendChild(buildAddTile());
      wrap.appendChild(addBlock);
      return;
    }

    if (!list.length) {
      wrap.appendChild(emptyNode());
    } else {
      list.forEach(function (d) { wrap.appendChild(buildTile(d)); });
      enableTileDrag(wrap, list);
    }
    // 任何视图（含「仅在线设备」为空时）都保留新增入口
    wrap.appendChild(buildAddTile());
  }

  // 磁贴拖拽排序（仅平铺视图；分组浏览下用「上移 / 下移」调整）
  var dragTileId = null;

  function enableTileDrag(wrap, list) {
    var tiles = [];
    list.forEach(function (d) {
      var node = wrap.querySelector('.tile[data-id="' + d.id + '"]');
      if (node) tiles.push(node);
    });
    tiles.forEach(function (tile) {
      tile.classList.add("sortable");
      tile.draggable = true;
      tile.addEventListener("dragstart", function (e) {
        dragTileId = tile.dataset.id;
        tile.classList.add("dragging");
        if (e.dataTransfer) {
          e.dataTransfer.effectAllowed = "move";
          try { e.dataTransfer.setData("text/plain", dragTileId); } catch (err) { /* ignore */ }
        }
      });
      tile.addEventListener("dragend", function () {
        dragTileId = null;
        tile.classList.remove("dragging");
        tiles.forEach(function (x) { x.classList.remove("drag-over"); });
      });
      tile.addEventListener("dragover", function (e) {
        if (!dragTileId || dragTileId === tile.dataset.id) return;
        e.preventDefault();
        tile.classList.add("drag-over");
      });
      tile.addEventListener("dragleave", function () { tile.classList.remove("drag-over"); });
      tile.addEventListener("drop", function (e) {
        if (!dragTileId || dragTileId === tile.dataset.id) return;
        e.preventDefault();
        tile.classList.remove("drag-over");
        var rect = tile.getBoundingClientRect();
        var after = rect.width > rect.height
          ? (e.clientX - rect.left) > rect.width / 2
          : (e.clientY - rect.top) > rect.height / 2;
        reorderDevices(dragTileId, tile.dataset.id, after);
      });
    });
  }

  function reorderDevices(fromId, toId, after) {
    var ids = state.devices.map(function (x) { return x.id; });
    var from = ids.indexOf(fromId);
    if (from < 0) return;
    ids.splice(from, 1);
    var to = ids.indexOf(toId);
    if (to < 0) return;
    ids.splice(after ? to + 1 : to, 0, fromId);
    api("PUT", "/api/devices/order", { ids: ids }).then(function (res) {
      state.devices = res.devices;
      render();
      toast("顺序已保存", "ok");
    }).catch(function (e) { toast(e.message, "err"); });
  }

  function emptyNode() {
    var node = el("div", "empty");
    var text = state.scope === "online"
      ? "当前没有检测到在线设备（需在按钮里填写「检测主机」与「在线检测端口」），可在下方新增按钮"
      : "没有匹配的按钮，试试调整分组或搜索条件，或在下方新增按钮";
    node.appendChild(el("p", "", text));
    return node;
  }

  function renderNodeChips(wrap) {
    var nodes = state.farm.nodes || [];
    if (nodes.length < 2) { wrap.hidden = true; return; }
    wrap.hidden = false;
    nodes.forEach(function (node) {
      var chip = el("button", "chip" + (state.farmNode === node.id ? " on" : ""), node.name || node.id);
      chip.type = "button";
      chip.addEventListener("click", function () {
        state.farmNode = node.id;
        renderFarm();
        fetchHistory();
      });
      wrap.appendChild(chip);
    });
  }

  function renderChips() {
    var wrap = $("roomChips");
    wrap.innerHTML = "";
    if (state.view === "farm") { renderNodeChips(wrap); return; }
    if (state.view !== "home") { wrap.hidden = true; return; }
    wrap.hidden = state.scope === "online";
    if (wrap.hidden) return;
    var items = [{ key: "all", label: "全部", count: state.devices.length }];
    allRooms().forEach(function (room) {
      items.push({
        key: room, label: room,
        count: state.devices.filter(function (d) { return (d.room || "默认") === room; }).length
      });
    });
    items.forEach(function (item) {
      var chip = el("button", "chip" + (state.room === item.key ? " on" : ""),
        item.label + " " + item.count);
      chip.type = "button";
      chip.addEventListener("click", function () {
        state.room = item.key;
        render();
      });
      wrap.appendChild(chip);
    });
  }

  function renderHero() {
    if (state.view === "farm") {
      var nodes = state.farm.nodes || [];
      var rows = Object.keys(state.farm.latest || {}).filter(function (k) { return state.farm.latest[k]; });
      $("heroSub").textContent = "智慧农场 · " + nodes.length + " 个节点 · "
        + rows.length + " 个节点有数据" + (state.farm.updatedAt ? " · " + state.farm.updatedAt.slice(11, 19) : "");
      return;
    }
    if (state.view === "api") {
      var total2 = 0;
      (state.docs || []).forEach(function (g) { total2 += g.items.length; });
      $("heroSub").textContent = "API 接口中心 · 共 " + total2 + " 个接口 · 供后续开发板固件对接调用";
      return;
    }
    if (state.view === "docs") {
      $("heroSub").textContent = "使用文档 · 共 " + GUIDES.length + " 篇 · 离线内置，随时查阅";
      return;
    }
    var total = state.devices.length;
    var probe = state.devices.filter(function (d) { return d.host; });
    var online = probe.filter(isOnline).length;
    var unknown = probe.filter(function (d) {
      return !Object.prototype.hasOwnProperty.call(state.online, d.id);
    }).length;
    var text = "共 " + total + " 个唤醒按钮 · " + roomsOf().length + " 个分组";
    if (probe.length) text += " · 在线 " + online + "/" + probe.length;
    if (state.statusError) text += " · 探测失败：" + state.statusError;
    else if (unknown) text += " · " + unknown + " 台待确认";
    if (state.query) text += " · 搜索「" + state.query + "」";
    $("heroSub").textContent = text;
  }

  function renderTitle() {
    var titles = { all: "全部设备", rooms: "按分组浏览", online: "在线设备" };
    if (state.view === "farm") titles = { all: "环境监测", rooms: "环境监测", online: "环境监测" };
    if (state.view === "api") titles = { all: "接口清单", rooms: "接口清单", online: "接口清单" };
    if (state.view === "docs") titles = { all: "内置文档", rooms: "内置文档", online: "内置文档" };
    $("groupTitle").textContent = titles[state.scope] || "全部设备";
    var appTitle = state.view === "farm" ? "智慧农场"
      : (state.view === "api" ? "接口中心" : (state.view === "docs" ? "使用文档" : "设备控制"));
    $("appbarTitle").textContent = appTitle;
  }

  function renderRail() {
    // 桌面左侧 rail 与手机底部标签栏共用一套 data-view / data-scope
    document.querySelectorAll(".rail-btn[data-view], .tab-btn").forEach(function (btn) {
      var view = btn.dataset.view;
      if (view === "home") {
        btn.classList.toggle("on", state.view === "home" && btn.dataset.scope === state.scope);
      } else {
        btn.classList.toggle("on", state.view === view);
      }
    });
  }

  /* ---------------------------- 渲染：指令编辑面板 ---------------------------- */
  function renderCmdTargets() {
    var select = $("cmdTarget");
    var keep = select.value;
    select.innerHTML = "";
    select.appendChild(new Option("全部设备（" + state.devices.length + "）", "all"));
    roomsOf().forEach(function (room) {
      var count = state.devices.filter(function (d) { return (d.room || "默认") === room; }).length;
      select.appendChild(new Option("分组 · " + room + "（" + count + "）", "room:" + room));
    });
    state.devices.forEach(function (d) {
      select.appendChild(new Option("设备 · " + d.name, "dev:" + d.id));
    });
    var target = state.selectedId ? "dev:" + state.selectedId : keep;
    var exists = Array.prototype.some.call(select.options, function (o) { return o.value === target; });
    select.value = exists ? target : "all";
  }

  function renderCmdPanel() {
    renderCmdTargets();
    var d = selectedDevice();
    var mode = d ? d.mode : ($("cmdMode").value || "wol");
    $("cmdMode").value = mode === "raw" ? "raw" : "wol";
    $("cmdRawBox").hidden = $("cmdMode").value !== "raw";
    if (d) {
      $("cmdBroadcast").value = d.broadcast || state.settings.defaultBroadcast || "255.255.255.255";
      $("cmdPort").value = d.port || state.settings.defaultPort || 9;
      $("cmdRepeat").value = d.repeat || state.settings.defaultRepeat || 1;
      if (d.mode === "raw") $("cmdPayload").value = d.payload || "";
    } else {
      $("cmdBroadcast").value = state.settings.defaultBroadcast || "255.255.255.255";
      $("cmdPort").value = state.settings.defaultPort || 9;
      $("cmdRepeat").value = state.settings.defaultRepeat || 1;
    }
    var tip = "选择磁贴后点击「发送广播」。目标为分组或全部时，按每个按钮自身的配置发送。";
    if (d) {
      tip = d.mode === "raw"
        ? "当前为自定义广播指令，可在下方修改 HEX 后发送。"
        : "将向 " + (d.broadcast || "255.255.255.255") + " 发送魔术包，MAC：" + (d.mac || "未设置");
      if (d.note) tip += " · " + d.note;
      tip += (d.host && d.sshUser)
        ? " · 已配置 SSH 远程关机（" + osLabel(d.osType) + "）"
        : " · 未配置 SSH，如需远程关机请在编辑按钮里填写";
    }
    $("cmdTip").textContent = tip;
    var disabled = !d;
    ["btnEditSel", "btnDupSel", "btnDelSel"].forEach(function (id) {
      $(id).disabled = disabled;
      $(id).style.opacity = disabled ? "0.45" : "";
    });
    $("btnSend").textContent = d ? "发送广播" : "发送广播（全部设备）";
    var sshReady = !!(d && d.host && d.sshUser);
    $("btnShutdownSel").disabled = !sshReady;
    $("btnShutdownSel").textContent = "远程关机";
    $("btnShutdownSel").title = sshReady
      ? "向目标主机发送 SSH 关机指令（" + osLabel(d.osType) + "）"
      : "请先在按钮里配置检测主机、SSH 用户名与密码";
  }

  function selectDevice(id, silent) {
    state.selectedId = id;
    renderTiles();
    renderCmdPanel();
    if (!silent) {
      var d = deviceById(id);
      if (d) {
        $("cmdTip").textContent = "已选中「" + d.name + "」，点击「发送广播」唤醒。"
          + ((d.host && d.sshUser)
            ? " · 已配置 SSH 远程关机（" + osLabel(d.osType) + "）"
            : " · 未配置 SSH，如需远程关机请在编辑按钮里填写");
      }
    }
  }

  var VIEW_TITLES = {
    home: '山屿智控 <span>局域网唤醒 · 远程关机</span>',
    farm: '山屿智控 <span>智慧农场</span>',
    api: '山屿智控 <span>接口中心</span>',
    docs: '山屿智控 <span>使用文档</span>'
  };

  var GUIDES = [
    {
      id: "wol-bios",
      title: "常见主板开启网络唤醒（WOL）",
      desc: "BIOS / 网卡 / 系统三层设置",
      html: '<h3>常见主板开启网络唤醒（WOL）</h3>'
        + '<p class="doc-lead">WOL 需要主板、网卡、系统三处都开启；缺任意一处都可能唤醒失败。</p>'
        + '<h4>1. BIOS / UEFI 通用设置</h4>'
        + '<ol><li>开机反复按 <code>Del</code> / <code>F2</code> 进入 BIOS。</li>'
        + '<li>在 <code>Advanced</code> / <code>Power Management</code> 中找到 <code>Wake on LAN</code>、<code>Power on by PCI-E</code> 或 <code>PCI-E Device Wake</code>，设为 <code>Enabled</code>。</li>'
        + '<li>关闭 <code>ERP Ready</code> / <code>ErP</code> 节能（开启会切断网卡待机供电）。</li>'
        + '<li>保存退出：<code>F10</code> → Yes。</li></ol>'
        + '<h4>2. 常见品牌入口</h4>'
        + '<ul><li>华硕：Advanced → APM → Power on by PCI-E/PCI = Enabled</li>'
        + '<li>技嘉：Power Management → Wake on LAN = Enabled</li>'
        + '<li>微星：Settings → Advanced → Power Management → Wake on LAN</li>'
        + '<li>华擎：Advanced → North Bridge → Wake on LAN</li>'
        + '<li>服务器 / 工作站：优先配置 BMC / IPMI 远程开机，WOL 作为备用</li></ul>'
        + '<h4>3. 操作系统内设置</h4>'
        + '<p><b>Windows</b>：设备管理器 → 网络适配器 → 网卡属性 → 电源管理 → 勾选「允许此设备唤醒计算机」；「高级」里把 <code>Wake on LAN</code> / <code>Green Ethernet</code> 设为 Enabled。</p>'
        + '<p><b>Linux</b>：执行 <code>sudo ethtool eth0 | grep -i wake</code>，看到 <code>Wake-on: g</code> 即已开启；否则执行 <code>sudo ethtool -s eth0 wol g</code>（把 eth0 换成实际网卡名）。</p>'
        + '<div class="doc-note">关机后请保持网线连接，交换机/路由器端口不要断电；部分节能路由器会阻断魔术包，可把目标机接在主路由器 LAN 口。</div>'
    },
    {
      id: "broadcast-ssh",
      title: "获取广播地址与远程关机设置",
      desc: "目标网段计算 · SSH 关机配置",
      html: '<h3>获取广播地址与远程关机设置</h3>'
        + '<p class="doc-lead">广播地址决定魔术包发往哪个网段；SSH 信息决定远程关机能否下发。</p>'
        + '<h4>1. 计算广播地址</h4>'
        + '<p>广播地址 = IP 与子网掩码按位或。例：<code>192.168.1.10</code> / <code>255.255.255.0</code> → <code>192.168.1.255</code>。</p>'
        + '<h4>2. 在各系统查看</h4>'
        + '<ul><li>Windows：<code>ipconfig /all</code>，查看 IPv4 地址与子网掩码。</li>'
        + '<li>Linux / macOS：<code>ip -4 addr</code> 或 <code>ifconfig</code>。</li>'
        + '<li>本机一键获取：应用 <b>设置 → 网卡自动</b>，会列出各网卡 IP / 掩码 / 广播地址；IPv6 网络用 <code>ff02::1%网卡名</code>。</li></ul>'
        + '<h4>3. 目标主机 SSH 关机设置</h4>'
        + '<ol><li>目标机开启 SSH 服务（Linux 安装 ssh-server，Windows 启用 OpenSSH Server）。</li>'
        + '<li>在按钮编辑页填写「检测主机」= 目标机 IP，「SSH 端口」默认 22，「用户名 / 密码」。</li>'
        + '<li>设备系统分类选 Linux / Ubuntu / Debian (sudo)，命令预设为 <code>echo 密码 | sudo -S shutdown -h now</code>；密码含特殊字符时可改用 sudo 免密。</li>'
        + '<li>先点「测试」确认 TCP / ARP / NDP 在线，再点「远程关机」。</li></ol>'
        + '<h4>4. 排查</h4>'
        + '<p>抓包确认广播是否发出：<code>tcpdump -i any udp port 9</code>。若目标机收不到，检查广播地址、防火墙与交换机端口隔离。</p>'
        + '<div class="doc-note">远程关机属于高风险操作，请先用一台可随时开机的小型主机测试，避免误关生产设备。</div>'
    }
  ];

  /* 视图状态持久化：刷新后回到上次的面板 / 分组 / 选中项 */
  var LS_VIEW = "shanyu.view";

  function saveViewState() {
    try {
      localStorage.setItem(LS_VIEW, JSON.stringify({
        view: state.view,
        scope: state.scope,
        room: state.room,
        selectedId: state.selectedId,
        farmNode: state.farmNode,
        farmMetric: state.farmMetric,
        docId: state.docId
      }));
    } catch (e) { /* 隐私模式下不可用则忽略 */ }
  }

  function loadViewState() {
    try {
      var raw = localStorage.getItem(LS_VIEW);
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }

  function renderDocs() {
    var nav = $("docsNav");
    var quick = $("docQuick");
    var article = $("docArticle");
    nav.innerHTML = "";
    quick.innerHTML = "";
    GUIDES.forEach(function (guide) {
      var on = guide.id === state.docId;
      var tab = el("button", "doc-tab" + (on ? " on" : ""));
      tab.type = "button";
      var title = el("b", "", guide.title);
      var desc = el("small", "", guide.desc);
      tab.appendChild(title);
      tab.appendChild(desc);
      tab.addEventListener("click", function () {
        state.docId = guide.id;
        renderDocs();
      });
      nav.appendChild(tab);

      var quickBtn = el("button", "mini" + (on ? " on" : ""), guide.title);
      quickBtn.type = "button";
      quickBtn.addEventListener("click", function () {
        state.docId = guide.id;
        renderDocs();
      });
      quick.appendChild(quickBtn);
    });
    var active = GUIDES.filter(function (g) { return g.id === state.docId; })[0] || GUIDES[0];
    article.innerHTML = active.html;
  }

  function applyView() {
    var isHome = state.view === "home";
    var isFarm = state.view === "farm";
    var isApi = state.view === "api";
    var isDocs = state.view === "docs";
    $("tiles").hidden = !isHome;
    $("viewFarm").hidden = !isFarm;
    $("viewApi").hidden = !isApi;
    $("viewDocs").hidden = !isDocs;
    $("cmdHome").hidden = !isHome;
    $("cmdFarm").hidden = !isFarm;
    $("cmdApi").hidden = !isApi;
    $("cmdDocs").hidden = !isDocs;
    $("cmdPanelTitle").textContent = isHome ? "指令编辑"
      : (isFarm ? "指令下发" : (isDocs ? "使用文档" : "接口信息"));
    $("heroTitle").innerHTML = VIEW_TITLES[state.view] || VIEW_TITLES.home;
    $("btnSearch").hidden = !isHome;
    $("abSearch").hidden = !isHome;
    if (!isHome) $("searchRow").hidden = true;
  }

  function render() {
    applyView();
    renderRail();
    renderTitle();
    renderHero();
    renderChips();
    renderApiTools();
    if (state.view === "home") {
      renderTiles();
      renderCmdPanel();
    } else if (state.view === "farm") {
      renderFarm();
      renderFarmPanel();
    } else if (state.view === "docs") {
      renderDocs();
    } else {
      renderApi();
    }
    saveViewState();
  }

  function setView(view) {
    state.view = view;
    render();
    if (view === "farm" && !(state.farm.metrics || []).length) fetchFarm();
    if (view === "api" && !state.docs) fetchDocs();
  }

  /* ---------------------------- 智慧农场 ---------------------------- */
  function metricMeta(key) {
    var list = state.farm.metrics || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].key === key) return list[i];
    }
    return null;
  }

  function pctOf(meta, value) {
    if (value == null) return null;
    var span = (meta.max - meta.min) || 1;
    return Math.max(0, Math.min(100, ((value - meta.min) / span) * 100));
  }

  function goodPct(meta, index) {
    var span = (meta.max - meta.min) || 1;
    return Math.max(0, Math.min(100, ((meta.good[index] - meta.min) / span) * 100));
  }

  function levelOf(key, value) {
    var meta = metricMeta(key);
    if (!meta || value == null) return "none";
    if (value >= meta.good[0] && value <= meta.good[1]) return "ok";
    var span = (meta.max - meta.min) || 1;
    var dist = Math.max((meta.good[0] - value) / span, (value - meta.good[1]) / span);
    return dist > 0.16 ? "bad" : "warn";
  }

  function fmtNum(value) {
    var num = Number(value);
    if (num !== num) return "—";
    if (Math.abs(num) >= 1000) return Math.round(num).toLocaleString();
    return String(Math.round(num * 100) / 100);
  }

  function shortTime(iso, long) {
    if (!iso) return "";
    return long ? String(iso).slice(11, 19) : String(iso).slice(11, 16);
  }

  function isNodeOnline(node) {
    if (!node.lastSeen) return false;
    var ts = Date.parse(node.lastSeen);
    if (!ts) return false;
    return (Date.now() - ts) < 180000;
  }

  function soilHealth(data) {
    var keys = ["soilMoisture", "soilTemp", "soilEc", "soilPh"];
    var score = 0, count = 0;
    keys.forEach(function (key) {
      var value = data ? data[key] : null;
      if (value == null) return;
      var level = levelOf(key, value);
      score += level === "ok" ? 100 : (level === "warn" ? 68 : 32);
      count++;
    });
    if (!count) return null;
    var value = Math.round(score / count);
    var label = value >= 85 ? "健康" : value >= 68 ? "良好" : value >= 45 ? "一般" : "需关注";
    var level = value >= 68 ? "ok" : value >= 45 ? "warn" : "bad";
    return { score: value, label: label, level: level, count: count };
  }

  function currentReading() {
    return (state.farm.latest || {})[state.farmNode] || null;
  }

  function firstNode() {
    var nodes = state.farm.nodes || [];
    if (nodes.length) return nodes[0].id;
    var keys = Object.keys(state.farm.latest || {}).filter(function (k) { return state.farm.latest[k]; });
    return keys.length ? keys[0] : "";
  }

  function fetchFarm() {
    return api("GET", "/api/farm/state").then(function (res) {
      state.farm = {
        nodes: res.nodes || [],
        latest: res.latest || {},
        metrics: res.metrics || [],
        presets: res.commands || [],
        queue: res.queue || [],
        updatedAt: res.updatedAt || ""
      };
      if (!state.farmNode) state.farmNode = firstNode();
      if (!state.farmMetric) state.farmMetric = (state.farm.metrics[0] || {}).key || "airTemp";
      if (state.view === "farm") render();
      return fetchHistory();
    }).catch(function (e) { toast("读取农场数据失败：" + e.message, "err"); });
  }

  function fetchHistory() {
    if (!state.farmNode) { state.farmHistory = []; return Promise.resolve(); }
    return api("GET", "/api/farm/telemetry?node=" + encodeURIComponent(state.farmNode) + "&limit=60")
      .then(function (res) {
        state.farmHistory = res.telemetry || [];
        if (state.view === "farm") renderFarmChart();
      }).catch(function () { state.farmHistory = []; });
  }

  function metricCard(meta, data, ts) {
    var value = data ? data[meta.key] : null;
    var level = levelOf(meta.key, value);
    var card = el("button", "metric" + (state.farmMetric === meta.key ? " on" : ""));
    card.type = "button";

    var head = el("div", "metric-head");
    var iconWrap = el("span", "metric-icon");
    iconWrap.setAttribute("data-icon", meta.icon || "gauge");
    head.appendChild(iconWrap);
    head.appendChild(el("span", "metric-label", meta.label));
    var tagText = level === "ok" ? "适宜" : level === "warn" ? "偏离" : level === "bad" ? "告警" : "无数据";
    head.appendChild(el("span", "metric-tag " + level, tagText));
    card.appendChild(head);

    var line = el("div", "metric-value");
    line.appendChild(el("b", "", value == null ? "—" : fmtNum(value)));
    if (meta.unit) line.appendChild(el("small", "", meta.unit));
    card.appendChild(line);

    var bar = el("div", "metric-bar");
    var zone = el("i", "zone");
    zone.style.left = goodPct(meta, 0) + "%";
    zone.style.width = Math.max(2, goodPct(meta, 1) - goodPct(meta, 0)) + "%";
    bar.appendChild(zone);
    var pct = pctOf(meta, value);
    if (pct != null) {
      var cursor = el("i", "cursor " + level);
      cursor.style.left = pct + "%";
      bar.appendChild(cursor);
    }
    card.appendChild(bar);

    card.appendChild(el("div", "metric-foot",
      "适宜 " + fmtNum(meta.good[0]) + " ~ " + fmtNum(meta.good[1]) + (meta.unit ? " " + meta.unit : "")
      + (ts ? " · " + shortTime(ts, true) : "")));

    card.addEventListener("click", function () {
      state.farmMetric = meta.key;
      renderFarm();
      fetchHistory();
    });
    return card;
  }

  function renderFarm() {
    var statusBox = $("farmStatus");
    statusBox.innerHTML = "";
    var nodes = state.farm.nodes || [];
    var reading = currentReading();

    if (!nodes.length) {
      var empty = el("div", "farm-empty");
      empty.appendChild(el("b", "", "尚未检测到农场节点"));
      empty.appendChild(el("p", "",
        "开发板上电后调用 POST /api/farm/nodes 注册，或点击右侧「生成演示数据」预览监测面板。"));
      statusBox.appendChild(empty);
    } else {
      nodes.forEach(function (node) {
        var card = el("button", "node-card" + (state.farmNode === node.id ? " on" : ""));
        card.type = "button";
        var iconWrap = el("span", "node-icon");
        iconWrap.setAttribute("data-icon", "sprout");
        card.appendChild(iconWrap);
        var info = el("div", "node-info");
        info.appendChild(el("b", "", node.name || node.id));
        info.appendChild(el("span", "",
          [node.model, node.location, node.ip].filter(Boolean).join(" · ") || "型号未填写"));
        card.appendChild(info);
        var metaBox = el("div", "node-meta");
        metaBox.appendChild(el("i", "dot " + (isNodeOnline(node) ? "on" : "off")));
        metaBox.appendChild(el("span", "", node.lastSeen ? shortTime(node.lastSeen) : "未上报"));
        card.appendChild(metaBox);
        card.addEventListener("click", function () {
          state.farmNode = node.id;
          renderFarm();
          fetchHistory();
        });
        statusBox.appendChild(card);
      });
    }

    var metricsBox = $("farmMetrics");
    metricsBox.innerHTML = "";

    var health = soilHealth(reading ? reading.data : null);
    var healthCard = el("div", "metric health");
    var hHead = el("div", "metric-head");
    var hIcon = el("span", "metric-icon");
    hIcon.setAttribute("data-icon", "leaf");
    hHead.appendChild(hIcon);
    hHead.appendChild(el("span", "metric-label", "土壤健康指数"));
    hHead.appendChild(el("span", "metric-tag " + (health ? health.level : ""),
      health ? health.label : "无数据"));
    healthCard.appendChild(hHead);
    var hValue = el("div", "metric-value");
    hValue.appendChild(el("b", "", health ? String(health.score) : "—"));
    hValue.appendChild(el("small", "", "/100"));
    healthCard.appendChild(hValue);
    healthCard.appendChild(el("div", "metric-foot",
      health ? "由土壤湿度 / 温度 / EC / pH 综合计算（已接入 " + health.count + " 项）"
             : "等待开发板上报土壤指标"));
    metricsBox.appendChild(healthCard);

    (state.farm.metrics || []).forEach(function (meta) {
      metricsBox.appendChild(metricCard(meta, reading ? reading.data : null, reading ? reading.ts : ""));
    });

    fillIcons(statusBox);
    fillIcons(metricsBox);
    renderFarmChart();
    renderFarmLog();
  }

  function renderFarmChart() {
    var box = $("farmChart");
    box.innerHTML = "";
    var meta = metricMeta(state.farmMetric) || (state.farm.metrics || [])[0];
    if (!meta) return;
    var values = (state.farmHistory || []).map(function (row) {
      return row && row.data ? row.data[meta.key] : null;
    }).filter(function (v) { return v != null; });

    var head = el("div", "chart-head");
    head.appendChild(el("b", "", meta.label + " 趋势"));
    head.appendChild(el("small", "", values.length ? values.length + " 个采样点" : "暂无数据"));
    box.appendChild(head);

    if (values.length < 2) {
      box.appendChild(el("p", "chart-empty", "等待开发板上报更多数据，或点击右侧「生成演示数据」"));
      return;
    }

    var w = 300, h = 90;
    var min = Math.min.apply(null, values);
    var max = Math.max.apply(null, values);
    if (max - min < 0.0001) { max = min + 1; }
    var points = values.map(function (v, i) {
      var x = (i / (values.length - 1)) * w;
      var y = h - ((v - min) / (max - min)) * (h - 14) - 7;
      return x.toFixed(1) + "," + y.toFixed(1);
    }).join(" ");

    var svg = el("div", "chart-svg");
    svg.innerHTML = '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="none">'
      + '<polyline class="spark-area" points="0,' + h + ' ' + points + ' ' + w + ',' + h + '"></polyline>'
      + '<polyline class="spark-line" points="' + points + '"></polyline></svg>';
    box.appendChild(svg);

    var foot = el("div", "chart-foot");
    foot.appendChild(el("span", "", "最低 " + fmtNum(min) + (meta.unit ? " " + meta.unit : "")));
    foot.appendChild(el("span", "", "最新 " + fmtNum(values[values.length - 1]) + (meta.unit ? " " + meta.unit : "")));
    foot.appendChild(el("span", "", "最高 " + fmtNum(max) + (meta.unit ? " " + meta.unit : "")));
    box.appendChild(foot);
  }

  function actionLabel(action) {
    var preset = (state.farm.presets || []).filter(function (p) { return p.action === action; })[0];
    return preset ? preset.label : action;
  }

  var STATUS_TEXT = { pending: "待下发", sent: "已下发", done: "已完成", failed: "失败" };

  function renderFarmLog() {
    var box = $("farmLog");
    box.innerHTML = "";
    var rows = state.farm.queue || [];
    if (!rows.length) {
      box.appendChild(el("div", "log-empty", "暂无指令记录，可在右侧下发一条指令"));
      return;
    }
    rows.forEach(function (c) {
      var row = el("div", "log-row");
      row.appendChild(el("span", "log-act", actionLabel(c.action)));
      row.appendChild(el("span", "log-node", c.node));
      row.appendChild(el("span", "log-state " + (c.status || "pending"),
        STATUS_TEXT[c.status] || c.status));
      row.appendChild(el("span", "log-time", shortTime(c.createdAt, true)));
      box.appendChild(row);
    });
  }

  function renderFarmPanel() {
    var nodeSel = $("fcNode");
    nodeSel.innerHTML = "";
    (state.farm.nodes || []).forEach(function (n) {
      nodeSel.appendChild(new Option((n.name || n.id) + (n.model ? " · " + n.model : ""), n.id));
    });
    if (!nodeSel.options.length) nodeSel.appendChild(new Option("（暂无节点）", ""));
    if (state.farmNode) nodeSel.value = state.farmNode;

    var actSel = $("fcAction");
    var keep = actSel.value || "read_sensors";
    actSel.innerHTML = "";
    (state.farm.presets || []).forEach(function (p) {
      actSel.appendChild(new Option(p.label + " · " + p.action, p.action));
    });
    actSel.value = keep;
    renderFarmParams();
  }

  function renderFarmParams() {
    var box = $("fcParams");
    box.innerHTML = "";
    var action = $("fcAction").value;
    var preset = (state.farm.presets || []).filter(function (p) { return p.action === action; })[0];
    var keys = preset ? Object.keys(preset.params || {}) : [];
    if (!keys.length) { box.hidden = true; return; }
    box.hidden = false;
    box.appendChild(el("label", "", "指令参数"));
    keys.forEach(function (key) {
      var def = preset.params[key];
      var row = el("div", "param-row");
      row.appendChild(el("span", "param-key", key));
      var input = document.createElement("input");
      input.id = "fp_" + key;
      input.className = "param-input";
      if (typeof def === "boolean") {
        input.type = "checkbox";
        input.checked = def;
      } else {
        input.type = "number";
        input.value = def;
      }
      row.appendChild(input);
      box.appendChild(row);
    });
  }

  function sendFarmCommand() {
    var node = $("fcNode").value;
    if (!node) { toast("请先注册 / 选择节点", "err"); return; }
    var action = $("fcAction").value;
    var preset = (state.farm.presets || []).filter(function (p) { return p.action === action; })[0];
    var payload = {};
    if (preset) {
      Object.keys(preset.params || {}).forEach(function (key) {
        var input = document.getElementById("fp_" + key);
        if (!input) return;
        payload[key] = input.type === "checkbox"
          ? input.checked
          : (input.value === "" ? preset.params[key] : Number(input.value));
      });
    }
    var extra = $("fcPayload").value.trim();
    if (extra) {
      try {
        var parsed = JSON.parse(extra);
        Object.keys(parsed).forEach(function (key) { payload[key] = parsed[key]; });
      } catch (err) { toast("附加参数不是合法 JSON", "err"); return; }
    }
    api("POST", "/api/farm/command", { node: node, action: action, payload: payload })
      .then(function () {
        toast("指令已下发：" + actionLabel(action) + " → " + node + "（等待开发板轮询）", "ok");
        $("fcPayload").value = "";
        return fetchFarm();
      })
      .catch(function (e) { toast("下发失败：" + e.message, "err"); });
  }

  $("fcNode").addEventListener("change", function () {
    state.farmNode = $("fcNode").value;
    renderFarm();
    fetchHistory();
  });
  $("fcAction").addEventListener("change", renderFarmParams);
  $("btnFarmSend").addEventListener("click", sendFarmCommand);
  $("btnFarmRefresh").addEventListener("click", function () {
    fetchFarm().then(function () { toast("农场数据已刷新", "ok"); });
  });
  $("btnFarmSim").addEventListener("click", function () {
    var node = $("fcNode").value || state.farmNode || "demo-node";
    api("POST", "/api/farm/simulate", { node: node }).then(function () {
      return fetchFarm();
    }).then(function () { toast("已生成一条演示数据", "ok"); })
      .catch(function (e) { toast("生成失败：" + e.message, "err"); });
  });
  $("btnNodeAdd").addEventListener("click", function () {
    var raw = $("fcNewNode").value.trim();
    if (!raw) { toast("请输入节点 ID", "err"); return; }
    api("POST", "/api/farm/nodes", { id: raw, name: raw, model: "未指定" }).then(function (res) {
      state.farmNode = res.node.id;
      $("fcNewNode").value = "";
      return fetchFarm();
    }).then(function () { toast("节点已注册：" + raw, "ok"); })
      .catch(function (e) { toast("注册失败：" + e.message, "err"); });
  });

  /* ---------------------------- API 文档 ---------------------------- */
  function copyText(text, tip) {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(text).then(
        function () { toast(tip || "已复制", "ok"); },
        function () { toast("复制失败", "err"); });
    } else {
      toast("当前浏览器不支持复制", "err");
    }
  }

  function baseUrl() {
    return state.apiBase || location.origin;
  }

  var SAMPLES = {
    esp32: { label: "ESP32 / Arduino", code: function (base, node) {
      return [
        '#include <WiFi.h>',
        '#include <HTTPClient.h>',
        '',
        'const char* SSID = "你的WiFi";',
        'const char* PASS = "你的密码";',
        'const char* BASE = "' + base + '";',
        'const char* NODE = "' + node + '";',
        '',
        'void post(const char* path, String body) {',
        '  HTTPClient http;',
        '  http.begin(String(BASE) + path);',
        '  http.addHeader("Content-Type", "application/json");',
        '  int code = http.POST(body);',
        '  Serial.printf("[HTTP] %s -> %d\\n", path, code);',
        '  if (code > 0) Serial.println(http.getString());',
        '  http.end();',
        '}',
        '',
        'void setup() {',
        '  Serial.begin(115200);',
        '  WiFi.begin(SSID, PASS);',
        '  while (WiFi.status() != WL_CONNECTED) delay(500);',
        '  post("/api/farm/nodes",',
        '       String("{\\"id\\":\\"") + NODE + "\\",\\"name\\":\\"大棚 1 号\\",\\"model\\":\\"ESP32-C3\\",\\"ip\\":\\""',
        '       + WiFi.localIP().toString() + "\\"}");',
        '}',
        '',
        'unsigned long lastSend = 0, lastPoll = 0;',
        'void loop() {',
        '  if (millis() - lastSend > 60000) {           // 每 60 秒上报',
        '    lastSend = millis();',
        '    float t = 26.4, h = 58.2, soil = 46.0;     // TODO: 换成真实传感器读数',
        '    post("/api/farm/telemetry",',
        '         String("{\\"node\\":\\"") + NODE + "\\",\\"data\\":{\\"airTemp\\":" + t',
        '         + ",\\"airHumidity\\":" + h + ",\\"soilMoisture\\":" + soil + "}}");',
        '  }',
        '  if (millis() - lastPoll > 5000) {            // 每 5 秒轮询指令',
        '    lastPoll = millis();',
        '    HTTPClient http;',
        '    http.begin(String(BASE) + "/api/farm/commands?node=" + NODE);',
        '    if (http.GET() == 200) {',
        '      String body = http.getString();          // 解析 data.commands 后执行',
        '      Serial.println(body);                    // 可用 ArduinoJson 解析',
        '      // 执行完成后回执：post("/api/farm/commands/<id>/ack", "{\\"ok\\":true}");',
        '    }',
        '    http.end();',
        '  }',
        '}'
      ].join("\n");
    } },
    micropython: { label: "MicroPython", code: function (base, node) {
      return [
        'import network, time, urequests as requests',
        '',
        'SSID, PASS = "你的WiFi", "你的密码"',
        'BASE = "' + base + '"',
        'NODE = "' + node + '"',
        '',
        'def post(path, payload):',
        '    r = requests.post(BASE + path, json=payload)',
        '    print(path, r.status_code, r.text)',
        '    r.close()',
        '',
        'wlan = network.WLAN(network.STA_IF)',
        'wlan.active(True)',
        'wlan.connect(SSID, PASS)',
        'while not wlan.isconnected():',
        '    time.sleep(0.5)',
        '',
        'post("/api/farm/nodes", {',
        '    "id": NODE, "name": "大棚 1 号", "model": "Pico W", "ip": wlan.ifconfig()[0]',
        '})',
        '',
        'while True:',
        '    post("/api/farm/telemetry", {"node": NODE, "data": {',
        '        "airTemp": 26.4, "airHumidity": 58.2, "soilMoisture": 46.0,',
        '        "soilTemp": 21.5, "soilEc": 1.4, "soilPh": 6.6, "light": 18000, "co2": 640',
        '    }})',
        '    r = requests.get(BASE + "/api/farm/commands?node=" + NODE)',
        '    for cmd in r.json()["data"]["commands"]:',
        '        if cmd["status"] == "pending":',
        '            print("执行指令:", cmd["action"], cmd["payload"])',
        '            post("/api/farm/commands/%s/ack" % cmd["id"], {"ok": True, "result": {}})',
        '    r.close()',
        '    time.sleep(60)'
      ].join("\n");
    } },
    python: { label: "Python / 树莓派", code: function (base, node) {
      return [
        'import time, requests',
        '',
        'BASE = "' + base + '"',
        'NODE = "' + node + '"',
        '',
        'requests.post(BASE + "/api/farm/nodes", json={',
        '    "id": NODE, "name": "大棚 1 号", "model": "Raspberry Pi", "location": "东棚"',
        '})',
        '',
        'while True:',
        '    requests.post(BASE + "/api/farm/telemetry", json={"node": NODE, "data": {',
        '        "airTemp": 26.4, "airHumidity": 58.2, "soilMoisture": 46.0,',
        '        "soilTemp": 21.5, "soilEc": 1.4, "soilPh": 6.6, "light": 18000, "co2": 640',
        '    }})',
        '    cmds = requests.get(BASE + "/api/farm/commands", params={"node": NODE}).json()',
        '    for cmd in cmds["data"]["commands"]:',
        '        if cmd["status"] == "pending":',
        '            print("执行:", cmd["action"], cmd["payload"])',
        '            requests.post(BASE + "/api/farm/commands/%s/ack" % cmd["id"],',
        '                          json={"ok": True, "result": {}})',
        '    time.sleep(60)'
      ].join("\n");
    } },
    curl: { label: "cURL / 调试", code: function (base, node) {
      return [
        '# 1. 注册节点',
        'curl -X POST "' + base + '/api/farm/nodes" -H "Content-Type: application/json" \\',
        '  -d \'{"id":"' + node + '","name":"大棚 1 号","model":"ESP32-C3","ip":"192.168.1.66"}\'',
        '',
        '# 2. 上报传感器数据',
        'curl -X POST "' + base + '/api/farm/telemetry" -H "Content-Type: application/json" \\',
        '  -d \'{"node":"' + node + '","data":{"airTemp":26.4,"airHumidity":58.2,',
        '        "soilMoisture":46,"soilTemp":21.5,"soilEc":1.4,"soilPh":6.6,',
        '        "light":18000,"co2":640}}\'',
        '',
        '# 3. 轮询待执行指令',
        'curl "' + base + '/api/farm/commands?node=' + node + '"',
        '',
        '# 4. 指令回执',
        'curl -X POST "' + base + '/api/farm/commands/<指令ID>/ack" \\',
        '  -H "Content-Type: application/json" -d \'{"ok":true,"result":{}}\'',
        '',
        '# 5. 查看全部接口 / 农场总览',
        'curl "' + base + '/api/docs"',
        'curl "' + base + '/api/farm/state"'
      ].join("\n");
    } }
  };

  function fetchDocs() {
    return api("GET", "/api/docs").then(function (res) {
      state.docs = res.docs || [];
      state.apiBase = res.base || location.origin;
      if (state.view === "api") render();
    }).catch(function (e) { toast("读取接口文档失败：" + e.message, "err"); });
  }

  function renderApiPanel() {
    var sel = $("apiGroupSel");
    var keep = state.apiGroup;
    sel.innerHTML = "";
    sel.appendChild(new Option("全部分组", "all"));
    (state.docs || []).forEach(function (g) { sel.appendChild(new Option(g.group, g.group)); });
    sel.value = keep;
    $("apiBase").value = baseUrl();
  }

  function paramTable(params) {
    var wrap = el("div", "api-params");
    params.forEach(function (p) {
      var row = el("div", "api-param");
      row.appendChild(el("code", "p-name", p.name));
      row.appendChild(el("span", "p-type", p.type || "string"));
      row.appendChild(el("span", "p-req" + (p.required ? " on" : ""), p.required ? "必填" : "可选"));
      row.appendChild(el("span", "p-desc", p.desc || ""));
      wrap.appendChild(row);
    });
    return wrap;
  }

  function codeBlock(text) {
    var pre = el("pre", "code-block mini-code");
    pre.appendChild(el("code", "", text));
    return pre;
  }

  function apiItem(item, group) {
    var node = el("div", "api-item" + (group.board ? " open" : ""));
    var head = el("button", "api-item-head");
    head.type = "button";
    head.appendChild(el("span", "api-method " + String(item.method).toLowerCase(), item.method));
    var path = el("code", "api-path", item.path);
    head.appendChild(path);
    head.appendChild(el("span", "api-desc", item.desc || ""));
    var caret = el("span", "api-caret");
    caret.innerHTML = svgHTML("chevron");
    head.appendChild(caret);
    head.addEventListener("click", function () { node.classList.toggle("open"); });
    node.appendChild(head);

    var body = el("div", "api-item-body");
    if (item.params && item.params.length) {
      body.appendChild(el("label", "", "参数"));
      body.appendChild(paramTable(item.params));
    }
    if (item.body) {
      body.appendChild(el("label", "", "请求体示例"));
      body.appendChild(codeBlock(JSON.stringify(item.body, null, 2)));
    }
    var curl = "curl -X " + item.method + ' "' + baseUrl() + item.path + '"'
      + (item.method === "GET" ? "" : ' -H "Content-Type: application/json"'
        + (item.body ? " -d '" + JSON.stringify(item.body) + "'" : ""));
    body.appendChild(el("label", "", "调用示例"));
    body.appendChild(codeBlock(curl));
    var actions = el("div", "row gap");
    var copyBtn = el("button", "mini", "复制 curl");
    copyBtn.type = "button";
    copyBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      copyText(curl);
    });
    actions.appendChild(copyBtn);
    if (item.body) {
      var copyBody = el("button", "mini", "复制请求体");
      copyBody.type = "button";
      copyBody.addEventListener("click", function (e) {
        e.stopPropagation();
        copyText(JSON.stringify(item.body, null, 2));
      });
      actions.appendChild(copyBody);
    }
    body.appendChild(actions);
    node.appendChild(body);
    return node;
  }

  function renderApiList() {
    var box = $("apiList");
    box.innerHTML = "";
    var keyword = state.apiQuery.trim().toLowerCase();
    var groups = (state.docs || []).filter(function (g) {
      return state.apiGroup === "all" || state.apiGroup === g.group;
    });
    groups.forEach(function (group) {
      var items = group.items.filter(function (it) {
        if (!keyword) return true;
        return (it.method + " " + it.path + " " + (it.desc || "")).toLowerCase().indexOf(keyword) >= 0;
      });
      if (!items.length) return;
      var block = el("div", "api-group");
      var head = el("div", "api-group-head");
      head.appendChild(el("h4", "", group.group));
      head.appendChild(el("span", "api-count", items.length + " 个接口"));
      if (group.board) head.appendChild(el("span", "api-flag", "开发板对接"));
      block.appendChild(head);
      items.forEach(function (item) { block.appendChild(apiItem(item, group)); });
      box.appendChild(block);
    });
    if (!box.children.length) box.appendChild(el("div", "empty", "没有匹配的接口"));
  }

  function renderSample() {
    var tabs = $("sampleTabs");
    tabs.innerHTML = "";
    Object.keys(SAMPLES).forEach(function (key) {
      var btn = el("button", "mini" + (state.apiSample === key ? " on" : ""), SAMPLES[key].label);
      btn.type = "button";
      btn.addEventListener("click", function () {
        state.apiSample = key;
        renderSample();
      });
      tabs.appendChild(btn);
    });
    var sample = SAMPLES[state.apiSample] || SAMPLES.esp32;
    $("sampleCode").textContent = sample.code(baseUrl(), state.farmNode || "node-a1");
  }

  function renderApi() {
    renderApiPanel();
    renderApiList();
    renderSample();
  }

  function renderApiTools() {
    var box = $("headTools");
    box.innerHTML = "";
    if (state.view === "api") {
      var expand = el("button", "mini", "全部展开");
      expand.type = "button";
      expand.addEventListener("click", function () {
        document.querySelectorAll(".api-item").forEach(function (n) { n.classList.add("open"); });
      });
      var collapse = el("button", "mini", "全部收起");
      collapse.type = "button";
      collapse.addEventListener("click", function () {
        document.querySelectorAll(".api-item").forEach(function (n) { n.classList.remove("open"); });
      });
      box.appendChild(expand);
      box.appendChild(collapse);
    } else if (state.view === "farm") {
      var note = el("span", "head-note", "数据每 10 秒自动刷新");
      box.appendChild(note);
    }
    if (state.view === "home") {
      // 「刷新状态」：点一下就对所有设备做一次连通测试（握手成功 = 在线）
      var btn = el("button", "mini");
      btn.type = "button";
      btn.id = "btnRefreshStatus";
      btn.title = "对每台设备做一次连通测试：握手成功即在线";
      btn.appendChild(iconSpan("refresh", "mini-icon"));
      btn.appendChild(el("span", "mini-label", "刷新状态"));
      btn.addEventListener("click", function () { refreshStatus(true); });
      box.appendChild(btn);
      if (!state.settings.probeEnabled) {
        btn.disabled = true;
        btn.title = "请先在「设置 → 在线状态探测」中开启";
        box.appendChild(el("span", "head-note", "在线探测未开启"));
      }
    }
  }

  $("apiGroupSel").addEventListener("change", function () {
    state.apiGroup = $("apiGroupSel").value;
    renderApiList();
  });
  $("apiSearch").addEventListener("input", function () {
    state.apiQuery = $("apiSearch").value;
    renderApiList();
  });
  $("btnCopyDoc").addEventListener("click", function () {
    var lines = ["# 山屿智控 · 接口清单", "Base URL: " + baseUrl(), ""];
    (state.docs || []).forEach(function (g) {
      lines.push("## " + g.group);
      g.items.forEach(function (it) {
        lines.push(it.method + " " + it.path + "  —  " + (it.desc || ""));
      });
      lines.push("");
    });
    copyText(lines.join("\n"), "接口清单已复制");
  });
  $("btnCopySample").addEventListener("click", function () {
    copyText($("sampleCode").textContent, "示例代码已复制");
  });
  $("btnCopyBase2").addEventListener("click", function () {
    copyText(baseUrl(), "Base URL 已复制");
  });
  $("btnCopyTelemetry").addEventListener("click", function () {
    copyText(JSON.stringify({
      node: state.farmNode || "node-a1",
      data: { airTemp: 26.4, airHumidity: 58.2, soilMoisture: 46, soilTemp: 21.5,
              soilEc: 1.4, soilPh: 6.6, light: 18000, co2: 640 }
    }, null, 2), "上报示例已复制");
  });
  $("btnFetchDocs").addEventListener("click", function () {
    fetchDocs().then(function () { toast("接口清单已刷新", "ok"); });
  });

  /* ---------------------------- 发送广播 ---------------------------- */
  function markTile(id, cls) {
    var tile = document.querySelector('.tile[data-id="' + id + '"]');
    if (!tile) return;
    tile.classList.remove("busy", "sent");
    void tile.offsetWidth;
    tile.classList.add(cls);
    setTimeout(function () { tile.classList.remove(cls); }, 2400);
  }

  function quickWake(d, tile) {
    tile.classList.remove("busy", "sent");
    void tile.offsetWidth;
    tile.classList.add("busy");
    api("POST", "/api/devices/" + d.id + "/wake", {}).then(function (res) {
      tile.classList.add("sent");
      toast("已向 " + res.broadcast + ":" + res.port + " 广播「" + d.name + "」（"
        + res.sent + " 包 / " + res.bytes + " 字节）", "ok");
      refreshStatusSoon(5000);
    }).catch(function (e) { toast("唤醒失败：" + e.message, "err"); });
  }

  /* ---------------------------- 远程关机（SSH） ---------------------------- */
  function osLabel(id) {
    var list = state.osPresets || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === id) return list[i].label;
    }
    return id || "未设置";
  }

  function fetchOsPresets() {
    return api("GET", "/api/shutdown/os").then(function (res) {
      state.osPresets = res.presets || [];
      // 预设是异步回来的，拿到后刷新一次，避免按钮上显示的是分类 ID 而不是中文名
      if (state.view === "home") renderCmdPanel();
    }).catch(function () { state.osPresets = []; });
  }

  function shutdownDevice(d) {
    if (!d) return;
    if (!d.host) { toast("请先在按钮里填写「检测主机」（目标机 IP）", "err"); return; }
    if (!d.sshUser) { toast("请先在按钮里配置 SSH 用户名与密码", "err"); return; }
    confirmBox("远程关机",
      "将向「" + d.name + "」发送 SSH 关机指令：" + d.sshUser + "@" + d.host + ":" + (d.sshPort || 22)
      + "（" + osLabel(d.osType) + "）").then(function (ok) {
      if (!ok) return;
      var tile = document.querySelector('.tile[data-id="' + d.id + '"]');
      api("POST", "/api/devices/" + d.id + "/shutdown", {}).then(function (res) {
        if (res.ok) {
          toast("关机指令已下发：" + d.name + "（" + res.osLabel + "，认证方式 " + res.auth + "）", "ok");
          state.online[d.id] = false;
          state.onlineMethod[d.id] = "";
          state.onlinePort[d.id] = 0;
          if (state.view === "home") { renderTiles(); renderHero(); }
          setTimeout(refreshStatus, 15000);
          if (tile) {
            tile.classList.add("sent");
            setTimeout(function () { tile.classList.remove("sent"); }, 2400);
          }
        } else {
          toast("关机失败（退出码 " + res.code + "）：" + (res.hint || res.stderr || "未知错误"), "err");
        }
      }).catch(function (e) { toast("关机请求失败：" + e.message, "err"); });
    });
  }

  $("btnShutdownSel").addEventListener("click", function () {
    var d = selectedDevice();
    if (!d) { toast("请先选择一个按钮", "err"); return; }
    shutdownDevice(d);
  });

  function sendBroadcast() {
    var target = $("cmdTarget").value;
    var mode = $("cmdMode").value;
    var broadcast = $("cmdBroadcast").value.trim() || "255.255.255.255";
    var port = parseInt($("cmdPort").value, 10) || 9;
    var repeat = parseInt($("cmdRepeat").value, 10) || 1;
    var payload = $("cmdPayload").value.trim();
    var d = selectedDevice();

    var run = function () {
      if (target !== "all" && target !== "" && target.indexOf("room:") === 0) {
        var room = target.slice(5);
        return api("POST", "/api/wake/room", { room: room }).then(function (res) {
          var ok = res.results.filter(function (r) { return r.ok; }).length;
          toast("分组「" + room + "」已唤醒 " + ok + "/" + res.results.length + " 台设备", "ok");
          refreshStatusSoon(5000);
        });
      }
      if (target === "all") {
        return api("POST", "/api/wake/all", {}).then(function (res) {
          var ok = res.results.filter(function (r) { return r.ok; }).length;
          toast("已唤醒 " + ok + "/" + res.results.length + " 台设备", "ok");
          refreshStatusSoon(5000);
        });
      }
      // 指定设备
      var id = target.slice(4);
      var device = deviceById(id);
      if (!device) { toast("目标设备不存在", "err"); return Promise.resolve(); }
      var req = (mode === "raw")
        ? api("POST", "/api/wake", {
          mode: "raw", payload: payload, broadcast: broadcast, port: port, repeat: repeat
        })
        : api("POST", "/api/devices/" + id + "/wake", {
          broadcast: broadcast, port: port, repeat: repeat
        });
      markTile(id, "busy");
      return req.then(function (res) {
        markTile(id, "sent");
        toast("已向 " + res.broadcast + ":" + res.port + " 广播「" + (device.name) + "」（"
          + res.sent + " 包 / " + res.bytes + " 字节）", "ok");
        refreshStatusSoon(5000);
      });
    };

    var go = function () {
      Promise.resolve(run()).catch(function (e) { toast("发送失败：" + e.message, "err"); });
    };

    if (mode === "raw" && (target === "all" || target.indexOf("room:") === 0)) {
      if (!payload) { toast("自定义指令不能为空", "err"); return; }
      api("POST", "/api/wake", { mode: "raw", payload: payload, broadcast: broadcast, port: port, repeat: repeat })
        .then(function (res) {
          toast("已向 " + res.broadcast + ":" + res.port + " 发送自定义指令（" + res.bytes + " 字节）", "ok");
        }).catch(function (e) { toast("发送失败：" + e.message, "err"); });
      return;
    }
    if (mode === "raw" && d === null) { toast("请选择目标设备", "err"); return; }

    if (state.settings.confirmBeforeWake) {
      confirmBox("确认发送", "确定要发送这条广播指令吗？").then(function (ok) { if (ok) go(); });
    } else {
      go();
    }
  }

  $("btnSend").addEventListener("click", sendBroadcast);
  $("cmdTarget").addEventListener("change", function () {
    var value = $("cmdTarget").value;
    if (value.indexOf("dev:") === 0) {
      state.selectedId = value.slice(4);
      renderTiles();
      renderCmdPanel();
    } else {
      state.selectedId = null;
      renderTiles();
      renderCmdPanel();
    }
  });
  $("cmdMode").addEventListener("change", function () {
    $("cmdRawBox").hidden = $("cmdMode").value !== "raw";
  });

  /* ---------------------------- 增删改 ---------------------------- */
  function duplicateDevice(d) {
    var copy = JSON.parse(JSON.stringify(d));
    delete copy.id;
    copy.name = d.name + " 副本";
    api("POST", "/api/devices", copy).then(function (res) {
      state.devices.push(res.device);
      state.selectedId = res.device.id;
      render();
      toast("已复制按钮", "ok");
    }).catch(function (e) { toast(e.message, "err"); });
  }

  function removeDevice(d) {
    confirmBox("删除按钮", "确定删除「" + d.name + "」吗？该操作不可撤销。").then(function (ok) {
      if (!ok) return;
      api("DELETE", "/api/devices/" + d.id).then(function () {
        state.devices = state.devices.filter(function (x) { return x.id !== d.id; });
        if (state.selectedId === d.id) state.selectedId = state.devices.length ? state.devices[0].id : null;
        render();
        toast("已删除", "ok");
      }).catch(function (e) { toast(e.message, "err"); });
    });
  }

  function moveDevice(d, delta) {
    var ids = state.devices.map(function (x) { return x.id; });
    var idx = ids.indexOf(d.id);
    var target = idx + delta;
    if (target < 0 || target >= ids.length) return;
    ids.splice(target, 0, ids.splice(idx, 1)[0]);
    api("PUT", "/api/devices/order", { ids: ids }).then(function (res) {
      state.devices = res.devices;
      render();
    }).catch(function (e) { toast(e.message, "err"); });
  }

  $("btnEditSel").addEventListener("click", function () {
    var d = selectedDevice();
    if (d) openEditor(d);
  });
  $("btnDupSel").addEventListener("click", function () {
    var d = selectedDevice();
    if (d) duplicateDevice(d);
  });
  $("btnDelSel").addEventListener("click", function () {
    var d = selectedDevice();
    if (d) removeDevice(d);
  });

  /* ---------------------------- 编辑弹窗 ---------------------------- */
  function buildPickers() {
    var grid = $("fIconGrid");
    grid.innerHTML = "";
    ICON_KEYS.forEach(function (key) {
      var btn = el("button");
      btn.type = "button";
      btn.title = key;
      btn.innerHTML = svgHTML(key);
      btn.addEventListener("click", function () {
        draft.icon = key;
        grid.querySelectorAll("button").forEach(function (x) { x.classList.remove("on"); });
        btn.classList.add("on");
      });
      grid.appendChild(btn);
    });

    var cgrid = $("fColorGrid");
    cgrid.innerHTML = "";
    COLORS.forEach(function (color) {
      var btn = el("button");
      btn.type = "button";
      btn.style.background = color;
      btn.addEventListener("click", function () {
        draft.color = color;
        cgrid.querySelectorAll("button").forEach(function (x) { x.classList.remove("on"); });
        btn.classList.add("on");
      });
      cgrid.appendChild(btn);
    });
  }

  function syncPickers() {
    var icons = $("fIconGrid").querySelectorAll("button");
    var matched = false;
    Array.prototype.forEach.call(icons, function (btn) {
      var on = btn.title === draft.icon;
      btn.classList.toggle("on", on);
      if (on) matched = true;
    });
    if (!matched && icons.length) icons[0].classList.add("on");
    $("fColorGrid").querySelectorAll("button").forEach(function (btn) {
      btn.classList.toggle("on", rgbEqual(btn.style.background, draft.color));
    });
  }

  function rgbEqual(a, b) {
    if (!a || !b) return false;
    var norm = function (v) {
      var m = String(v).match(/\d+/g);
      if (!m) return String(v).toLowerCase();
      return "#" + m.slice(0, 3).map(function (n) {
        return ("0" + parseInt(n, 10).toString(16)).slice(-2);
      }).join("");
    };
    return norm(a) === norm(b);
  }

  function setMode(mode) {
    draft.mode = mode;
    $("fMode").querySelectorAll("button").forEach(function (b) {
      b.classList.toggle("on", b.dataset.mode === mode);
    });
    $("wolBlock").hidden = mode !== "wol";
    $("rawBlock").hidden = mode !== "raw";
  }

  function buildOsSelect() {
    var sel = $("fOsType");
    var keep = sel.value;
    sel.innerHTML = "";
    (state.osPresets || []).forEach(function (p) {
      sel.appendChild(new Option(p.label, p.id));
    });
    if (!sel.options.length) sel.appendChild(new Option("Linux（sudo）", "linux_sudo"));
    if (keep) sel.value = keep;
  }

  function currentOsPreset() {
    var id = $("fOsType").value;
    var list = state.osPresets || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === id) return list[i];
    }
    return null;
  }

  function applyOsPreset(force) {
    var preset = currentOsPreset();
    $("fOsNote").textContent = preset ? (preset.note || "") : "";
    if (preset && (force || !$("fSshCommand").value.trim())) {
      $("fSshCommand").value = preset.command || "";
    }
  }

  function fillForm(d) {
    $("fName").value = d.name || "";
    $("fRoom").value = d.room || "默认";
    $("fMac").value = d.mac || "";
    $("fSecureOn").value = d.secureon || "";
    $("fPayload").value = d.payload || "";
    $("fBroadcast").value = d.broadcast || "";
    $("fPort").value = d.port || 9;
    $("fRepeat").value = d.repeat || 1;
    $("fHost").value = d.host || "";
    $("fProbePort").value = d.probePort || 0;
    $("fProbeMode").value = d.probeMode || "auto";
    $("fNote").value = d.note || "";
    buildOsSelect();
    $("fOsType").value = d.osType || "linux_sudo";
    $("fSshPort").value = d.sshPort || 22;
    $("fSshUser").value = d.sshUser || "";
    $("fSshPassword").value = d.sshPassword || "";
    $("fSshCommand").value = d.sshCommand || "";
    applyOsPreset(false);
    setMode(d.mode || "wol");
    syncPickers();
  }

  function readForm() {
    draft.name = $("fName").value.trim();
    draft.room = $("fRoom").value.trim() || "默认";
    draft.mode = draft.mode || "wol";
    draft.mac = $("fMac").value.trim();
    draft.secureon = $("fSecureOn").value.trim();
    draft.payload = $("fPayload").value.trim();
    draft.broadcast = $("fBroadcast").value.trim() || "255.255.255.255";
    draft.port = parseInt($("fPort").value, 10) || 9;
    draft.repeat = parseInt($("fRepeat").value, 10) || 1;
    draft.host = $("fHost").value.trim();
    draft.probePort = parseInt($("fProbePort").value, 10) || 0;
    draft.probeMode = $("fProbeMode").value || "auto";
    draft.osType = $("fOsType").value || "linux_sudo";
    draft.sshPort = parseInt($("fSshPort").value, 10) || 22;
    draft.sshUser = $("fSshUser").value.trim();
    draft.sshPassword = $("fSshPassword").value;
    draft.sshCommand = $("fSshCommand").value.trim();
    draft.note = $("fNote").value.trim();
    return draft;
  }

  function openEditor(d) {
    draft = d ? JSON.parse(JSON.stringify(d)) : {
      name: "", icon: "monitor", color: COLORS[0], room: state.room !== "all" ? state.room : "默认",
      mode: "wol", mac: "", broadcast: state.settings.defaultBroadcast || "255.255.255.255",
      port: state.settings.defaultPort || 9, repeat: state.settings.defaultRepeat || 1,
      secureon: "", payload: "", host: "", probePort: 0, probeMode: "auto",
      osType: "linux_sudo", sshPort: 22, sshUser: "", sshPassword: "", sshCommand: "",
      note: ""
    };
    if (!(state.osPresets || []).length) fetchOsPresets();
    var roomList = $("roomList");
    roomList.innerHTML = "";
    allRooms().forEach(function (room) { roomList.appendChild(new Option(room, room)); });
    buildPickers();
    fillForm(draft);
    $("editorTitle").textContent = d ? "编辑按钮" : "新增按钮";
    $("editorModal").hidden = false;
  }

  $("fMode").querySelectorAll("button").forEach(function (b) {
    b.addEventListener("click", function () { setMode(b.dataset.mode); });
  });

  $("fOsType").addEventListener("change", function () { applyOsPreset(true); });
  $("btnResetCmd").addEventListener("click", function () {
    $("fSshCommand").value = "";
    applyOsPreset(true);
  });

  $("btnGenHex").addEventListener("click", function () {
    var mac = normalizeMac($("fMac").value);
    if (!mac) { toast("请先填写正确的 MAC 地址", "err"); return; }
    var hex = ("ff".repeat(6) + mac.replace(/:/g, "").repeat(16)).toUpperCase();
    var secure = $("fSecureOn").value.trim();
    if (secure) hex += secure.replace(/[^0-9a-fA-F]/g, "").toUpperCase();
    $("fPayload").value = hex.replace(/(.{2})(?=.)/g, "$1 ");
    toast("已生成魔术包，可在此基础上自定义", "ok");
  });

  $("btnCopyHex").addEventListener("click", function () {
    var value = $("fPayload").value;
    if (!value) { toast("内容为空", "err"); return; }
    if (navigator.clipboard) {
      navigator.clipboard.writeText(value).then(function () { toast("已复制", "ok"); },
        function () { toast("复制失败", "err"); });
    } else { toast("当前浏览器不支持复制", "err"); }
  });

  $("btnPickBc").addEventListener("click", function () {
    api("GET", "/api/network").then(function (res) {
      var list = $("bcList");
      list.innerHTML = "";
      if (!res.interfaces.length) { toast("未发现可用网卡", "err"); return; }
      res.interfaces.forEach(function (it) {
        var item = el("div", "bc-item");
        item.appendChild(el("span", "", it.broadcast || it.address));
        item.appendChild(el("small", "", it.name + " · " + it.address));
        item.addEventListener("click", function () {
          $("fBroadcast").value = it.broadcast || it.address;
          list.hidden = true;
        });
        list.appendChild(item);
      });
      list.hidden = false;
    }).catch(function (e) { toast(e.message, "err"); });
  });

  function normalizeMac(value) {
    var hex = String(value || "").replace(/[^0-9a-fA-F]/g, "").toLowerCase();
    if (hex.length !== 12) return "";
    return hex.match(/.{2}/g).join(":");
  }

  $("btnTest").addEventListener("click", function () {
    var data = readForm();
    api("POST", "/api/wake", {
      mode: data.mode, mac: data.mac, secureon: data.secureon, payload: data.payload,
      broadcast: data.broadcast, port: data.port, repeat: data.repeat
    }).then(function (res) {
      toast("试发成功：" + res.broadcast + ":" + res.port + "，" + res.bytes + " 字节 × " + res.sent, "ok");
    }).catch(function (e) { toast("试发失败：" + e.message, "err"); });
  });

  $("btnSave").addEventListener("click", function () {
    var data = readForm();
    if (!data.name) { toast("请填写按钮名称", "err"); return; }
    if (data.mode === "wol" && !normalizeMac(data.mac)) { toast("MAC 地址格式不正确", "err"); return; }
    if (data.mode === "raw") {
      var hex = data.payload.replace(/[^0-9a-fA-F]/g, "");
      if (!hex || hex.length % 2 !== 0) { toast("自定义指令的十六进制长度不合法", "err"); return; }
    }
    var req = draft.id
      ? api("PUT", "/api/devices/" + draft.id, data).then(function (res) {
        state.devices = state.devices.map(function (x) { return x.id === draft.id ? res.device : x; });
        state.selectedId = res.device.id;
        return res.device;
      })
      : api("POST", "/api/devices", data).then(function (res) {
        state.devices.push(res.device);
        state.selectedId = res.device.id;
        return res.device;
      });
    req.then(function () {
      $("editorModal").hidden = true;
      render();
      refreshStatus();
      toast("已保存", "ok");
    }).catch(function (e) { toast("保存失败：" + e.message, "err"); });
  });

  /* ---------------------------- 设置 ---------------------------- */
  function syncSwitch(row) {
    if (!row) return;
    var input = row.querySelector("input");
    var on = !!(input && input.checked);
    row.classList.toggle("is-on", on);
    row.classList.toggle("is-off", !on);
    var text = row.querySelector(".switch-state");
    if (text) text.textContent = on ? "已开启" : "已关闭";
  }

  function syncSwitches() {
    syncSwitch($("rowProbe"));
    syncSwitch($("rowConfirm"));
  }

  ["sProbe", "sConfirm"].forEach(function (id) {
    $(id).addEventListener("change", syncSwitches);
  });

  /* ---- 分组管理（改名 / 删除 / 拖拽排序） ---- */
  var roomsDraft = [];
  var roomsDragFrom = -1;

  function roomsDraftFromState() {
    return allRooms().map(function (name) { return { name: name, origin: name }; });
  }

  function roomDeviceCount(name) {
    return state.devices.filter(function (d) { return (d.room || "默认") === name; }).length;
  }

  function renderRoomsEditor() {
    var box = $("sRooms");
    box.innerHTML = "";
    if (!roomsDraft.length) {
      box.appendChild(el("p", "hint", "暂无分组：可在下方新增，或在按钮编辑里填写分组"));
      return;
    }
    roomsDraft.forEach(function (item, index) {
      var row = el("div", "room-row");
      row.style.setProperty("--i", index);

      var handle = el("span", "room-handle");
      handle.innerHTML = svgHTML("more");
      handle.title = "按住拖拽调整顺序";
      handle.addEventListener("mousedown", function () { row.dataset.ready = "1"; });
      handle.addEventListener("mouseup", function () { delete row.dataset.ready; });
      row.appendChild(handle);

      var input = el("input", "room-name");
      input.type = "text";
      input.maxLength = 24;
      input.value = item.name;
      input.placeholder = "分组名称";
      input.spellcheck = false;
      input.addEventListener("input", function () { item.name = input.value; });
      row.appendChild(input);

      row.appendChild(el("span", "room-count", roomDeviceCount(item.name) + " 个"));

      var del = el("button", "room-del");
      del.type = "button";
      del.innerHTML = svgHTML("close");
      del.title = "删除分组";
      del.addEventListener("click", function () {
        roomsDraft.splice(index, 1);
        renderRoomsEditor();
      });
      row.appendChild(del);

      row.draggable = true;
      row.addEventListener("dragstart", function (e) {
        if (row.dataset.ready !== "1") { e.preventDefault(); return; }
        roomsDragFrom = index;
        row.classList.add("dragging");
        if (e.dataTransfer) {
          e.dataTransfer.effectAllowed = "move";
          try { e.dataTransfer.setData("text/plain", item.name); } catch (err) { /* ignore */ }
        }
      });
      row.addEventListener("dragend", function () {
        roomsDragFrom = -1;
        delete row.dataset.ready;
        renderRoomsEditor();
      });
      row.addEventListener("dragover", function (e) {
        if (roomsDragFrom < 0 || roomsDragFrom === index) return;
        e.preventDefault();
        row.classList.add("drag-over");
      });
      row.addEventListener("dragleave", function () { row.classList.remove("drag-over"); });
      row.addEventListener("drop", function (e) {
        if (roomsDragFrom < 0 || roomsDragFrom === index) return;
        e.preventDefault();
        var rect = row.getBoundingClientRect();
        var after = (e.clientY - rect.top) > rect.height / 2;
        var to = index + (after ? 1 : 0);
        var moved = roomsDraft.splice(roomsDragFrom, 1)[0];
        if (roomsDragFrom < to) to -= 1;
        roomsDraft.splice(to, 0, moved);
        roomsDragFrom = -1;
        renderRoomsEditor();
      });

      box.appendChild(row);
    });
  }

  $("btnAddRoom").addEventListener("click", function () {
    var name = ($("sNewRoom").value || "").trim().slice(0, 24);
    if (!name) { toast("请先填写分组名称", "err"); return; }
    var exist = roomsDraft.some(function (item) {
      return String(item.name || "").trim() === name;
    }) || roomsDraftFromState().some(function (item) { return item.origin === name; });
    if (exist) { toast("该分组已存在", "err"); return; }
    roomsDraft.push({ name: name, origin: "" });
    $("sNewRoom").value = "";
    renderRoomsEditor();
    toast("已添加分组，点「保存」生效", "ok");
  });
  $("sNewRoom").addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); $("btnAddRoom").click(); }
  });

  function openSettings() {
    var s = state.settings;
    $("sTheme").querySelectorAll("button").forEach(function (b) {
      b.classList.toggle("on", b.dataset.theme === (s.theme || "auto"));
    });
    $("sBroadcast").value = s.defaultBroadcast || "";
    $("sPort").value = s.defaultPort || 9;
    $("sRepeat").value = s.defaultRepeat || 1;
    $("sColumns").value = String(s.columns || 0);
    $("sProbe").checked = !!s.probeEnabled;
    $("sConfirm").checked = !!s.confirmBeforeWake;
    syncSwitches();
    roomsDraft = roomsDraftFromState();
    $("sNewRoom").value = "";
    renderRoomsEditor();
    $("sHostHint").textContent = location.host || "";
    refreshAuthState().then(function (data) {
      $("sAuthUser").value = data.username || "";
      $("sAuthOld").value = "";
      $("sAuthNew").value = "";
      $("sAuthNew2").value = "";
      $("sDeviceToken").value = data.deviceToken || "";
    });
    $("settingsModal").hidden = false;
  }
  $("railSettings").addEventListener("click", openSettings);

  // ---- 账号与安全 ----
  $("btnSaveAccount").addEventListener("click", function () {
    var username = $("sAuthUser").value.trim();
    var oldPass = $("sAuthOld").value;
    var newPass = $("sAuthNew").value;
    var newPass2 = $("sAuthNew2").value;
    if (newPass && newPass !== newPass2) { toast("两次输入的新密码不一致", "err"); return; }
    if (newPass && newPass.length < 8) { toast("新密码至少需要 8 位", "err"); return; }
    if (!username && !newPass) { toast("没有需要保存的修改", "err"); return; }
    if (!oldPass) { toast("请输入当前密码以验证身份", "err"); return; }
    api("PUT", "/api/auth/account", {
      username: username, oldPassword: oldPass, newPassword: newPass
    }).then(function (res) {
      authState.username = res.username || username;
      $("sAuthUser").value = authState.username;
      $("sAuthOld").value = "";
      $("sAuthNew").value = "";
      $("sAuthNew2").value = "";
      toast(newPass ? "账号信息已更新，其它设备需要重新登录" : "账号信息已更新", "ok");
    }).catch(function (e) { toast(e.message, "err"); });
  });

  $("btnCopyToken").addEventListener("click", function () {
    var node = $("sDeviceToken");
    node.select();
    var done = false;
    try {
      done = document.execCommand("copy");
    } catch (e) { done = false; }
    if (!done && navigator.clipboard) {
      navigator.clipboard.writeText(node.value).then(function () {
        toast("设备令牌已复制", "ok");
      }, function () { toast("复制失败，请手动选中复制", "err"); });
      return;
    }
    toast(done ? "设备令牌已复制" : "复制失败，请手动选中复制", done ? "ok" : "err");
  });

  $("btnGenToken").addEventListener("click", function () {
    confirmBox("重新生成设备令牌", "生成后旧令牌立即失效，已烧录的开发板需要同步更新。确定继续吗？")
      .then(function (ok) {
        if (!ok) return;
        api("POST", "/api/auth/token", {}).then(function (res) {
          authState.deviceToken = res.deviceToken || "";
          $("sDeviceToken").value = authState.deviceToken;
          toast("设备令牌已重新生成", "ok");
        }).catch(function (e) { toast(e.message, "err"); });
      });
  });

  $("btnLogout").addEventListener("click", function () {
    confirmBox("退出登录", "退出后需要重新输入账号密码才能操作，确定退出吗？").then(function (ok) {
      if (ok) doLogout();
    });
  });
  $("railLogout").addEventListener("click", function () {
    confirmBox("退出登录", "退出后需要重新输入账号密码才能操作，确定退出吗？").then(function (ok) {
      if (ok) doLogout();
    });
  });

  // ---- 登录 / 初始化表单 ----
  $("loginForm").addEventListener("submit", submitLogin);
  $("setupForm").addEventListener("submit", submitSetup);
  [$("loginUser"), $("loginPass")].forEach(function (node) {
    node.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") { ev.preventDefault(); submitLogin(); }
    });
  });
  [$("setupUser"), $("setupPass"), $("setupPass2")].forEach(function (node) {
    node.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") { ev.preventDefault(); submitSetup(); }
    });
  });

  $("sTheme").querySelectorAll("button").forEach(function (b) {
    b.addEventListener("click", function () {
      $("sTheme").querySelectorAll("button").forEach(function (x) { x.classList.remove("on"); });
      b.classList.add("on");
    });
  });

  $("btnSaveSettings").addEventListener("click", function () {
    var themeBtn = $("sTheme").querySelector("button.on");
    var patch = {
      theme: themeBtn ? themeBtn.dataset.theme : "auto",
      defaultBroadcast: $("sBroadcast").value.trim() || "255.255.255.255",
      defaultPort: parseInt($("sPort").value, 10) || 9,
      defaultRepeat: parseInt($("sRepeat").value, 10) || 1,
      columns: parseInt($("sColumns").value, 10) || 0,
      probeEnabled: $("sProbe").checked,
      confirmBeforeWake: $("sConfirm").checked
    };
    var roomOrder = [];
    var renames = {};
    roomsDraft.forEach(function (item) {
      var name = String(item.name || "").trim().slice(0, 24);
      if (!name) return;
      if (item.origin && item.origin !== name) renames[item.origin] = name;
      if (roomOrder.indexOf(name) < 0) roomOrder.push(name);
    });
    var deleted = roomsDraftFromState().map(function (item) { return item.origin; })
      .filter(function (origin) {
        return !roomsDraft.some(function (item) { return item.origin === origin; });
      });

    api("POST", "/api/rooms", { order: roomOrder, renames: renames, deleted: deleted })
      .then(function (res) {
        state.devices = res.state.devices;
        state.settings = res.state.settings;
        return api("PUT", "/api/settings", patch);
      })
      .then(function (res) {
        state.settings = res.settings;
        applyTheme();
        render();
        $("settingsModal").hidden = true;
        toast("设置已保存", "ok");
      })
      .catch(function (e) { toast("保存失败：" + e.message, "err"); });
  });

  $("btnExport").addEventListener("click", function () {
    fetch("/api/export").then(function (r) { return r.json(); }).then(function (data) {
      var blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "shanyu-collection.json";
      a.click();
      URL.revokeObjectURL(a.href);
      toast("已导出", "ok");
    });
  });

  $("btnImport").addEventListener("click", function () { $("importFile").click(); });
  $("importFile").addEventListener("change", function (e) {
    var file = e.target.files && e.target.files[0];
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var data = JSON.parse(reader.result);
        confirmBox("导入配置", "导入将覆盖当前全部按钮配置，是否继续？").then(function (ok) {
          if (!ok) return;
          api("POST", "/api/import", { mode: "replace", data: data }).then(function (res) {
            state.devices = res.state.devices;
            state.settings = res.state.settings;
            state.selectedId = state.devices.length ? state.devices[0].id : null;
            applyTheme();
            render();
            toast("导入成功", "ok");
          }).catch(function (err) { toast("导入失败：" + err.message, "err"); });
        });
      } catch (err) { toast("文件不是合法的 JSON", "err"); }
    };
    reader.readAsText(file);
    e.target.value = "";
  });

  $("btnReset").addEventListener("click", function () {
    confirmBox("恢复默认", "将清空全部按钮并恢复默认设置，是否继续？").then(function (ok) {
      if (!ok) return;
      api("POST", "/api/reset", {}).then(function (res) {
        state.devices = res.state.devices;
        state.settings = res.state.settings;
        state.selectedId = state.devices.length ? state.devices[0].id : null;
        applyTheme();
        render();
        toast("已恢复默认", "ok");
      }).catch(function (e) { toast(e.message, "err"); });
    });
  });

  /* ---------------------------- 在线状态 ---------------------------- */
  var statusTimer = null;
  var statusBusy = false;
  var STATUS_TIMEOUT = 30000;   // 探测请求再慢也得有个头，免得界面一直「检测中」

  // 给 Promise 加超时：超时后照样把晚到的结果补上（只是不再干等）
  function withTimeout(promise, ms, label) {
    return new Promise(function (resolve, reject) {
      var done = false;
      var timer = setTimeout(function () {
        if (done) return;
        done = true;
        reject(new Error((label || "请求") + "超时（" + Math.round(ms / 1000) + " 秒）"));
      }, ms);
      promise.then(function (value) {
        if (done) return;
        done = true;
        clearTimeout(timer);
        resolve(value);
      }, function (err) {
        if (done) return;
        done = true;
        clearTimeout(timer);
        reject(err);
      });
    });
  }

  function refreshStatusSoon(delay) {
    clearTimeout(statusTimer);
    statusTimer = setTimeout(function () { refreshStatus(); }, delay || 0);
  }

  // merge=true 时只更新返回的设备（单台测试用），避免把其它设备的状态清掉
  function applyStatus(res, merge) {
    var status = res.status || {};
    var methods = res.methods || {};
    var ports = res.ports || {};
    var notes = res.notes || {};
    if (merge) {
      Object.keys(status).forEach(function (id) { state.online[id] = status[id]; });
      Object.keys(methods).forEach(function (id) { state.onlineMethod[id] = methods[id]; });
      Object.keys(ports).forEach(function (id) { state.onlinePort[id] = ports[id]; });
      Object.keys(notes).forEach(function (id) { state.onlineNote[id] = notes[id]; });
    } else {
      state.online = status;
      state.onlineMethod = methods;
      state.onlinePort = ports;
      state.onlineNote = notes;
    }
    if (res && res.at) state.statusAt = res.at;
    state.statusLoaded = true;
    state.statusError = "";
    if (state.view === "home") {
      renderTiles();
      renderHero();
    }
  }


  function setStatusBusy(on) {
    statusBusy = !!on;
    var btn = $("btnRefreshStatus");
    if (!btn) return;
    btn.disabled = !!on;
    if (on) btn.classList.add("busy"); else btn.classList.remove("busy");
    var label = btn.querySelector(".mini-label");
    if (label) label.textContent = on ? "测试中…" : "刷新状态";
  }

  // 把每台设备的测试结果拼成一句人话，点「刷新状态」后弹出来
  function statusReport(res) {
    var details = res.details || {};
    var lines = [];
    var total = 0;
    var online = 0;
    (state.devices || []).forEach(function (d) {
      if (!d.host) return;
      total++;
      var info = details[d.id] || {};
      if (info.online) {
        online++;
        lines.push("✔ " + d.name + "：" + (info.note || "在线"));
        return;
      }
      var steps = info.steps || [];
      var failed = steps.filter(function (s) { return !s.ok && s.note && !s.skip; });
      if (!failed.length) failed = steps.filter(function (s) { return !s.ok && s.note; });
      var why = failed.length ? failed[failed.length - 1] : {};
      lines.push("✘ " + d.name + "：" + (info.note || why.note || "未确认在线"));
    });
    if (!total) lines.push("还没有按钮填写「检测主机」，先在按钮里填上 IP");
    lines.unshift("连通测试完成　在线 " + online + "/" + total
      + (res && res.at ? "　" + res.at : ""));
    return lines.join("\n");
  }

  function refreshStatus(force) {
    if (!state.settings.probeEnabled) {
      state.statusLoaded = true;
      if (force) toast("请先在「设置 → 在线状态探测」中开启，再刷新状态", "err");
      return Promise.resolve();
    }
    if (statusBusy) return Promise.resolve();
    if (!force) {   // 自动轮询：只读，不打扰
      return withTimeout(api("GET", "/api/status"), STATUS_TIMEOUT, "在线状态探测")
        .then(function (res) {
          applyStatus(res);
        }).catch(function (e) {
          // 失败也要留痕：否则状态会一直停在「检测中」，什么线索都没有
          state.statusLoaded = true;
          state.statusError = (e && e.message) || "未知错误";
          state.online = {};
          state.onlineMethod = {};
          state.onlinePort = {};
          state.onlineNote = {};
          if (state.view === "home") {
            renderTiles();
            renderHero();
          }
          if (!state.statusWarned) {
            state.statusWarned = true;
            toast("在线状态探测失败：" + state.statusError, "err long");
          }
        });
    }
    setStatusBusy(true);
    var count = (state.devices || []).filter(function (d) { return d.host; }).length;
    toast("正在对 " + count + " 台设备做连通测试…（每台最多十几秒）", "long");
    return withTimeout(api("POST", "/api/status/refresh", {}), STATUS_TIMEOUT + 15000, "连通测试")
      .then(function (res) {
        applyStatus(res);
        toast(statusReport(res), "ok long");
      }).catch(function (e) {
        toast("连通测试失败：" + ((e && e.message) || "未知错误"), "err long");
      }).then(function () { setStatusBusy(false); });
  }

  // 单台设备：磁贴菜单里的「检测在线状态」
  function refreshDeviceStatus(d) {
    if (!d.host) { toast("该按钮没有填写「检测主机」", "err"); return; }
    var tile = document.querySelector('.tile[data-id="' + d.id + '"]');
    if (tile) tile.classList.add("checking");
    withTimeout(api("POST", "/api/status/refresh", { id: d.id }), STATUS_TIMEOUT + 15000, "连通测试")
      .then(function (res) {
        applyStatus(res, true);
        var info = (res.details || {})[d.id] || {};
        var head = info.online ? "✔ " + d.name + " 在线" : "✘ " + d.name + " 离线";
        toast(head + "\n" + (info.note || "未确认在线"), info.online ? "ok long" : "err long");
      }).catch(function (e) {
        toast("连通测试失败：" + ((e && e.message) || "未知错误"), "err long");
      }).then(function () {
        if (tile) tile.classList.remove("checking");
      });
  }

  function isPhoneLayout() {
    return !!(window.matchMedia && window.matchMedia("(max-width: 900px)").matches);
  }

  function refreshCurrent() {
    if (state.view === "farm") {
      fetchFarm().then(function () { toast("农场数据已刷新", "ok"); });
    } else if (state.view === "api") {
      fetchDocs().then(function () { toast("接口清单已刷新", "ok"); });
    } else {
      refreshStatus(true);   // 刷新 = 完整连通测试
    }
  }
  $("railRefresh").addEventListener("click", refreshCurrent);
  $("abRefresh").addEventListener("click", refreshCurrent);
  $("abMore").addEventListener("click", openSettings);
  $("abSearch").addEventListener("click", function () { $("btnSearch").click(); });

  /* ---------------------------- 导航 / 搜索 ---------------------------- */
  function navTo(btn) {
    if (btn.dataset.view === "home") {
      state.scope = btn.dataset.scope || "all";
      if (state.scope === "online") state.room = "all";
      setView("home");
    } else {
      setView(btn.dataset.view);
    }
    // 手机上切换页面要回到顶部（不然停在上一页的滚动位置）
    if (isPhoneLayout()) {
      try { window.scrollTo(0, 0); } catch (e) { /* 忽略 */ }
    }
  }
  // 桌面用左侧 rail，手机用底部标签栏，两者共用 data-view / data-scope
  document.querySelectorAll(".rail-btn[data-view], .tab-btn").forEach(function (btn) {
    btn.addEventListener("click", function () { navTo(btn); });
  });

  $("btnSearch").addEventListener("click", function () {
    var row = $("searchRow");
    row.hidden = !row.hidden;
    if (!row.hidden) $("searchInput").focus();
  });
  $("searchInput").addEventListener("input", function () {
    state.query = $("searchInput").value;
    renderTiles();
    renderHero();
  });
  $("btnClearSearch").addEventListener("click", function () {
    $("searchInput").value = "";
    state.query = "";
    renderTiles();
    renderHero();
  });

  /* ---------------------------- 全局事件 ---------------------------- */
  document.querySelectorAll(".modal").forEach(function (modal) {
    modal.addEventListener("click", function (e) {
      // 用 closest 而不是 e.target.hasAttribute：
      // 关闭按钮内部还有图标 span / svg，点中图标时 e.target 是 svg，直接判断会失效
      var target = e.target;
      var closer = target && target.closest ? target.closest("[data-close]") : null;
      if (closer) {
        modal.hidden = true;
      }
    });
  });
  // 显式绑定一次兜底，保证任何点击路径都能关闭
  document.querySelectorAll(".modal [data-close]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var modal = btn.closest(".modal");
      if (modal) modal.hidden = true;
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".pop-menu") && !e.target.closest(".tile-more")) {
      document.querySelectorAll(".pop-menu").forEach(function (m) { m.remove(); });
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal").forEach(function (m) { m.hidden = true; });
      document.querySelectorAll(".pop-menu").forEach(function (m) { m.remove(); });
    }
  });

  /* ---------------------------- 启动 ---------------------------- */
  var timersReady = false;

  function ensureTimers() {
    if (timersReady) return;
    timersReady = true;
    setInterval(refreshStatus, 30000);
    setInterval(function () {
      if (state.view === "farm") fetchFarm();
    }, 10000);
  }

  function loadState() {
    var saved = null;
    try { saved = localStorage.getItem("shanyu.theme"); } catch (e) { /* ignore */ }
    return api("GET", "/api/state").then(function (res) {
      state.app = res.app || {};
      state.settings = res.settings || {};
      state.devices = res.devices || [];
      if (saved && (!state.settings.theme || state.settings.theme === "auto")) state.settings.theme = saved;

      // 恢复上次所在的面板 / 分组 / 选中项
      var savedView = loadViewState();
      if (savedView) {
        if (["home", "farm", "api", "docs"].indexOf(savedView.view) >= 0) state.view = savedView.view;
        if (["all", "rooms", "online"].indexOf(savedView.scope) >= 0) state.scope = savedView.scope;
        if (savedView.room) state.room = savedView.room;
        if (savedView.farmNode) state.farmNode = savedView.farmNode;
        if (savedView.farmMetric) state.farmMetric = savedView.farmMetric;
        if (savedView.docId) state.docId = savedView.docId;
        if (state.room !== "all" && roomsOf().indexOf(state.room) < 0) state.room = "all";
      }
      state.selectedId = (savedView && savedView.selectedId && deviceById(savedView.selectedId))
        ? savedView.selectedId
        : (state.devices.length ? state.devices[0].id : null);

      applyTheme();
      render();
      refreshStatus();
      // 预取农场、接口文档与关机指令预设，切换视图 / 打开弹窗时无需等待
      fetchFarm();
      fetchDocs();
      fetchOsPresets();
      ensureTimers();
    });
  }

  // ---- 在线检测连通性测试 ----
  var PROBE_LABEL = { resolve: "名称解析", tcp: "端口 TCP", arp: "局域网 ARP",
    ndp: "局域网 NDP", mac: "MAC 核对", ping: "ICMP ping", host: "参数", result: "结论" };

  $("btnTestProbe").addEventListener("click", function () {
    var host = $("fHost").value.trim();
    var out = $("probeResult");
    if (!host) { out.textContent = "请先填写检测主机"; return; }
    var manualPort = parseInt($("fProbePort").value, 10) || 0;
    var sshPort = parseInt($("fSshPort").value, 10) || 22;
    out.textContent = "正在检测…";
    // 不传 ports，让服务端按「手填端口 → SSH 端口 → 兜底端口」自己组候选，
    // 这样这里看到的结果和磁贴上自动探测的结果完全一致。
    api("POST", "/api/probe", {
      host: host,
      port: manualPort,
      sshPort: sshPort,
      mac: $("fMac").value.trim(),
      deep: true,
      mode: $("fProbeMode").value || "auto"
    }).then(function (res) {
      var lines = ["结果：" + (res.online
        ? "在线（" + String(res.method || "").toUpperCase()
          + (res.port ? " " + res.port : "") + "，目标 IP " + (res.ip || "-") + "）"
        : "离线")];
      (res.steps || []).forEach(function (step) {
        lines.push("· " + (PROBE_LABEL[step.step] || step.step)
          + (step.port ? " " + step.port : "") + "："
          + (step.ok ? "通过" : "未通过") + (step.note ? "（" + step.note + "）" : ""));
      });
      if (!res.icmpUsable) {
        lines.push("· 提示：本机 ICMP 不可用（缺少 ping 或 RAW 权限），已跳过 ping，不影响 ARP / TCP 判定");
      }
      if (!res.netlinkUsable) {
        lines.push("· 提示：此环境不支持 netlink，IPv4 邻居状态降级为读 /proc/net/arp，IPv6 NDP 不可用");
      }
      out.textContent = lines.join("\n");
    }).catch(function (e) { out.textContent = "检测失败：" + e.message; });
  });

  function bootApp() {
    loadState().catch(function (e) {
      toast("加载失败：" + e.message, "err");
      applyTheme();
      render();
    });
  }

  function ensureAccess() {
    return refreshAuthState().then(function (data) {
      if (!data.required || data.me) return null;   // 已登录，或服务端没有开启鉴权
      showGate();
      return new Promise(function (resolve) { gateWaiter = resolve; });
    });
  }

  function boot() {
    fillIcons(document);
    ensureAccess().then(bootApp, bootApp);
  }

  boot();
})();
