from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["student-ui"])

HTML = r"""<!doctype html>
<html lang="zh">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Lecture Agent · Student Portal</title>
  <style>
    :root{
      --bg:#f2efe8;
      --bg2:#efe7d8;
      --ink:#1c1917;
      --muted:#6b6258;
      --panel:rgba(255,255,255,.72);
      --line:rgba(28,25,23,.12);
      --brand:#0f766e;
      --brand2:#d97706;
      --ok:#15803d;
      --bad:#b91c1c;
      --shadow:0 24px 60px rgba(28,25,23,.12);
      --radius:22px;
      --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
    }
    *{box-sizing:border-box}
    body{
      margin:0;
      color:var(--ink);
      font-family: Georgia, "Noto Serif SC", "Source Han Serif SC", serif;
      background:
        radial-gradient(1200px 720px at 0% 0%, rgba(15,118,110,.16), transparent 58%),
        radial-gradient(1000px 640px at 100% 0%, rgba(217,119,6,.14), transparent 55%),
        linear-gradient(180deg, var(--bg), var(--bg2));
      min-height:100vh;
    }
    .wrap{max-width:1100px;margin:0 auto;padding:28px 18px 40px}
    .hero{
      display:grid;
      grid-template-columns:1.15fr .85fr;
      gap:18px;
      align-items:stretch;
    }
    @media(max-width:920px){ .hero{grid-template-columns:1fr;} }
    .card{
      border:1px solid var(--line);
      border-radius:var(--radius);
      background:var(--panel);
      backdrop-filter: blur(10px);
      box-shadow:var(--shadow);
      overflow:hidden;
    }
    .hd{
      padding:16px 18px 12px;
      border-bottom:1px solid var(--line);
      background:rgba(255,255,255,.38);
    }
    .bd{padding:18px}
    .title{
      display:flex;align-items:flex-start;justify-content:space-between;gap:14px;flex-wrap:wrap;
      margin-bottom:18px;
    }
    h1{margin:0;font-size:28px;letter-spacing:.2px}
    .sub{color:var(--muted);font-size:14px;line-height:1.55;max-width:720px}
    .badge{
      display:inline-flex;align-items:center;gap:8px;
      padding:8px 12px;border-radius:999px;
      border:1px solid var(--line);background:rgba(255,255,255,.62);
      font-size:12px;color:var(--muted)
    }
    .dot{width:8px;height:8px;border-radius:999px;background:#b45309}
    .dot.ok{background:var(--ok)}
    .dot.bad{background:var(--bad)}
    .grid{display:grid;gap:14px;grid-template-columns:1fr 1fr}
    @media(max-width:920px){ .grid{grid-template-columns:1fr;} }
    label{display:block;font-size:12px;color:var(--muted);margin-bottom:6px}
    input, textarea{
      width:100%;
      border:1px solid var(--line);
      border-radius:16px;
      background:rgba(255,255,255,.8);
      color:var(--ink);
      padding:12px 14px;
      outline:none;
      font:inherit;
    }
    textarea{min-height:120px;resize:vertical}
    input:focus, textarea:focus{
      border-color:rgba(15,118,110,.45);
      box-shadow:0 0 0 4px rgba(15,118,110,.08);
    }
    .row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
    .btn{
      border:1px solid var(--line);
      border-radius:999px;
      padding:11px 16px;
      background:rgba(255,255,255,.78);
      color:var(--ink);
      cursor:pointer;
      font:inherit;
      transition:.18s ease;
    }
    .btn:hover{transform:translateY(-1px);box-shadow:0 10px 24px rgba(28,25,23,.10)}
    .btn.primary{
      background:linear-gradient(135deg, var(--brand), #115e59);
      color:#fff;border-color:transparent;
    }
    .btn.accent{
      background:linear-gradient(135deg, var(--brand2), #c2410c);
      color:#fff;border-color:transparent;
    }
    .btn.ghost{background:transparent}
    .hint{font-size:12px;line-height:1.5;color:var(--muted)}
    .mono{font-family:var(--mono)}
    .result{
      white-space:pre-wrap;
      line-height:1.75;
      font-size:15px;
      color:#1f2937;
    }
    .sources{display:grid;gap:10px;margin-top:14px}
    .source{
      border:1px solid var(--line);
      border-radius:16px;
      background:rgba(255,255,255,.58);
      padding:12px 14px;
    }
    .source .name{font-weight:700;font-size:13px;margin-bottom:4px}
    .source .body{font-size:13px;color:var(--muted);line-height:1.6;white-space:pre-wrap}
    .empty{color:var(--muted);font-size:14px}
    .toast{
      position:fixed;right:16px;top:16px;display:flex;flex-direction:column;gap:10px;z-index:2000;
    }
    .toast .item{
      min-width:280px;max-width:420px;padding:12px 14px;border-radius:16px;
      border:1px solid var(--line);background:rgba(255,255,255,.9);box-shadow:var(--shadow);
    }
    .toast .ttl{font-size:12px;font-weight:700;margin-bottom:3px}
    .toast .msg{font-size:12px;color:var(--muted);line-height:1.45}
    .split{
      display:grid;gap:14px;grid-template-columns:1fr 1fr;margin-top:18px;
    }
    @media(max-width:920px){ .split{grid-template-columns:1fr;} }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="title">
      <div>
        <h1>Lecture Agent · Student Portal</h1>
        <div class="sub">学生可在此直接登录、进行课程问答，或输入 <span class="mono">practice</span> 主题获取实践/研究建议。页面与服务端同源部署，适合校园网环境直接使用。</div>
      </div>
      <div class="badge"><span id="stDot" class="dot"></span><span id="stText">未连接</span></div>
    </div>

    <div class="hero">
      <div class="card">
        <div class="hd"><strong>登录与连接</strong></div>
        <div class="bd">
          <div class="grid">
            <div>
              <label>Server URL</label>
              <input id="serverUrl" placeholder="https://<teacher-ip>:8000" />
            </div>
            <div>
              <label>API Key</label>
              <input id="apiKey" placeholder="LECTURE_AGENT_API_KEY" />
            </div>
            <div>
              <label>Student No</label>
              <input id="studentNo" placeholder="20250001" />
            </div>
            <div>
              <label>Password</label>
              <input id="password" type="password" placeholder="InitPass123" />
            </div>
          </div>
          <div class="row" style="margin-top:14px">
            <button class="btn ghost" onclick="checkHealth()">Healthz</button>
            <button class="btn primary" onclick="login()">登录</button>
            <button class="btn" onclick="logout()">退出登录</button>
          </div>
          <div class="hint" style="margin-top:12px">如果服务端启用了 API Key，请填入教师提供的值。登录成功后会把 token 保存在本页的 <span class="mono">sessionStorage</span> 中。</div>
        </div>
      </div>

      <div class="card">
        <div class="hd"><strong>当前会话</strong></div>
        <div class="bd">
          <div class="split" style="margin-top:0">
            <div>
              <label>Display Name</label>
              <input id="displayName" readonly />
            </div>
            <div>
              <label>Session ID</label>
              <input id="sessionId" readonly />
            </div>
          </div>
          <div class="hint" style="margin-top:12px">课程问答会调用 <span class="mono">/student/qa</span>，实践建议会调用 <span class="mono">/student/practice</span>。</div>
        </div>
      </div>
    </div>

    <div class="split">
      <div class="card">
        <div class="hd"><strong>课程问答</strong></div>
        <div class="bd">
          <label>Question</label>
          <textarea id="qaInput" placeholder="例如：认证流程在什么时候启动？"></textarea>
          <div class="row" style="margin-top:12px">
            <button class="btn primary" onclick="askQa()">发送问题</button>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="hd"><strong>实践/研究建议</strong></div>
        <div class="bd">
          <label>Topic</label>
          <textarea id="practiceInput" placeholder="例如：区块链隐私通信"></textarea>
          <div class="row" style="margin-top:12px">
            <button class="btn accent" onclick="askPractice()">生成建议</button>
          </div>
        </div>
      </div>
    </div>

    <div class="card" style="margin-top:18px">
      <div class="hd"><strong>结果</strong></div>
      <div class="bd">
        <div id="resultType" class="hint">尚未发起请求</div>
        <div id="resultBody" class="result" style="margin-top:10px"></div>
        <div id="sourcesBox" class="sources"></div>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const SESSION_KEY = "LA_STUDENT_SESSION_ID";
    const TOKEN_KEY = "LA_STUDENT_TOKEN";
    const NAME_KEY = "LA_STUDENT_DISPLAY_NAME";
    const API_KEY_KEY = "LA_STUDENT_API_KEY";
    const SNO_KEY = "LA_STUDENT_NO";
    const URL_KEY = "LA_STUDENT_SERVER_URL";

    let apiKeyHeaderName = "X-API-Key";

    function $(id){ return document.getElementById(id); }

    function ensureSessionId(){
      let sid = sessionStorage.getItem(SESSION_KEY);
      if(!sid){
        sid = (self.crypto && crypto.randomUUID) ? crypto.randomUUID() : String(Date.now());
        sessionStorage.setItem(SESSION_KEY, sid);
      }
      $("sessionId").value = sid;
      return sid;
    }

    function toast(title, msg){
      const box = $("toast");
      const el = document.createElement("div");
      el.className = "item";
      el.innerHTML = `<div class="ttl">${escapeHtml(title)}</div><div class="msg">${escapeHtml(msg)}</div>`;
      box.appendChild(el);
      setTimeout(()=>{ el.remove(); }, 3400);
    }

    function escapeHtml(s){
      return String(s ?? "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    }

    function serverUrl(){
      return ($("serverUrl").value.trim() || location.origin).replace(/\/+$/,"");
    }

    function setStatus(ok, text){
      $("stDot").className = "dot " + (ok ? "ok" : "bad");
      $("stText").textContent = text;
    }

    function storeBasics(){
      sessionStorage.setItem(URL_KEY, $("serverUrl").value.trim());
      sessionStorage.setItem(API_KEY_KEY, $("apiKey").value.trim());
      sessionStorage.setItem(SNO_KEY, $("studentNo").value.trim());
    }

    async function readHealth(){
      const r = await fetch(serverUrl() + "/healthz");
      const data = await r.json();
      apiKeyHeaderName = data.api_key_header || "X-API-Key";
      return data;
    }

    async function checkHealth(){
      try{
        const data = await readHealth();
        setStatus(true, "服务可达");
        toast("Healthz OK", "api_key=" + (data.api_key_enabled ? "enabled" : "disabled"));
      }catch(e){
        setStatus(false, "服务不可达");
        toast("连接失败", "请检查 HTTPS、证书与服务地址");
      }
    }

    function authHeaders(withToken=true){
      const h = {};
      const apiKey = $("apiKey").value.trim();
      const token = sessionStorage.getItem(TOKEN_KEY) || "";
      if(apiKey){
        h[apiKeyHeaderName || "X-API-Key"] = apiKey;
      }
      if(withToken && token){
        h["Authorization"] = "Bearer " + token;
      }
      return h;
    }

    async function login(){
      storeBasics();
      ensureSessionId();
      try{
        await readHealth();
        const payload = {
          student_no: $("studentNo").value.trim(),
          password: $("password").value
        };
        const r = await fetch(serverUrl() + "/auth/login", {
          method: "POST",
          headers: Object.assign({"Content-Type":"application/json"}, authHeaders(false)),
          body: JSON.stringify(payload)
        });
        const data = await r.json().catch(async ()=>({detail: await r.text()}));
        if(!r.ok){
          throw new Error(data.detail || JSON.stringify(data));
        }
        sessionStorage.setItem(TOKEN_KEY, data.access_token || "");
        sessionStorage.setItem(NAME_KEY, data.display_name || "");
        $("displayName").value = data.display_name || "";
        setStatus(true, "已登录");
        toast("登录成功", (data.display_name || payload.student_no) + " 已进入会话");
      }catch(e){
        setStatus(false, "登录失败");
        toast("登录失败", e.message || String(e));
      }
    }

    function logout(){
      sessionStorage.removeItem(TOKEN_KEY);
      sessionStorage.removeItem(NAME_KEY);
      $("displayName").value = "";
      setStatus(false, "已退出");
      toast("已退出", "本页 token 已清除");
    }

    function renderResult(kind, body, sources){
      $("resultType").textContent = kind;
      $("resultBody").textContent = body || "";
      const box = $("sourcesBox");
      box.innerHTML = "";
      if(Array.isArray(sources) && sources.length){
        for(const item of sources){
          const el = document.createElement("div");
          el.className = "source";
          el.innerHTML = `<div class="name">${escapeHtml(item.source || "unknown")}</div><div class="body">${escapeHtml(item.content || "")}</div>`;
          box.appendChild(el);
        }
      } else if(kind === "课程问答"){
        box.innerHTML = `<div class="empty">本次未返回来源片段。</div>`;
      }
    }

    async function postJson(path, payload){
      const r = await fetch(serverUrl() + path, {
        method: "POST",
        headers: Object.assign({"Content-Type":"application/json"}, authHeaders(true)),
        body: JSON.stringify(payload)
      });
      const data = await r.json().catch(async ()=>({detail: await r.text()}));
      if(!r.ok){
        throw new Error(data.detail || JSON.stringify(data));
      }
      return data;
    }

    async function askQa(){
      ensureSessionId();
      try{
        const data = await postJson("/student/qa", {
          question: $("qaInput").value.trim(),
          top_k: 3,
          session_id: $("sessionId").value
        });
        renderResult("课程问答", data.answer || "", data.sources || []);
        toast("问答完成", "已收到课程回答");
      }catch(e){
        toast("问答失败", e.message || String(e));
      }
    }

    async function askPractice(){
      ensureSessionId();
      try{
        const data = await postJson("/student/practice", {
          topic: $("practiceInput").value.trim(),
          session_id: $("sessionId").value
        });
        renderResult("实践/研究建议", data.guide || "", null);
        toast("生成完成", "已收到实践建议");
      }catch(e){
        toast("生成失败", e.message || String(e));
      }
    }

    (function init(){
      $("serverUrl").value = sessionStorage.getItem(URL_KEY) || location.origin;
      $("apiKey").value = sessionStorage.getItem(API_KEY_KEY) || "";
      $("studentNo").value = sessionStorage.getItem(SNO_KEY) || "";
      $("displayName").value = sessionStorage.getItem(NAME_KEY) || "";
      ensureSessionId();
      if(sessionStorage.getItem(TOKEN_KEY)){
        setStatus(true, "会话已恢复");
      }
      checkHealth();
    })();
  </script>
</body>
</html>
"""


@router.get("/student/ui", response_class=HTMLResponse)
def student_ui():
    return HTMLResponse(content=HTML)
