# Picker and sandbox reference

Self-contained templates for Branch A (UI divergence) and Branch B (logic sandbox). Keep state in memory, make zero network requests, and swap only variant renderers or domain logic.

## Neutral variant picker

### Picker design rules

- **Neutral chrome:** isolated dark pill bar with fixed colors and system font; never inherit project tokens.
- **Placement:** fixed `bottom: 16px` centered by default; add `.proto-picker--top-right` when the UI sits near the bottom edge.
- **Instant swap:** `transition: none` on stage and buttons so rapid flipping has zero animation delay.
- **Keyboard and URL sync:** bind `1`-`5`, `ArrowLeft`, and `ArrowRight` outside focused inputs; sync `?v=<slug>` via `history.replaceState` inside `try/catch` so `file://` URLs never log errors.
- **Full-size context:** render one variant at a time inside `#proto-stage` surrounded by realistic UI.

### Drop-in HTML CSS and JS picker

Replace `VARIANTS` and each `render(h)` with product-shaped markup and styles.

```html
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UI Prototype Picker</title>
<style>
*,*::before,*::after{box-sizing:border-box}
body{margin:0;min-height:100vh;font:14px/1.4 system-ui,sans-serif;background:#f5f6f8;color:#111827}
.proto-stage{min-height:100vh;padding:40px 20px 88px;display:grid;place-items:center}
.proto-picker{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:2147483000;display:inline-flex;gap:4px;padding:4px;border-radius:999px;background:#111827ee;border:1px solid #ffffff24;box-shadow:0 8px 24px #0004;font:13px/1 system-ui,sans-serif}
.proto-picker--top-right{top:16px;right:16px;bottom:auto;left:auto;transform:none}
.proto-picker button{border:0;border-radius:999px;padding:7px 11px;background:none;color:#d1d5db;font:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:none}
.proto-picker button:hover{color:#fff;background:#ffffff14}
.proto-picker button[aria-selected="true"]{background:#fff;color:#111827;font-weight:600}
.proto-picker button:focus-visible{outline:2px solid #93c5fd;outline-offset:2px}
.proto-key{opacity:.65;font-size:11px;font-variant-numeric:tabular-nums}
</style></head><body>
<main id="proto-stage" class="proto-stage"></main>
<nav id="proto-picker" class="proto-picker" role="tablist" aria-label="Prototype variants"></nav>
<script>
const VARIANTS=[
  {slug:"quiet",label:"Quiet",render:(h)=>{h.textContent="Variant 1"}},
  {slug:"editorial",label:"Editorial",render:(h)=>{h.textContent="Variant 2"}},
  {slug:"dense",label:"Dense",render:(h)=>{h.textContent="Variant 3"}},
];
const stage=document.getElementById("proto-stage"),picker=document.getElementById("proto-picker");
const q=new URLSearchParams(location.search).get("v");
let cur=Math.max(0,VARIANTS.findIndex((v)=>v.slug===q));
function select(i){
  cur=(i+VARIANTS.length)%VARIANTS.length;
  const v=VARIANTS[cur];
  try{const u=new URL(location.href);u.searchParams.set("v",v.slug);history.replaceState(null,"",u.pathname+u.search+u.hash)}catch(_){}
  stage.replaceChildren();v.render(stage);
  picker.querySelectorAll("button").forEach((b,idx)=>b.setAttribute("aria-selected",String(idx===cur)));
}
VARIANTS.forEach((v,i)=>{
  const b=document.createElement("button");b.type="button";b.setAttribute("role","tab");
  const k=document.createElement("span");k.className="proto-key";k.textContent=String(i+1);
  const t=document.createElement("span");t.textContent=v.label;
  b.append(k,t);b.onclick=()=>select(i);picker.appendChild(b);
});
addEventListener("keydown",(e)=>{
  if(e.metaKey||e.ctrlKey||e.altKey||e.target?.closest?.('input,textarea,select,[contenteditable="true"]'))return;
  if(e.key>="1"&&e.key<=String(VARIANTS.length))select(Number(e.key)-1);
  else if(e.key==="ArrowRight"){e.preventDefault();select(cur+1)}
  else if(e.key==="ArrowLeft"){e.preventDefault();select(cur-1)}
});
select(cur);
</script></body></html>
```

### Framework route integration

In an app router (`/prototypes/<slug>`), render one variant component per route in realistic context, keep the neutral fixed pill (`transition: none`, `role="tablist"`), sync `?v=<slug>`, and keep the `1`-`5` and arrow-key input guard.

## Sample comparison table

Present this shape without pre-picking a winner. Fill each row from the variants you built:

| Variant | Axis | Best when | Cost |
| --- | --- | --- | --- |
| Quiet | Minimal motion, borders over shadows | Daily high-frequency utility screen | Least visually distinctive |
| Editorial | Generous whitespace, expressive type | Moment benefits from visual weight | Uses more vertical space |
| Dense | Compact single-row controls | Power users scanning many items | Tighter touch targets |

## Logic sandbox skeleton

### Sandbox requirements

- **Zero-build file:** inline CSS and JS; double-click runs with no server.
- **In-memory only:** resets on reload unless persistence itself is under review.
- **Three panels:** tabbed walkthroughs (`Step`, `Run tab`, `Reset`), free-play controls with edge inputs, and a live inspector (invariant table, JSON, and transition log).

### Standalone single-file HTML template

Replace `init()`, `reduce(s, a)`, `invariants(s)`, `FREE`, and `TABS` with your state model.

```html
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Logic Sandbox</title>
<style>
*,*::before,*::after{box-sizing:border-box}
body{margin:0;padding:16px;font:14px/1.4 system-ui,sans-serif;background:#f8fafc;color:#0f172a}
.wrap{max-width:960px;margin:0 auto;display:grid;gap:10px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start}
@media(max-width:760px){.grid{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:12px;display:grid;gap:8px}
h1,h2{margin:0;font-size:15px} p{margin:0;font-size:13px;color:#475569}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
button,input{border:1px solid #cbd5e1;border-radius:7px;background:#fff;color:#0f172a;padding:5px 9px;font:inherit;font-size:13px}
button{cursor:pointer} button[aria-selected="true"],button.pri{background:#0f172a;color:#fff;border-color:#0f172a}
.note{background:#f1f5f9;border-radius:7px;padding:7px 9px;font-size:13px}
table{width:100%;border-collapse:collapse;font-size:13px} th,td{text-align:left;padding:4px 6px;border-bottom:1px solid #e2e8f0}
pre{margin:0;padding:9px;border-radius:7px;background:#0f172a;color:#e2e8f0;font-size:12px;overflow:auto;max-height:180px}
.log{margin:0;padding:0;list-style:none;display:grid;gap:4px;font-size:12px;max-height:110px;overflow:auto}
.log li{padding:4px 7px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:5px}
</style></head><body>
<div class="wrap">
  <header class="card"><h1>PROTOTYPE SANDBOX</h1><p id="q">Question: replace with the rule under review.</p></header>
  <div class="grid">
    <div class="wrap">
      <section class="card"><h2>Walkthroughs</h2><div id="tabs" class="row" role="tablist"></div><div id="note" class="note"></div><div class="row"><button id="step" class="pri" type="button">Step</button><button id="run" type="button">Run tab</button><button id="rst" type="button">Reset</button></div></section>
      <section class="card"><h2>Free play</h2><label class="row"><span>Seats</span><input id="qty" type="number" value="2" min="0" max="9"></label><div id="free" class="row"></div></section>
    </div>
    <section class="card"><h2>Live state inspector</h2><table><thead><tr><th>Invariant</th><th>Value</th></tr></thead><tbody id="inv"></tbody></table><pre id="json"></pre><h2>Log</h2><ul id="log" class="log"></ul></section>
  </div>
</div>
<script>
const init=()=>({phase:"draft",seats:0,tries:0,error:null});
function reduce(s,a){
  if(a.type==="HOLD"){if(a.seats<1)return{...s,error:"Seats must be >= 1"};if(s.phase==="locked")return{...s,error:"Locked after 2 expiries"};return{phase:"held",seats:a.seats,tries:s.tries+1,error:null}}
  if(a.type==="EXPIRE")return s.phase==="held"?{phase:s.tries>=2?"locked":"expired",seats:0,tries:s.tries,error:null}:{...s,error:`Bad EXPIRE from ${s.phase}`};
  if(a.type==="CONFIRM")return s.phase==="held"?{...s,phase:"confirmed",error:null}:{...s,error:`Bad CONFIRM from ${s.phase}`};
  return a.type==="RESET"?init():s;
}
const invariants=(s)=>[["Phase",s.phase],["Seats",String(s.seats)],["Can hold",String(s.phase!=="locked"&&s.phase!=="confirmed")],["Error",s.error||"none"]];
const FREE=[{l:"Hold",f:()=>({type:"HOLD",seats:Number(el("qty").value)})},{l:"Expire",f:()=>({type:"EXPIRE"})},{l:"Confirm",f:()=>({type:"CONFIRM"})},{l:"Reset",f:()=>({type:"RESET"})}];
const TABS=[
  {name:"Happy path",steps:[{n:"Hold 2 seats.",a:{type:"HOLD",seats:2}},{n:"Confirm hold.",a:{type:"CONFIRM"}}]},
  {name:"Lockout",steps:[{n:"Hold #1.",a:{type:"HOLD",seats:2}},{n:"Expire #1.",a:{type:"EXPIRE"}},{n:"Hold #2.",a:{type:"HOLD",seats:2}},{n:"Expire #2 -> locked.",a:{type:"EXPIRE"}}]},
];
let state=init(),tab=0,step=0,logs=[];
const el=(id)=>document.getElementById(id),mk=(tag,txt)=>{const x=document.createElement(tag);if(txt!=null)x.textContent=txt;return x};
function dispatch(a,src){
  state=a.type==="RESET"?init():reduce(state,a);
  logs=a.type==="RESET"?[`${src}: RESET`]:[`${src}: ${a.type} -> ${state.phase}${state.error?` (${state.error})`:""}`,...logs].slice(0,20);
  render();
}
function render(){
  el("tabs").replaceChildren(...TABS.map((t,i)=>{const b=mk("button",t.name);b.type="button";b.setAttribute("role","tab");b.setAttribute("aria-selected",String(i===tab));b.onclick=()=>{tab=i;step=0;dispatch({type:"RESET"},"tab")};return b}));
  const t=TABS[tab],cur=t.steps[step];
  el("note").textContent=cur?`Step ${step+1}/${t.steps.length}: ${cur.n}`:`Done: ${t.name}`;
  el("inv").replaceChildren(...invariants(state).map(([k,v])=>{const tr=mk("tr"),td=mk("td");td.appendChild(mk("code",v));tr.append(mk("td",k),td);return tr}));
  el("json").textContent=JSON.stringify(state,null,2);
  el("log").replaceChildren(...logs.map((x)=>mk("li",x)));
}
FREE.forEach((x)=>{const b=mk("button",x.l);b.type="button";b.onclick=()=>dispatch(x.f(),"free");el("free").appendChild(b)});
el("step").onclick=()=>{const s=TABS[tab].steps;if(step<s.length)dispatch(s[step++].a,`step[${step}]`)};
el("run").onclick=()=>{const s=TABS[tab].steps;if(step>=s.length){step=0;dispatch({type:"RESET"},"tab")}while(step<s.length)dispatch(s[step++].a,`step[${step}]`)};
el("rst").onclick=()=>{step=0;dispatch({type:"RESET"},"reset")};
render();
</script></body></html>
```
