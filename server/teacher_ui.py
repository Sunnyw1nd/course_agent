from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["teacher-ui"])

HTML = r"""<!doctype html>
<html lang="zh">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Lecture Agent · Teacher Console</title>
  <style>
    :root{
      --bg: #0b1020;
      --panel: rgba(255,255,255,.06);
      --panel2: rgba(255,255,255,.08);
      --stroke: rgba(255,255,255,.10);
      --text: rgba(255,255,255,.90);
      --muted: rgba(255,255,255,.62);
      --muted2: rgba(255,255,255,.45);
      --brand: #7c5cff;
      --ok: #21c55d;
      --warn: #f59e0b;
      --bad: #ef4444;
      --shadow: 0 20px 60px rgba(0,0,0,.45);
      --radius: 16px;
      --radius2: 12px;
      --mono: ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas, "Liberation Mono","Courier New",monospace;
    }
    *{ box-sizing:border-box; }
    body{
      margin:0; color:var(--text); background: radial-gradient(1200px 700px at 30% 10%, rgba(124,92,255,.25), transparent 60%),
              radial-gradient(1000px 600px at 80% 20%, rgba(34,211,238,.12), transparent 55%),
              radial-gradient(900px 600px at 50% 80%, rgba(236,72,153,.10), transparent 60%),
              var(--bg);
      font-family: system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial;
      min-height:100vh;
    }
    a{ color:inherit; }
    .wrap{ max-width:1200px; margin:0 auto; padding:28px 18px 40px; }
    .topbar{
      display:flex; align-items:flex-start; justify-content:space-between; gap:16px; flex-wrap:wrap;
      margin-bottom:18px;
    }
    .brand{
      display:flex; gap:12px; align-items:center;
    }
    .logo{
      width:42px; height:42px; border-radius:14px;
      background: linear-gradient(135deg, rgba(124,92,255,.95), rgba(34,211,238,.85));
      box-shadow: 0 10px 30px rgba(124,92,255,.25);
      position:relative;
    }
    .logo:after{
      content:""; position:absolute; inset:9px; border-radius:10px;
      background: rgba(0,0,0,.15);
      border:1px solid rgba(255,255,255,.20);
      backdrop-filter: blur(6px);
    }
    .title h1{ font-size:18px; margin:0; letter-spacing:.2px; }
    .title .sub{ color:var(--muted); font-size:12px; margin-top:4px; line-height:1.35; }
    .pill{
      display:inline-flex; align-items:center; gap:8px;
      padding:8px 10px; border-radius:999px;
      background: rgba(255,255,255,.06);
      border:1px solid rgba(255,255,255,.10);
      color:var(--muted);
      font-size:12px;
      box-shadow: 0 8px 22px rgba(0,0,0,.20);
    }
    .dot{ width:8px; height:8px; border-radius:999px; background: var(--muted2); }
    .dot.ok{ background: var(--ok); }
    .dot.bad{ background: var(--bad); }
    .dot.warn{ background: var(--warn); }

    .grid{
      display:grid; gap:14px;
      grid-template-columns: 1.05fr .95fr;
    }
    @media(max-width: 980px){ .grid{ grid-template-columns: 1fr; } }

    .card{
      background: linear-gradient(180deg, rgba(255,255,255,.07), rgba(255,255,255,.05));
      border:1px solid rgba(255,255,255,.10);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow:hidden;
    }
    .card .hd{
      padding:14px 14px 12px;
      display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;
      border-bottom: 1px solid rgba(255,255,255,.08);
      background: rgba(0,0,0,.12);
    }
    .card .hd h3{ margin:0; font-size:13px; letter-spacing:.2px; color:rgba(255,255,255,.88); }
    .card .hd .meta{ font-size:12px; color:var(--muted); }
    .card .bd{ padding:14px; }

    .row{ display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
    .spacer{ flex:1; }
    label{ color:var(--muted); font-size:12px; }
    input, select{
      background: rgba(255,255,255,.06);
      border: 1px solid rgba(255,255,255,.12);
      color: var(--text);
      padding: 9px 10px;
      border-radius: 12px;
      outline:none;
      min-height: 38px;
    }
    input::placeholder{ color: rgba(255,255,255,.35); }
    input:focus, select:focus{
      border-color: rgba(124,92,255,.55);
      box-shadow: 0 0 0 3px rgba(124,92,255,.20);
    }
    .btn{
      border:1px solid rgba(255,255,255,.12);
      background: rgba(255,255,255,.07);
      color: var(--text);
      padding: 9px 12px;
      border-radius: 12px;
      cursor:pointer;
      transition: transform .05s ease, background .2s ease, border-color .2s ease;
      font-size: 13px;
      min-height: 38px;
      display:inline-flex; align-items:center; gap:8px;
    }
    .btn:hover{ background: rgba(255,255,255,.10); border-color: rgba(255,255,255,.18); }
    .btn:active{ transform: translateY(1px); }
    .btn.primary{
      background: linear-gradient(135deg, rgba(124,92,255,.95), rgba(124,92,255,.65));
      border-color: rgba(124,92,255,.55);
    }
    .btn.primary:hover{ background: linear-gradient(135deg, rgba(124,92,255,1), rgba(124,92,255,.72)); }
    .btn.ghost{
      background: transparent;
      border-color: rgba(255,255,255,.14);
    }
    .btn.bad{
      background: rgba(239,68,68,.14);
      border-color: rgba(239,68,68,.30);
    }
    .btn.ok{
      background: rgba(33,197,93,.14);
      border-color: rgba(33,197,93,.30);
    }
    .hint{ color: var(--muted); font-size:12px; line-height:1.4; }
    .kbd{
      font-family: var(--mono);
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 8px;
      background: rgba(255,255,255,.08);
      border: 1px solid rgba(255,255,255,.10);
      color: rgba(255,255,255,.75);
    }

    .tabs{ display:flex; gap:8px; flex-wrap:wrap; }
    .tab{
      padding: 8px 10px;
      border-radius: 999px;
      border:1px solid rgba(255,255,255,.12);
      background: rgba(255,255,255,.06);
      cursor:pointer;
      font-size:12px;
      color: rgba(255,255,255,.78);
    }
    .tab.active{
      background: rgba(124,92,255,.18);
      border-color: rgba(124,92,255,.45);
      color: rgba(255,255,255,.92);
    }

    .table{
      width:100%;
      border-collapse: collapse;
      overflow:hidden;
      border-radius: 14px;
      border:1px solid rgba(255,255,255,.10);
      background: rgba(0,0,0,.12);
    }
    .table th, .table td{
      padding: 10px 10px;
      border-bottom:1px solid rgba(255,255,255,.07);
      font-size: 12px;
      vertical-align: top;
    }
    .table th{ color: rgba(255,255,255,.75); font-weight: 600; background: rgba(255,255,255,.04); }
    .table td{ color: rgba(255,255,255,.86); }
    .table tr:hover td{ background: rgba(255,255,255,.03); }
    .mono{ font-family: var(--mono); }

    .cards{
      display:grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }
    @media(max-width: 980px){ .cards{ grid-template-columns: 1fr; } }

    .cluster{
      border-radius: 16px;
      border:1px solid rgba(255,255,255,.10);
      background: rgba(0,0,0,.12);
      padding: 12px;
      position:relative;
      overflow:hidden;
    }
    .cluster:before{
      content:"";
      position:absolute; inset:-1px;
      background: radial-gradient(600px 260px at 10% 0%, rgba(124,92,255,.22), transparent 55%),
                  radial-gradient(520px 240px at 100% 10%, rgba(34,211,238,.14), transparent 60%);
      opacity:.7;
      pointer-events:none;
    }
    .cluster > *{ position:relative; }
    .cluster .t{
      display:flex; align-items:flex-start; justify-content:space-between; gap:10px;
      margin-bottom:8px;
    }
    .cluster .t .name{
      font-size: 13px; font-weight: 700; letter-spacing:.2px;
    }
    .badge{
      font-size:11px; color: rgba(255,255,255,.78);
      padding: 3px 8px; border-radius:999px;
      background: rgba(255,255,255,.07);
      border:1px solid rgba(255,255,255,.10);
      white-space:nowrap;
    }
    .badge.ok{ border-color: rgba(33,197,93,.30); background: rgba(33,197,93,.12); }
    .badge.warn{ border-color: rgba(245,158,11,.35); background: rgba(245,158,11,.12); }
    .badge.bad{ border-color: rgba(239,68,68,.35); background: rgba(239,68,68,.12); }
    .list{ margin:8px 0 0; padding-left: 18px; color: rgba(255,255,255,.82); }
    .list li{ margin:4px 0; }
    .chips{ display:flex; flex-wrap:wrap; gap:6px; margin-top:8px; }
    .chip{
      font-size:11px; color: rgba(255,255,255,.80);
      padding: 3px 8px; border-radius:999px;
      background: rgba(255,255,255,.06);
      border:1px solid rgba(255,255,255,.10);
    }

    .out{
      border-radius: 16px;
      border:1px solid rgba(255,255,255,.10);
      background: rgba(0,0,0,.20);
      padding: 12px;
      margin-top: 10px;
    }
    pre{
      margin:0;
      font-family: var(--mono);
      font-size: 11px;
      line-height: 1.5;
      color: rgba(220,227,255,.95);
      white-space: pre-wrap;
      word-break: break-word;
      max-height: 460px;
      overflow:auto;
    }

    /* Toast */
    .toast{
      position: fixed; right: 16px; top: 16px;
      display:flex; flex-direction:column; gap:10px;
      z-index: 2000;
    }
    .toast .item{
      min-width: 280px;
      max-width: 420px;
      border-radius: 14px;
      border: 1px solid rgba(255,255,255,.12);
      background: rgba(0,0,0,.55);
      backdrop-filter: blur(10px);
      box-shadow: 0 18px 50px rgba(0,0,0,.45);
      padding: 10px 12px;
      display:flex; gap:10px; align-items:flex-start;
      color: rgba(255,255,255,.88);
      animation: pop .18s ease-out;
    }
    @keyframes pop{ from{ transform: translateY(-6px); opacity:0 } to{ transform:none; opacity:1 } }
    .toast .item .i{ width:10px; height:10px; border-radius:999px; margin-top:4px; background: var(--muted2); }
    .toast .item.ok .i{ background: var(--ok); }
    .toast .item.bad .i{ background: var(--bad); }
    .toast .item.warn .i{ background: var(--warn); }
    .toast .item .msg{ font-size:12px; color: rgba(255,255,255,.82); line-height:1.35; }
    .toast .item .ttl{ font-size:12px; font-weight: 700; margin-bottom:2px; color: rgba(255,255,255,.92); }

    /* Modal */
    .modalMask{
      position: fixed; inset:0;
      background: rgba(0,0,0,.55);
      backdrop-filter: blur(6px);
      display:none;
      align-items:center; justify-content:center;
      z-index: 2500;
      padding: 18px;
    }
    .modal{
      width:min(860px, 100%);
      border-radius: 18px;
      border: 1px solid rgba(255,255,255,.12);
      background: rgba(15,20,40,.92);
      box-shadow: 0 28px 80px rgba(0,0,0,.55);
      overflow:hidden;
    }
    .modal .mh{
      padding: 12px 14px;
      display:flex; align-items:center; justify-content:space-between; gap:10px;
      border-bottom:1px solid rgba(255,255,255,.08);
      background: rgba(0,0,0,.14);
    }
    .modal .mh .t{ font-size: 13px; font-weight: 800; }
    .modal .mb{ padding: 12px 14px; }
    .modal .mb pre{ max-height: 360px; }
    .x{ cursor:pointer; padding: 7px 10px; border-radius: 12px; border:1px solid rgba(255,255,255,.12); background: rgba(255,255,255,.05); }
  </style>
</head>
<body>
<div class="wrap">

  <div class="topbar">
    <div class="brand">
      <div class="logo"></div>
      <div class="title">
        <h1>Lecture Agent · Teacher Console</h1>
        <div class="sub">
          轻量控制台（发布版入口） · 不依赖 Swagger · 仅需浏览器
        </div>
      </div>
    </div>
    <div class="pill">
      <span id="stDot" class="dot"></span>
      <span id="stText">未连接</span>
      <span class="kbd" id="stApiKey">api_key: ?</span>
      <span class="kbd" id="stHeader">header: X-API-Key</span>
    </div>
  </div>

  <div class="grid">

    <div class="card">
      <div class="hd">
        <h3>连接与凭据</h3>
        <div class="meta">Keys 存在 sessionStorage（仅当前标签页）</div>
      </div>
      <div class="bd">
        <div class="row">
          <div style="flex:1; min-width:260px">
            <label>Server URL</label><br/>
            <input id="serverUrl" style="width:100%" placeholder="https://127.0.0.1:8000" />
          </div>
          <button class="btn primary" onclick="saveServerUrl()">保存 URL</button>
          <button class="btn" onclick="checkHealth()">Healthz</button>
          <button class="btn ghost" onclick="openDocs()">Docs</button>
        </div>

        <div style="height:10px"></div>

        <div class="row">
          <div style="flex:1; min-width:260px">
            <label>API Key (X-API-Key)</label><br/>
            <input id="apiKey" style="width:100%" placeholder="LECTURE_AGENT_API_KEY" />
          </div>
          <div style="flex:1; min-width:260px">
            <label>Teacher Key (X-Teacher-Key)</label><br/>
            <input id="teacherKey" style="width:100%" placeholder="TEACHER_API_KEY" />
          </div>
          <button class="btn ok" onclick="saveKeys()">保存 Keys</button>
          <button class="btn bad" onclick="clearKeys()">清除</button>
        </div>

        <div style="margin-top:10px" class="hint">
          教师端接口需要 <span class="kbd">X-API-Key</span> + <span class="kbd">X-Teacher-Key</span> 同时存在，否则 401。<br/>
          若出现 503：通常是 MySQL 未配置或不可连接（请检查 <span class="kbd">MYSQL_PASSWORD</span> 等）。
        </div>
      </div>
    </div>

    <div class="card">
      <div class="hd">
        <h3>快速操作</h3>
        <div class="tabs">
          <div class="tab active" id="tabStudents" onclick="switchTab('students')">学生管理</div>
          <div class="tab" id="tabQuestions" onclick="switchTab('questions')">问题查询</div>
          <div class="tab" id="tabCluster" onclick="switchTab('cluster')">问题聚类</div>
        </div>
      </div>

      <div class="bd">
        <!-- Students -->
        <div id="panelStudents">
          <div class="row">
            <button class="btn primary" onclick="initStudents()">初始化 students 表</button>
            <span class="hint">首次部署建议先点一次。</span>
          </div>
          <div style="height:10px"></div>
          <div class="row">
            <input id="csvFile" type="file" accept=".csv" />
            <button class="btn" onclick="importCsv()">导入 CSV</button>
            <span class="hint">表头建议：student_no,display_name,password,is_active</span>
          </div>
        </div>

        <!-- Questions -->
        <div id="panelQuestions" style="display:none">
          <div class="row">
            <div>
              <label>limit</label><br/>
              <input id="qLimit" type="number" value="50" min="1" max="1000" style="width:90px"/>
            </div>
            <div>
              <label>mode</label><br/>
              <select id="qMode" style="width:120px">
                <option value="">(all)</option>
                <option value="qa">qa</option>
                <option value="practice">practice</option>
              </select>
            </div>
            <div>
              <label>student_no</label><br/>
              <input id="qStudentNo" style="width:140px" placeholder="可选"/>
            </div>
            <div class="spacer"></div>
            <button class="btn primary" onclick="loadQuestions()">拉取 questions</button>
            <button class="btn" onclick="downloadJson('questions.json')">下载 JSON</button>
          </div>

          <div style="height:12px"></div>
          <div id="questionsBox" class="hint">尚未加载。</div>
        </div>

        <!-- Cluster -->
        <div id="panelCluster" style="display:none">
          <div class="row">
            <div>
              <label>limit</label><br/>
              <input id="cLimit" type="number" value="200" min="10" max="2000" style="width:90px"/>
            </div>
            <div>
              <label>k</label><br/>
              <input id="cK" type="number" value="8" min="2" max="50" style="width:70px"/>
            </div>
            <div>
              <label>reps</label><br/>
              <input id="cReps" type="number" value="3" min="1" max="10" style="width:70px"/>
            </div>
            <div>
              <label>use_llm_label</label><br/>
              <select id="cLLM" style="width:110px">
                <option value="false">false</option>
                <option value="true">true</option>
              </select>
            </div>
            <div class="spacer"></div>
            <button class="btn primary" onclick="runCluster()">运行 cluster</button>
            <button class="btn" onclick="downloadJson('cluster.json')">下载 JSON</button>
          </div>

          <div style="height:12px"></div>
          <div id="clusterBox" class="hint">尚未运行。</div>
        </div>

      </div>
    </div>

  </div>

  <div class="card" style="margin-top:14px">
    <div class="hd">
      <h3>原始输出（调试用）</h3>
      <div class="meta">最近一次接口返回的 JSON</div>
    </div>
    <div class="bd">
      <div class="row">
        <button class="btn" onclick="downloadJson('output.json')">下载 output.json</button>
        <button class="btn ghost" onclick="openModal()">查看大图</button>
        <span class="hint">若你需要“产品级展示”，以上方表格/卡片为主。</span>
      </div>
      <div class="out" style="margin-top:10px">
        <pre id="out">{}</pre>
      </div>
    </div>
  </div>

</div>

<div class="toast" id="toast"></div>

<div class="modalMask" id="modalMask">
  <div class="modal">
    <div class="mh">
      <div class="t">JSON 预览</div>
      <div class="x" onclick="closeModal()">关闭</div>
    </div>
    <div class="mb">
      <pre id="modalPre"></pre>
    </div>
  </div>
</div>

<script>
  function $(id){ return document.getElementById(id); }
  
  let apiKeyHeaderName = "X-API-Key"; // will be updated by /healthz
  let lastJson = {};
  let lastType = "output"; // questions/cluster/output

  function show(obj, type="output"){
    lastJson = obj || {};
    lastType = type;
    $("out").textContent = JSON.stringify(lastJson, null, 2);
    $("modalPre").textContent = $("out").textContent;
  }

  function toast(kind, title, msg, ms=3200){
    const box = $("toast");
    const el = document.createElement("div");
    el.className = "item " + kind;
    el.innerHTML = `<div class="i"></div>
      <div>
        <div class="ttl">${escapeHtml(title)}</div>
        <div class="msg">${escapeHtml(msg)}</div>
      </div>`;
    box.appendChild(el);
    setTimeout(()=>{ el.style.opacity="0"; el.style.transform="translateY(-6px)"; }, ms);
    setTimeout(()=>{ try{ box.removeChild(el);}catch{} }, ms+220);
  }

  function escapeHtml(s){
    return String(s ?? "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  }

  function setStatus(dotClass, text, apiEnabled, header){
    const dot = $("stDot");
    dot.className = "dot " + dotClass;
    $("stText").textContent = text;
    $("stApiKey").textContent = "api_key: " + (apiEnabled ? "enabled" : "disabled");
    const h = header || "X-API-Key";
    apiKeyHeaderName = h; // <-- key change
    $("stHeader").textContent = "header: " + h;
  }

  function getServerUrl(){
    return sessionStorage.getItem("LA_SERVER_URL") || $("serverUrl").value.trim();
  }
  function saveServerUrl(){
    const url = $("serverUrl").value.trim();
    if(!url){ toast("bad", "缺少 Server URL", "请先填写 https://<host>:<port>"); return; }
    sessionStorage.setItem("LA_SERVER_URL", url);
    toast("ok", "已保存", "Server URL 已写入 sessionStorage");
  }
  function saveKeys(){
    sessionStorage.setItem("LA_API_KEY", $("apiKey").value.trim());
    sessionStorage.setItem("LA_TEACHER_KEY", $("teacherKey").value.trim());
    toast("ok", "Keys 已保存", "本标签页有效，刷新不丢；关闭标签页会清空。");
  }
  function clearKeys(){
    sessionStorage.removeItem("LA_API_KEY");
    sessionStorage.removeItem("LA_TEACHER_KEY");
    $("apiKey").value = "";
    $("teacherKey").value = "";
    toast("warn", "Keys 已清除", "你需要重新输入才能调用教师端接口。");
  }

  function headers(){
    const h = {};
    const api = sessionStorage.getItem("LA_API_KEY") || "";
    const t = sessionStorage.getItem("LA_TEACHER_KEY") || "";
    if(api) h[apiKeyHeaderName || "X-API-Key"] = api; // <-- key change
    if(t) h["X-Teacher-Key"] = t;
    return h;
  }

  async function reqJson(path, opts={}){
    const base = getServerUrl();
    if(!base){ toast("bad","缺少 Server URL","先填写并保存 Server URL"); throw new Error("missing server url"); }
    const url = base.replace(/\/+$/,"") + path;

    const h = Object.assign({}, headers(), opts.headers||{});
    const r = await fetch(url, Object.assign({}, opts, { headers: h }));
    let data = null;
    try { data = await r.json(); }
    catch { data = { ok:false, detail: await r.text() }; }

    if(!r.ok){
      const detail = data && (data.detail || JSON.stringify(data));
      if(r.status === 401){
        toast("bad","401 未授权","教师端需要同时携带 X-API-Key 与 X-Teacher-Key。");
        openModalWith({status:401, detail: detail});
      } else if(r.status === 503){
        toast("warn","503 服务不可用","常见原因：MySQL 未配置或不可连接。");
        openModalWith({status:503, detail: detail});
      } else {
        toast("bad","请求失败 "+r.status, String(detail).slice(0,160));
        openModalWith({status:r.status, detail: detail});
      }
      throw new Error("http " + r.status);
    }
    return data;
  }

  function openDocs(){
    const base = getServerUrl();
    if(!base){ toast("bad","缺少 Server URL","先保存 URL"); return; }
    window.open(base.replace(/\/+$/,"") + "/docs", "_blank");
  }

  async function checkHealth(){
    try{
      const base = getServerUrl();
      if(!base){ toast("bad","缺少 Server URL","先填写并保存 URL"); return; }
      const url = base.replace(/\/+$/,"") + "/healthz";
      const r = await fetch(url);
      const data = await r.json();
      show(data, "output");
      const en = !!data.api_key_enabled;
      setStatus("ok", "已连接", en, data.api_key_header || "X-API-Key");
      toast("ok","Healthz OK", "api_key=" + (en?"enabled":"disabled"));
    } catch(e){
      setStatus("bad","连接失败", false, "X-API-Key");
      toast("bad","Healthz 失败","检查 URL / HTTPS 证书 / 防火墙端口");
    }
  }

  async function initStudents(){
    toast("warn","执行中","初始化 students 表…", 1200);
    const data = await reqJson("/teacher/students/init", { method:"POST" });
    show(data, "output");
    toast("ok","完成","students 表初始化完成（或已存在）。");
  }

  async function importCsv(){
    const f = $("csvFile").files[0];
    if(!f){ toast("bad","缺少 CSV","请先选择 CSV 文件"); return; }

    const base = getServerUrl();
    const url = base.replace(/\/+$/,"") + "/teacher/students/import_csv";
    const form = new FormData();
    form.append("file", f);

    toast("warn","上传中","正在导入学生 CSV…", 1800);
    const h = headers(); // 上传文件不要手动设置 Content-Type
    const r = await fetch(url, { method:"POST", headers: h, body: form });
    const data = await r.json().catch(async ()=>({detail: await r.text()}));
    if(!r.ok){
      toast("bad","导入失败", (data.detail||JSON.stringify(data)).slice(0,160));
      openModalWith({status:r.status, detail: data.detail||data});
      return;
    }
    show(data, "output");
    toast("ok","导入成功","学生信息已写入数据库。");
  }

  function renderQuestions(items){
    if(!items || !items.length){
      $("questionsBox").innerHTML = "<div class='hint'>没有数据。请先让学生端提问，或检查 MySQL 写入。</div>";
      return;
    }
    const rows = items.map(it => {
      return `<tr>
        <td class="mono">${escapeHtml(it.id)}</td>
        <td class="mono">${escapeHtml(it.created_at || "")}</td>
        <td>${escapeHtml(it.mode || "")}</td>
        <td class="mono">${escapeHtml(it.student_no || "")}</td>
        <td>${escapeHtml(it.question || "")}</td>
      </tr>`;
    }).join("");

    $("questionsBox").innerHTML = `
      <table class="table">
        <thead>
          <tr>
            <th style="width:90px">id</th>
            <th style="width:170px">created_at</th>
            <th style="width:90px">mode</th>
            <th style="width:120px">student_no</th>
            <th>question</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
      <div class="hint" style="margin-top:8px">共 ${items.length} 条。时间为后端返回的 ISO 字符串。</div>
    `;
  }

  async function loadQuestions(){
    const limit = $("qLimit").value;
    const mode = $("qMode").value;
    const student_no = $("qStudentNo").value.trim();
    const qs = new URLSearchParams();
    qs.set("limit", limit);
    if(mode) qs.set("mode", mode);
    if(student_no) qs.set("student_no", student_no);

    toast("warn","加载中","正在拉取 questions…", 1200);
    const data = await reqJson("/teacher/questions?" + qs.toString());
    show(data, "questions");
    renderQuestions(data.items || []);
    toast("ok","完成", "已获取 " + ((data.items||[]).length) + " 条。");
  }

  function badgeForCluster(c){
    const src = c.llm_label_source || "none";
    const ok = (src === "cluster_key" || src === "main_key");
    const parseOk = !!c.llm_parse_ok;
    if(ok && parseOk) return `<span class="badge ok">LLM: ${escapeHtml(src)} · parse ok</span>`;
    if(ok && !parseOk) return `<span class="badge warn">LLM: ${escapeHtml(src)} · parse fail</span>`;
    return `<span class="badge">LLM: none</span>`;
  }

  function renderCluster(clusters){
    if(!clusters || !clusters.length){
      $("clusterBox").innerHTML = "<div class='hint'>没有聚类结果。可能数据不足（limit 太小或 k 太大）。</div>";
      return;
    }

    const html = clusters.map(c => {
      const reps = (c.representatives || []).map(r => `<li>${escapeHtml(r.question || "")}</li>`).join("");
      const kw = (c.keywords || []).map(x => `<span class="chip">${escapeHtml(x)}</span>`).join("");
      const mis = (c.misconceptions || []).map(x => `<li>${escapeHtml(x)}</li>`).join("");
      const sug = (c.suggestions || []).map(x => `<li>${escapeHtml(x)}</li>`).join("");

      return `
        <div class="cluster">
          <div class="t">
            <div>
              <div class="name">${escapeHtml(c.title || "Untitled")}</div>
              <div class="hint">cluster_id=${escapeHtml(c.cluster_id)} · size=${escapeHtml(c.size)}</div>
            </div>
            ${badgeForCluster(c)}
          </div>

          ${kw ? `<div class="chips">${kw}</div>` : ``}

          <div class="hint" style="margin-top:8px">代表问题</div>
          <ul class="list">${reps || "<li>(none)</li>"}</ul>

          ${(mis || sug) ? `
            <div class="hint" style="margin-top:8px">误区 / 建议</div>
            ${mis ? `<div class="hint">误区</div><ul class="list">${mis}</ul>` : ""}
            ${sug ? `<div class="hint">建议</div><ul class="list">${sug}</ul>` : ""}
          ` : ``}
        </div>
      `;
    }).join("");

    $("clusterBox").innerHTML = `<div class="cards">${html}</div>`;
  }

  async function runCluster(){
    const body = {
      limit: Number($("cLimit").value),
      k: Number($("cK").value),
      reps_per_cluster: Number($("cReps").value),
      use_llm_label: $("cLLM").value === "true"
    };

    toast("warn","运行中","正在聚类与生成摘要…", 1600);
    const data = await reqJson("/teacher/cluster", {
      method:"POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(body)
    });

    show(data, "cluster");
    renderCluster(data.clusters || []);
    toast("ok","完成","聚类完成（共 " + ((data.clusters||[]).length) + " 簇）。");
  }

  function downloadJson(name){
    const blob = new Blob([JSON.stringify(lastJson, null, 2)], {type: "application/json"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name || "output.json";
    a.click();
    URL.revokeObjectURL(a.href);
    toast("ok","已下载", a.download);
  }

  function switchTab(which){
    const tabs = {students:"tabStudents", questions:"tabQuestions", cluster:"tabCluster"};
    for(const k in tabs){
      $(tabs[k]).classList.toggle("active", k===which);
    }
    $("panelStudents").style.display = (which==="students") ? "" : "none";
    $("panelQuestions").style.display = (which==="questions") ? "" : "none";
    $("panelCluster").style.display = (which==="cluster") ? "" : "none";
  }

  function openModal(){ $("modalMask").style.display = "flex"; }
  function closeModal(){ $("modalMask").style.display = "none"; }
  function openModalWith(obj){
    $("modalPre").textContent = JSON.stringify(obj, null, 2);
    $("modalMask").style.display = "flex";
  }

  (function init(){
    const url = sessionStorage.getItem("LA_SERVER_URL");
    if(url) $("serverUrl").value = url;

    const api = sessionStorage.getItem("LA_API_KEY");
    if(api) $("apiKey").value = api;

    const t = sessionStorage.getItem("LA_TEACHER_KEY");
    if(t) $("teacherKey").value = t;

    // 初始状态：未知
    setStatus("", "未连接", false, "X-API-Key");
  })();
</script>
</body>
</html>
"""

@router.get("/teacher/ui", response_class=HTMLResponse)
def teacher_ui():
    return HTMLResponse(content=HTML)
