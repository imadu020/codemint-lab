/* CodeMint app — editor, runners (JS/Python/HTML/SQL), quizzes, progress, challenges */
(function(){
"use strict";
const $=(s,c)=> (c||document).querySelector(s), $$=(s,c)=>[...(c||document).querySelectorAll(s)];
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
/* ---------- progress / XP ---------- */
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
function xp(){return store.get("cm_xp",0)}
function addXP(n){store.set("cm_xp",xp()+n);paintXP()}
function paintXP(){$$(".xp-pill").forEach(el=>el.textContent="⚡ "+xp()+" XP")}
function streak(){const t=new Date().toDateString(),s=store.get("cm_streak",{d:"",n:0});
 if(s.d!==t){const y=new Date(Date.now()-864e5).toDateString();s.n=(s.d===y)?s.n+1:1;s.d=t;store.set("cm_streak",s)}return s.n}
/* ---------- syntax highlight (lightweight) ---------- */
const KW={python:"def return if elif else for while import from as class try except finally with lambda pass break continue and or not in is None True False print len range str int float list dict set tuple".split(" "),
javascript:"const let var function return if else for while do break continue new class extends try catch finally throw typeof instanceof in of true false null undefined console await async switch case default".split(" "),
sql:"SELECT FROM WHERE ORDER BY GROUP HAVING JOIN LEFT RIGHT INNER ON INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE AS AND OR NOT NULL LIMIT OFFSET COUNT SUM AVG MAX MIN DISTINCT".split(" ")};
function highlight(code,lang){
 let h=esc(code);
 h=h.replace(/(&quot;|"|')(?:(?!\1)[^\\]|\\.)*\1/g,m=>"\uE001"+m+"\uE002");
 h=h.replace(/(#[^\n]*|\/\/[^\n]*|--[^\n]*)/g,m=>"\uE003"+m+"\uE004");
 h=h.replace(/\b(\d+(?:\.\d+)?)\b/g,"\uE005$1\uE006");
 const kw=KW[lang]||[];
 if(kw.length){const re=new RegExp("\\b("+kw.join("|")+")\\b",lang==="sql"?"gi":"g");h=h.replace(re,"\uE007$1\uE008")}
 h=h.replace(/([A-Za-z_][\w]*)(?=\s*\()/g,"\uE009$1\uE00A");
 return h.replace(/\uE001/g,'<span class="tok-s">').replace(/\uE002/g,"</span>")
  .replace(/\uE003/g,'<span class="tok-c">').replace(/\uE004/g,"</span>")
  .replace(/\uE005/g,'<span class="tok-n">').replace(/\uE006/g,"</span>")
  .replace(/\uE007/g,'<span class="tok-k">').replace(/\uE008/g,"</span>")
  .replace(/\uE009/g,'<span class="tok-f">').replace(/\uE00A/g,"</span>")+"\n";
}
/* ---------- editor ---------- */
function initEditor(root){
 const lang=root.dataset.lang||"javascript";
 const ta=$("textarea",root),pre=$("pre",root),gut=$(".gutter",root);
 const paint=()=>{pre.innerHTML=highlight(ta.value,lang);
  const n=ta.value.split("\n").length;gut.textContent=Array.from({length:n},(_,i)=>i+1).join("\n")};
 const sync=()=>{pre.scrollTop=ta.scrollTop;pre.scrollLeft=ta.scrollLeft;gut.scrollTop=ta.scrollTop};
 ta.addEventListener("input",paint);ta.addEventListener("scroll",sync);
 ta.addEventListener("keydown",e=>{
  if(e.key==="Tab"){e.preventDefault();const s=ta.selectionStart;
   ta.setRangeText(lang==="python"?"    ":"  ",s,ta.selectionEnd,"end");paint()}
  if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();const b=$("[data-run]",root);b&&b.click()}
 });
 paint();
 return {ta,lang,root};
}
/* ---------- runners ---------- */
let pyodideP=null,sqlP=null;
function loadScript(src){return new Promise((res,rej)=>{const s=document.createElement("script");s.src=src;s.onload=res;s.onerror=()=>rej(new Error("Could not load "+src));document.head.appendChild(s)})}
async function getPyodide(out){
 if(!pyodideP){out("Loading Python engine (first run only, ~6 MB)…");
  pyodideP=(async()=>{await loadScript("/assets/vendor/pyodide/pyodide.js");
   return await loadPyodide({indexURL:"/assets/vendor/pyodide/"})})();}
 return pyodideP;
}
async function getSQL(out){
 if(!sqlP){out("Loading SQL engine (first run only)…");
  sqlP=(async()=>{await loadScript("/assets/vendor/sqljs/sql-wasm.js");
   const SQL=await initSqlJs({locateFile:f=>"/assets/vendor/sqljs/"+f});
   const db=new SQL.Database();
   db.run(`CREATE TABLE employees(id INTEGER PRIMARY KEY,name TEXT,dept TEXT,salary INTEGER,hired TEXT);
   INSERT INTO employees VALUES(1,'Ayesha','Engineering',90000,'2021-03-01'),(2,'Bilal','Sales',55000,'2022-06-15'),(3,'Chen','Engineering',120000,'2019-01-20'),(4,'Dana','HR',60000,'2023-02-10'),(5,'Omar','Sales',72000,'2020-11-05'),(6,'Priya','Engineering',95000,'2022-01-17');
   CREATE TABLE orders(id INTEGER PRIMARY KEY,employee_id INTEGER,product TEXT,amount INTEGER);
   INSERT INTO orders VALUES(1,1,'Laptop',1200),(2,2,'Phone',800),(3,1,'Monitor',300),(4,5,'Tablet',450),(5,3,'Laptop',1200),(6,2,'Headphones',150);`);
   return db})();}
 return sqlP;
}
function runJS(code){return new Promise(resolve=>{
 const logs=[];const fr=document.createElement("iframe");
 fr.setAttribute("sandbox","allow-scripts");fr.style.display="none";document.body.appendChild(fr);
 const to=setTimeout(()=>{cleanup();resolve({out:logs.join("\n"),err:"⏱ Timed out after 5 seconds — check for an infinite loop."})},5000);
 function onMsg(e){if(e.data&&e.data.__cm){if(e.data.done){cleanup();resolve({out:logs.join("\n"),err:e.data.err||""})}
  else logs.push(e.data.line)}}
 function cleanup(){clearTimeout(to);window.removeEventListener("message",onMsg);fr.remove()}
 window.addEventListener("message",onMsg);
 const harness=`<script>
 const send=(line)=>parent.postMessage({__cm:1,line:String(line)},"*");
 const fmt=v=>{try{return typeof v==="object"?JSON.stringify(v):String(v)}catch(e){return String(v)}};
 console.log=(...a)=>send(a.map(fmt).join(" "));console.error=console.log;console.warn=console.log;
 window.onerror=m=>{parent.postMessage({__cm:1,done:1,err:"❌ "+m},"*");return true};
 try{${code.replace(/<\/script>/gi,"<\\/script>")}
 parent.postMessage({__cm:1,done:1},"*")}catch(e){parent.postMessage({__cm:1,done:1,err:"❌ "+e.name+": "+e.message},"*")}
 <\/script>`;
 fr.srcdoc=harness;
})}
async function runPython(code,out){
 const py=await getPyodide(out);let buf="";
 py.setStdout({batched:s=>buf+=s+"\n"});py.setStderr({batched:s=>buf+=s+"\n"});
 try{py.setStdin({stdin:()=>{const v=prompt("Program asks for input:");return v===null?"":v}})}catch(e){}
 try{await py.runPythonAsync(code);return{out:buf.replace(/\n$/,""),err:""}}
 catch(e){const msg=String(e.message||e).split("\n").filter(l=>!/File "<exec>"|await|pyodide/i.test(l)).join("\n");
  return{out:buf.replace(/\n$/,""),err:"❌ "+msg.trim()}}
}
async function runSQL(code,out){
 const db=await getSQL(out);
 try{const res=db.exec(code);
  if(!res.length)return{out:"✅ Query ran. No rows returned (or table updated).",err:""};
  let html="";for(const r of res){html+="<table><tr>"+r.columns.map(c=>"<th>"+esc(c)+"</th>").join("")+"</tr>"+
   r.values.map(row=>"<tr>"+row.map(v=>"<td>"+esc(v===null?"NULL":String(v))+"</td>").join("")+"</tr>").join("")+"</table>"}
  return{out:"",err:"",html}}
 catch(e){return{out:"",err:"❌ SQL error: "+e.message}}
}
async function runCode(lang,code,outEl){
 const pre=$("pre",outEl);pre.className="";pre.textContent="Running…";
 const note=t=>{pre.textContent=t};
 let r;
 try{
  if(lang==="javascript")r=await runJS(code);
  else if(lang==="python")r=await runPython(code,note);
  else if(lang==="sql")r=await runSQL(code,note);
  else r={out:"",err:""};
 }catch(e){r={out:"",err:"❌ "+e.message}}
 if(r.html){pre.innerHTML=r.html}
 else{pre.textContent=(r.out?r.out+"\n":"")+(r.err||"")||"(no output — add a print / console.log to see results)";
  if(r.err)pre.className="err"}
 return r;
}
/* ---------- IDE wiring ---------- */
function wireIDE(root){
 const ed=initEditor(root),lang=ed.lang;
 const out=$(".out",root),runBtn=$("[data-run]",root);
 const preview=$(".preview",root);
 if(runBtn)runBtn.addEventListener("click",async()=>{
  runBtn.disabled=true;runBtn.textContent="Running…";
  if(lang==="html"&&preview){preview.srcdoc=ed.ta.value;
   if(out)$("pre",out).textContent="✅ Preview updated below."}
  else if(out)await runCode(lang,ed.ta.value,out);
  runBtn.disabled=false;runBtn.textContent="▶ Run";
 });
 const dl=$("[data-download]",root);
 if(dl)dl.addEventListener("click",()=>{
  const ext={python:"py",javascript:"js",html:"html",sql:"sql"}[lang]||"txt";
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([ed.ta.value],{type:"text/plain"}));
  a.download="codemint."+ext;a.click();URL.revokeObjectURL(a.href)});
 const cp=$("[data-copy]",root);
 if(cp)cp.addEventListener("click",async()=>{await navigator.clipboard.writeText(ed.ta.value);cp.textContent="Copied ✓";setTimeout(()=>cp.textContent="Copy",1400)});
 const sh=$("[data-share]",root);
 if(sh)sh.addEventListener("click",async()=>{
  const enc=btoa(unescape(encodeURIComponent(ed.ta.value))).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
  const url=location.origin+location.pathname+"#lang="+lang+"&code="+enc;
  await navigator.clipboard.writeText(url);sh.textContent="Link copied ✓";setTimeout(()=>sh.textContent="Share",1600)});
 const ex=$("[data-examples]",root);
 if(ex)ex.addEventListener("change",()=>{if(ex.value){ed.ta.value=ex.value;ed.ta.dispatchEvent(new Event("input"))}});
 return ed;
}
/* ---------- quizzes / lessons ---------- */
function wireQuiz(box){
 $$(".q",box).forEach(q=>{
  const ans=+q.dataset.answer;
  $$("label",q).forEach((lab,i)=>lab.addEventListener("click",()=>{
   if(q.dataset.done)return;q.dataset.done=1;
   $$("label",q).forEach((l,j)=>{if(j===ans)l.classList.add("right")});
   if(i!==ans)lab.classList.add("wrong");else addXP(5);
   const why=$(".why",q);if(why)why.style.display="block";
  }));
 });
}
function markLesson(course,slug){
 const done=store.get("cm_done",{});const key=course+"/"+slug;
 if(!done[key]){done[key]=1;store.set("cm_done",done);addXP(20)}
}
/* ---------- challenges ---------- */
const deepEq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function gradeJS(code,tests){
 const results=[];
 for(const [args,exp] of tests){
  const call=`const __r=solve(...${JSON.stringify(args)});console.log(JSON.stringify(__r));`;
  const r=await runJS(code+"\n"+call);
  let got;try{got=JSON.parse(r.out.trim().split("\n").pop())}catch(e){got=undefined}
  results.push({args,exp,got,pass:!r.err&&deepEq(got,exp),err:r.err});
 }
 return results;
}
async function gradePy(code,tests,outEl){
 const py=await getPyodide(t=>{if(outEl)$("pre",outEl).textContent=t});
 const harness=code+`\nimport json\n__tests=json.loads(${JSON.stringify(JSON.stringify(tests))})\n__res=[]\nfor __args,__exp in __tests:\n    try:\n        __got=solve(*__args)\n        __res.append({"args":__args,"exp":__exp,"got":__got,"pass":__got==__exp,"err":""})\n    except Exception as __e:\n        __res.append({"args":__args,"exp":__exp,"got":None,"pass":False,"err":str(__e)})\nprint(json.dumps(__res))`;
 let buf="";py.setStdout({batched:s=>buf+=s+"\n"});
 try{await py.runPythonAsync(harness);return JSON.parse(buf.trim().split("\n").pop())}
 catch(e){return tests.map(([args,exp])=>({args,exp,got:null,pass:false,err:String(e.message||e).split("\n").pop()}))}
}
async function gradeSQL(code,expected,outEl){
 const r=await runSQL(code,t=>{if(outEl)$("pre",outEl).textContent=t});
 if(r.err)return{pass:false,err:r.err,html:""};
 const db=await getSQL(()=>{});
 try{const res=db.exec(code);const rows=res.length?res[0].values:[];
  return{pass:deepEq(rows,expected),rows,html:r.html,err:""}}
 catch(e){return{pass:false,err:e.message,html:""}}
}
/* ---------- boot ---------- */
document.addEventListener("DOMContentLoaded",()=>{
 paintXP();streak();
 const hash=new URLSearchParams(location.hash.slice(1));
 $$(".ide").forEach(root=>{
  const ed=wireIDE(root);
  if(hash.get("code")&&hash.get("lang")===ed.lang){
   try{ed.ta.value=decodeURIComponent(escape(atob(hash.get("code").replace(/-/g,"+").replace(/_/g,"/"))));
    ed.ta.dispatchEvent(new Event("input"))}catch(e){}
  }
 });
 $$(".quiz").forEach(wireQuiz);
 const lb=$("[data-lesson-done]");
 if(lb)lb.addEventListener("click",()=>{markLesson(lb.dataset.course,lb.dataset.slug);
  lb.textContent="✓ Completed (+20 XP)";lb.disabled=true});
 /* playground tabs */
 const tabs=$$("[data-tab]");
 if(tabs.length){tabs.forEach(t=>t.addEventListener("click",()=>{
   tabs.forEach(x=>x.classList.toggle("on",x===t));
   $$("[data-panel]").forEach(p=>p.style.display=p.dataset.panel===t.dataset.tab?"":"none");
  }))}
 window.CodeMint={runCode,gradeJS,gradePy,gradeSQL,addXP,xp,store,esc,wireIDE};
});
})();
