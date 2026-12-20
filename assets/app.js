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
 if(!pyodideP){out("Loading Python engine (first run only, ~14 MB)…");
  pyodideP=(async()=>{await loadScript("/assets/vendor/pyodide/pyodide.js");
   return await loadPyodide({indexURL:"/assets/vendor/pyodide/"})})()
   .catch(e=>{pyodideP=null;throw new Error("Python engine could not load — check your internet, then tap Run again to retry.")});}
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
 showFriendError(outEl,lang,r.err);
 return r;
}
/* ---------- IDE wiring ---------- */
function wireIDE(root){
 const ed=initEditor(root),lang=ed.lang;
 const out=$(".out",root),runBtn=$("[data-run]",root);
 const preview=$(".preview",root);
 if(runBtn)runBtn.addEventListener("click",async()=>{
  runBtn.disabled=true;runBtn.textContent=t("running");
  if(lang==="html"&&preview){preview.srcdoc=ed.ta.value;
   if(out)$("pre",out).textContent="✅ Preview updated below."}
  else if(out)await runCode(lang,ed.ta.value,out);
  runBtn.disabled=false;runBtn.textContent=t("run");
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
 addToolbar(root,ed);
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
 let py;try{py=await getPyodide(t=>{if(outEl)$("pre",outEl).textContent=t})}
 catch(e){return tests.map(([args,exp])=>({args,exp,got:null,pass:false,err:e.message}))}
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
/* ---------- language: English / Roman Urdu / Roman Hindi ---------- */
const I18N={
en:{run:"▶ Run",running:"Running…",output:"Output",examples:"Examples…",copy:"Copy",share:"Share",download:"Download",blank:"✏ Fill blanks",playground:"Playground",challenges:"Challenges",projects:"Projects",exams:"Exam packs",tryNow:"Try it now — this editor is live",markDone:"Mark lesson complete",completed:"✓ Completed (+20 XP)",friend:"💡 Error explained like a friend",likely:"Likely cause",fix:"Try this fix",shareProgress:"Share my progress",dataSaver:"Data-saver: first Python run downloads the engine once (~14 MB), then it is cached for offline use. Lessons and pages work offline after your first visit.",install:"📲 Install CodeMint (works offline)",partial:"Translation note: headings, tasks and key explanations are translated; some detailed lesson text is still in English. Code always stays in English — that is how programming works everywhere.",heroH1a:"The easiest coding site on a phone —",heroH1b:"in your language.",heroLead:"No sign-up. No paywall. Run real Python, JavaScript, HTML and SQL in 5 seconds — and when your code breaks, the error is explained like a friend, in English, Roman Urdu or Hindi.",startFree:"▶ Start coding free",examPacks:"Exam practical packs"},
ur:{run:"▶ Chalao (Run)",running:"Chal raha hai…",output:"Natija (Output)",examples:"Misalein…",copy:"Copy",share:"Share",download:"Download",blank:"✏ Khali jagah bharo",playground:"Playground",challenges:"Challenges",projects:"Projects",exams:"Exam packs",tryNow:"Abhi try karo — ye editor live hai",markDone:"Lesson mukammal karo",completed:"✓ Mukammal (+20 XP)",friend:"💡 Ghalti dost ki tarah samjhai gayi",likely:"Mumkin wajah",fix:"Ye theek karke dekho",shareProgress:"Apni progress share karo",dataSaver:"Data bachat: pehli dafa Python engine download hota hai (~14 MB), phir cache ho jata hai aur offline chalta hai. Lessons pehli visit ke baad offline bhi khulte hain.",install:"📲 CodeMint install karo (offline chalega)",partial:"Tarjuma note: headings, tasks aur ahem wazahat tarjuma shuda hain; kuch tafseeli lesson text abhi English mein hai. Code hamesha English mein rehta hai — programming har jagah aise hi hoti hai.",heroH1a:"Phone par sab se asaan coding site —",heroH1b:"aap ki apni zaban mein.",heroLead:"Na sign-up, na paywall. Asli Python, JavaScript, HTML aur SQL 5 second mein chalao — aur jab code toote, ghalti dost ki tarah samjhai jati hai, English, Roman Urdu ya Hindi mein.",startFree:"▶ Muft coding shuru karo",examPacks:"Exam practical packs"},
hi:{run:"▶ Chalao (Run)",running:"Chal raha hai…",output:"Natija (Output)",examples:"Examples…",copy:"Copy",share:"Share",download:"Download",blank:"✏ Khali jagah bharo",playground:"Playground",challenges:"Challenges",projects:"Projects",exams:"Exam packs",tryNow:"Abhi try karo — ye editor live hai",markDone:"Lesson pura karo",completed:"✓ Pura ho gaya (+20 XP)",friend:"💡 Galti dost ki tarah samjhai gayi",likely:"Sambhav wajah",fix:"Ye theek karke dekho",shareProgress:"Apni progress share karo",dataSaver:"Data bachat: pehli baar Python engine download hota hai (~14 MB), phir cache ho jata hai aur offline chalta hai. Lessons pehli visit ke baad offline bhi khulte hain.",install:"📲 CodeMint install karo (offline chalega)",partial:"Anuvaad note: headings, tasks aur khaas samjhaya gaya hissa anuvaad hai; kuch vistrit lesson text abhi English mein hai. Code hamesha English mein rehta hai — programming har jagah aise hi hoti hai.",heroH1a:"Phone par sab se asaan coding site —",heroH1b:"aapki apni bhasha mein.",heroLead:"Na sign-up, na paywall. Asli Python, JavaScript, HTML aur SQL 5 second mein chalao — aur jab code toote, galti dost ki tarah samjhai jati hai, English, Roman Urdu ya Hindi mein.",startFree:"▶ Muft coding shuru karo",examPacks:"Exam practical packs"}};
function uiLang(){if(typeof location==="undefined")return globalThis.__cmLang||"en";const q=new URLSearchParams(location.search).get("lang");
 if(q&&I18N[q]){store.set("cm_lang",q);return q}const s=store.get("cm_lang","en");return I18N[s]?s:"en"}
function t(k){return (I18N[uiLang()]||I18N.en)[k]||I18N.en[k]||k}
function applyLang(){
 const L=uiLang();document.documentElement.lang=L==="en"?"en":(L==="ur"?"ur":"hi");
 $$("[data-i18n]").forEach(el=>{const k=el.dataset.i18n;if(I18N[L][k])el.textContent=I18N[L][k]});
 $$("[data-run]").forEach(b=>{if(!b.disabled)b.textContent=t("run")});
 $$(".out .lbl").forEach(el=>el.textContent=t("output"));
 $$("[data-copy]").forEach(b=>b.textContent=t("copy"));
 $$("[data-share]").forEach(b=>b.textContent=t("share"));
 $$("[data-download]").forEach(b=>b.textContent=t("download"));
 $$("[data-examples] option[value='']").forEach(o=>o.textContent=t("examples"));
 const lb=$("[data-lesson-done]");if(lb&&!lb.disabled)lb.textContent=t("markDone");
 /* Python lesson translation (partial, honestly labelled) */
 const lt=window.CM_LESSON_I18N;
 if(lt&&L!=="en"&&lt[L]){const h=$("h1.page");if(h&&lt[L].title)h.textContent=lt[L].title;
  const tb=$(".taskbox");if(tb&&lt[L].task)tb.innerHTML="<b>Task:</b> "+esc(lt[L].task);
  let box=$("#cm-lang-note");
  if(!box){box=document.createElement("div");box.id="cm-lang-note";box.className="lang-note";
   const prose=$(".prose");if(prose)prose.parentNode.insertBefore(box,prose)}
  box.innerHTML="<p>"+esc(lt[L].intro)+"</p><p class='partial'>"+esc(t("partial"))+"</p>"}
 else{const box=$("#cm-lang-note");if(box)box.remove();
  if(lt&&lt.en){const h=$("h1.page");if(h)h.textContent=lt.en.title;
   const tb=$(".taskbox");if(tb)tb.innerHTML="<b>Your task:</b> "+esc(lt.en.task)}}
 $$(".lang-btn").forEach(b=>b.classList.toggle("on",b.dataset.lang===L));
 paintShare();
}
function langToggleHTML(){return '<span class="lang-toggle" role="group" aria-label="Language">'
 +[["en","EN"],["ur","Roman Urdu"],["hi","Hindi"]].map(([c,n])=>'<button type="button" class="lang-btn" data-lang="'+c+'">'+n+"</button>").join("")+"</span>"}
/* ---------- friendly error decoder (rule-based, no API) ---------- */
const ERR_RULES=[
[/IndentationError|unexpected indent|expected an indented block|unindent does not match/i,"indent"],
[/SyntaxError|invalid syntax|unexpected EOF|EOL while scanning|unterminated string/i,"syntax"],
[/NameError|is not defined/i,"name"],
[/ZeroDivisionError|division by zero/i,"zero"],
[/IndexError|list index out of range|string index out of range|tuple index/i,"index"],
[/KeyError/i,"key"],
[/AttributeError|has no attribute|Cannot read propert/i,"attr"],
[/ModuleNotFoundError|No module named|ImportError/i,"module"],
[/ValueError|invalid literal|not enough values|too many values/i,"value"],
[/TypeError|unsupported operand|can only concatenate|missing \d+ required|takes \d+ positional|not callable|not subscriptable|not iterable|is not a function/i,"type"],
[/ReferenceError/i,"name"],
[/no such table/i,"sqltable"],
[/no such column/i,"sqlcol"],
[/SQL error|syntax error|unrecognized token|incomplete input/i,"sqlsyntax"],
[/timed out|infinite loop/i,"timeout"]];
const ERR_TEXT={
indent:{en:["Indentation problem","Python uses spaces at the start of a line to group code. A line is pushed in too far, or not far enough — often after if/for/def, or tabs mixed with spaces.","Put 4 spaces before lines inside if/for/def, and use the ⇥ Tab key on our toolbar. Keep every line in the same block aligned."],
ur:["Indentation (spaces) ki ghalti","Python line ke shuru ke spaces se code ko group karta hai. Koi line zyada andar hai ya kam — aksar if/for/def ke baad, ya tab aur spaces mix ho gaye.","if/for/def ke andar wali lines se pehle 4 spaces lagao, toolbar ka ⇥ Tab button use karo. Ek block ki tamam lines ek seedh mein rakho."],
hi:["Indentation (spaces) ki galti","Python line ke shuru ke spaces se code ko group karta hai. Koi line zyada andar hai ya kam — aksar if/for/def ke baad, ya tab aur spaces mix ho gaye.","if/for/def ke andar wali lines se pehle 4 spaces lagao, toolbar ka ⇥ Tab button use karo. Ek block ki saari lines ek seedh mein rakho."]},
syntax:{en:["Syntax error — Python could not read this line","Something is typed in a way Python does not understand: a missing colon (:), bracket, quote, or a spelling mistake in a keyword.","Check the end of if/for/while/def lines for a colon :, match every ( with ), and close every quote \" ."],
ur:["Syntax error — Python ye line parh nahi saka","Kuch is tarah likha hai jo Python samajhta nahi: colon (:), bracket ya quote reh gaya, ya keyword ki spelling ghalat hai.","if/for/while/def wali line ke akhir mein colon : check karo, har ( ka ) milao, aur har quote \" band karo."],
hi:["Syntax error — Python ye line padh nahi saka","Kuch is tarah likha hai jo Python samajhta nahi: colon (:), bracket ya quote reh gaya, ya keyword ki spelling galat hai.","if/for/while/def wali line ke aakhir mein colon : check karo, har ( ka ) milao, aur har quote \" band karo."]},
name:{en:["Unknown name","You used a name that was never created, or spelled it differently where you created it. Capital letters matter: Name and name are different.","Create the variable first (name = ...), then check the spelling letter by letter everywhere you use it."],
ur:["Naam pehchana nahi gaya","Aap ne aisa naam use kiya jo banaya hi nahi, ya banate waqt spelling mukhtalif thi. Bare/chhote harf farq karte hain: Name aur name alag hain.","Pehle variable banao (name = ...), phir har jagah spelling harf ba harf check karo."],
hi:["Naam pehchana nahi gaya","Aapne aisa naam use kiya jo banaya hi nahi, ya banate samay spelling alag thi. Bade/chhote akshar farq karte hain: Name aur name alag hain.","Pehle variable banao (name = ...), phir har jagah spelling akshar-dar-akshar check karo."]},
zero:{en:["Division by zero","You divided (or used %) by 0, which maths does not allow. Often a variable became 0 without you noticing.","Check the number after / or % — if it comes from input or a calculation, add a check: if divisor != 0: before dividing."],
ur:["Zero se taqseem","Aap ne 0 se taqseem (ya %) kiya, jo maths mein mumkin nahi. Aksar koi variable khud 0 ho jata hai.","/ ya % ke baad wala number check karo — agar input ya hisaab se aata hai to pehle check lagao: if divisor != 0:"],
hi:["Zero se bhaag","Aapne 0 se bhaag (ya %) kiya, jo maths mein sambhav nahi. Aksar koi variable khud 0 ho jata hai.","/ ya % ke baad wala number check karo — agar input ya hisaab se aata hai to pehle check lagao: if divisor != 0:"]},
index:{en:["Index out of range","You asked for a position that does not exist in the list/string. Positions start at 0, so a list of 5 items has positions 0 to 4 — there is no position 5.","Use len(list) to see the size, and remember the last position is len(list) - 1."],
ur:["Index hadd se bahar","Aap ne list/string ki woh jagah mangi jo hai hi nahi. Ginti 0 se shuru hoti hai: 5 cheezon ki list mein jagah 0 se 4 tak hain, 5 nahi.","len(list) se size dekho, aur yaad rakho aakhri jagah len(list) - 1 hoti hai."],
hi:["Index hadd se bahar","Aapne list/string ki woh jagah maangi jo hai hi nahi. Ginti 0 se shuru hoti hai: 5 cheezon ki list mein jagah 0 se 4 tak hain, 5 nahi.","len(list) se size dekho, aur yaad rakho aakhri jagah len(list) - 1 hoti hai."]},
key:{en:["Key not found in dictionary","You asked a dictionary for a key it does not have — often a spelling difference, or the key was never added.","Print the dictionary to see its keys, or use .get(key) which returns None instead of crashing."],
ur:["Dictionary mein key nahi mili","Aap ne dictionary se woh key mangi jo us mein hai nahi — aksar spelling ka farq, ya key add hi nahi hui.","Dictionary print karke keys dekho, ya .get(key) use karo — ye crash ki bajaye None deta hai."],
hi:["Dictionary mein key nahi mili","Aapne dictionary se woh key maangi jo usmein hai nahi — aksar spelling ka farq, ya key add hi nahi hui.","Dictionary print karke keys dekho, ya .get(key) use karo — ye crash ki bajaye None deta hai."]},
attr:{en:["That thing has no such feature","You used a method/property that does not exist on this value — for example .append() on a string, or a misspelled method name.","Check the type of the value with print(type(x)), and check the method spelling. Lists have .append, strings have .upper, numbers have neither."],
ur:["Is cheez mein ye feature nahi","Aap ne aisa method/property use kiya jo is value par hai nahi — masalan string par .append(), ya method ki spelling ghalat.","print(type(x)) se type dekho aur method ki spelling check karo. List ka .append hai, string ka .upper, number ka koi nahi."],
hi:["Is cheez mein ye feature nahi","Aapne aisa method/property use kiya jo is value par hai nahi — jaise string par .append(), ya method ki spelling galat.","print(type(x)) se type dekho aur method ki spelling check karo. List ka .append hai, string ka .upper, number ka koi nahi."]},
module:{en:["Module not found","The library you tried to import is not available here, or its name is misspelled. Only Python's standard library runs in the browser.","Check the spelling (math, random, json). Libraries like numpy/pandas/requests need installation and do not run on this page."],
ur:["Module nahi mila","Jo library import ki, woh yahan mojood nahi ya naam ki spelling ghalat hai. Browser mein sirf Python ki standard library chalti hai.","Spelling check karo (math, random, json). numpy/pandas/requests jaisi libraries install mangti hain, is page par nahi chaltin."],
hi:["Module nahi mila","Jo library import ki, woh yahan maujood nahi ya naam ki spelling galat hai. Browser mein sirf Python ki standard library chalti hai.","Spelling check karo (math, random, json). numpy/pandas/requests jaisi libraries install maangti hain, is page par nahi chaltin."]},
value:{en:["Wrong kind of value","The value is the right type but not usable — the classic case is int('hello'): text that is not a number cannot become a number.","Check what the value actually is with print(repr(x)). For input, convert carefully: int() only works on digit text like '250'."],
ur:["Value ki qisam ghalat","Type theek hai magar value istemal ke qabil nahi — mashhoor misaal int('hello'): jo text number nahi, woh number nahi ban sakta.","print(repr(x)) se asal value dekho. Input ke liye ehtiyat se convert karo: int() sirf '250' jaisi digit text par chalta hai."],
hi:["Value ki kisam galat","Type theek hai magar value istemal ke layak nahi — mashhoor misaal int('hello'): jo text number nahi, woh number nahi ban sakta.","print(repr(x)) se asal value dekho. Input ke liye savdhani se convert karo: int() sirf '250' jaisi digit text par chalta hai."]},
type:{en:["Type mismatch","You mixed types that do not work together — for example adding text and a number ('5' + 5), or calling something that is not a function.","Convert first: int('5') + 5, or str(5) for text. print(type(x)) shows what each value really is."],
ur:["Type ka takrao","Aap ne aisi types mila dein jo sath nahi chaltin — masalan text aur number jodna ('5' + 5).","Pehle convert karo: int('5') + 5, ya text ke liye str(5). print(type(x)) har value ki asal type batata hai."],
hi:["Type ka takrao","Aapne aisi types mila dein jo saath nahi chaltin — jaise text aur number jodna ('5' + 5).","Pehle convert karo: int('5') + 5, ya text ke liye str(5). print(type(x)) har value ki asal type batata hai."]},
sqltable:{en:["Table not found (SQL)","The table name in your query does not exist in this sample database. Available tables: employees and orders.","Check the spelling after FROM/JOIN. Try: SELECT * FROM employees;"],
ur:["Table nahi mila (SQL)","Query mein likha table is sample database mein hai nahi. Mojood tables: employees aur orders.","FROM/JOIN ke baad spelling check karo. Try karo: SELECT * FROM employees;"],
hi:["Table nahi mila (SQL)","Query mein likha table is sample database mein hai nahi. Maujood tables: employees aur orders.","FROM/JOIN ke baad spelling check karo. Try karo: SELECT * FROM employees;"]},
sqlcol:{en:["Column not found (SQL)","A column name in your query does not exist on that table — often a spelling mistake.","Run SELECT * FROM employees; to see the real column names, then copy the spelling exactly."],
ur:["Column nahi mila (SQL)","Query ka koi column us table par hai nahi — aksar spelling ki ghalti.","SELECT * FROM employees; chala kar asal column naam dekho, phir spelling bilkul waisi likho."],
hi:["Column nahi mila (SQL)","Query ka koi column us table par hai nahi — aksar spelling ki galti.","SELECT * FROM employees; chala kar asal column naam dekho, phir spelling bilkul waisi likho."]},
sqlsyntax:{en:["SQL syntax problem","The database could not read the query: a keyword, comma, quote or bracket is likely wrong or missing.","Read the query slowly left to right: SELECT columns FROM table WHERE condition; — text values need single quotes 'like this'."],
ur:["SQL syntax ki ghalti","Database query parh nahi saka: koi keyword, comma, quote ya bracket ghalat ya reh gaya.","Query aahista parho: SELECT columns FROM table WHERE condition; — text values par single quotes 'is tarah' lagte hain."],
hi:["SQL syntax ki galti","Database query padh nahi saka: koi keyword, comma, quote ya bracket galat ya reh gaya.","Query dheere padho: SELECT columns FROM table WHERE condition; — text values par single quotes 'is tarah' lagte hain."]},
timeout:{en:["Program ran too long","Your code did not finish in 5 seconds — usually a while loop whose condition never becomes false.","Check the loop: something inside must change the condition, e.g. count += 1, so the loop can end."],
ur:["Program bohat dair chala","Code 5 second mein khatam nahi hua — aksar while loop ki shart kabhi false nahi hoti.","Loop check karo: andar kuch aisa hona chahiye jo shart badle, masalan count += 1, taake loop ruk sake."],
hi:["Program bahut der chala","Code 5 second mein khatam nahi hua — aksar while loop ki shart kabhi false nahi hoti.","Loop check karo: andar kuch aisa hona chahiye jo shart badle, jaise count += 1, taaki loop ruk sake."]}};
function decodeError(lang,errText){
 if(!errText)return null;const s=String(errText);
 for(const [re,key] of ERR_RULES){if(lang==="sql"?!key.startsWith("sql")&&key!=="timeout":key.startsWith("sql"))continue;
  if(re.test(s)){const L=uiLang();
  const a=ERR_TEXT[key][L]||ERR_TEXT[key].en;
  return {key,title:a[0],explain:a[1],fix:a[2]}}}
 return null;
}
function showFriendError(outEl,lang,errText){
 if(!outEl)return;const old=$(".friend-error",outEl);if(old)old.remove();
 const d=decodeError(lang,errText);if(!d)return;
 const div=document.createElement("div");div.className="friend-error";
 div.innerHTML="<b>"+esc(t("friend"))+": "+esc(d.title)+"</b><p><span>"+esc(t("likely"))+":</span> "+esc(d.explain)+"</p><p><span>"+esc(t("fix"))+":</span> "+esc(d.fix)+"</p>";
 outEl.appendChild(div);
}
/* ---------- phone code-keyboard toolbar + fill-in-the-blank ---------- */
const BLANKS={
python:'# Fill each ___ then press Run\nname = ___\nage = ___\nprint("I am", name, "and I am", age, "years old")\nfor i in range(___):\n    print("Count:", i)',
javascript:'// Fill each ___ then press Run\nconst name = ___;\nconst age = ___;\nconsole.log("I am", name, "and I am", age);\nfor (let i = 0; i < ___; i++) {\n  console.log("Count:", i);\n}',
html:'<h1 style="font-family:sans-serif;color:___">___</h1>\n<p style="font-family:sans-serif">My hobby is ___.</p>',
sql:"-- Fill each ___ then press Run\nSELECT name, salary\nFROM ___\nWHERE salary > ___\nORDER BY salary DESC;"};
function insertAtCursor(ta,text,back){
 const s=ta.selectionStart,e=ta.selectionEnd;
 ta.setRangeText(text,s,e,"end");
 if(back)ta.setSelectionRange(s+text.length-back,s+text.length-back);
 ta.focus();ta.dispatchEvent(new Event("input"));
}
function addToolbar(root,ed){
 if($(".code-keys",root))return;
 const ta=ed.ta;
 ta.setAttribute("autocorrect","off");ta.setAttribute("autocapitalize","off");
 ta.setAttribute("spellcheck","false");ta.setAttribute("autocomplete","off");
 const pairs={"(":")","[":"]","{":"}",'"':'"',"'":"'"};
 const keys=["⇥ Tab","(",")","[","]","{","}",":",";","=","<",">","+","-","*","/","%",'"',"'","#","_",".",",","↵"];
 const bar=document.createElement("div");bar.className="code-keys";bar.setAttribute("aria-label","Code symbol keys");
 bar.innerHTML=keys.map(k=>'<button type="button" data-key="'+esc(k).replace(/"/g,"&quot;")+'">'+esc(k)+"</button>").join("")
  +'<button type="button" class="keys-run" data-keys-run>'+esc(t("run"))+"</button>";
 const out=$(".out",root);root.insertBefore(bar,out||null);
 bar.addEventListener("click",e=>{
  const rb=e.target.closest("[data-keys-run]");
  if(rb){const b=$("[data-run]",root);if(b)b.click();return}
  const btn=e.target.closest("[data-key]");if(!btn)return;
  const k=btn.dataset.key;
  if(k.startsWith("⇥"))insertAtCursor(ta,ed.lang==="python"?"    ":"  ");
  else if(k==="↵")insertAtCursor(ta,"\n");
  else if(pairs[k])insertAtCursor(ta,k+pairs[k],1);
  else insertAtCursor(ta,k);
 });
 /* fill-in-the-blank button in the IDE bar */
 const ideBar=$(".ide-bar",root);
 if(ideBar&&! $("[data-blank]",root)){
  const bb=document.createElement("button");bb.type="button";bb.dataset.blank="1";bb.textContent=t("blank");
  const run=$("[data-run]",root);ideBar.insertBefore(bb,run||null);
  bb.addEventListener("click",()=>{ta.value=BLANKS[ed.lang]||BLANKS.python;
   ta.dispatchEvent(new Event("input"));const i=ta.value.indexOf("___");
   ta.focus();if(i>=0)ta.setSelectionRange(i,i+3);
   if(ta.scrollIntoView)ta.scrollIntoView({behavior:"smooth",block:"center"})});
 }
}
/* ---------- share progress + install + hero canvas ---------- */
function shareText(){const done=Object.keys(store.get("cm_done",{})).length;
 const solved=Object.keys(store.get("cm_solved",{})).length;
 return "I am learning coding free on CodeMint — "+xp()+" XP, "+done+" lessons done, "+solved+" challenges solved. No sign-up, runs on your phone: "}
function paintShare(){
 const txt=encodeURIComponent(shareText()),url=encodeURIComponent(location.origin+"/");
 $$("[data-share-wa]").forEach(a=>a.href="https://wa.me/?text="+txt+url);
 $$("[data-share-tg]").forEach(a=>a.href="https://t.me/share/url?url="+url+"&text="+txt);
 $$("[data-share-x]").forEach(a=>a.href="https://twitter.com/intent/tweet?text="+txt+url);
}
let deferredInstall=null;
if(typeof window!=="undefined")window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();deferredInstall=e;
 $$("[data-install]").forEach(b=>b.style.display="")});
function heroCanvas(){
 const cv=$("#hero-canvas");if(!cv)return;
 if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;
 if(navigator.connection&&(navigator.connection.saveData||/2g/.test(navigator.connection.effectiveType||"")))return;
 const start=()=>{const ctx=cv.getContext("2d");let W,H,pts=[],run=true;
  const size=()=>{W=cv.width=cv.offsetWidth;H=cv.height=cv.offsetHeight;
   const n=Math.min(46,Math.floor(W/26));
   pts=Array.from({length:n},()=>({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.35,vy:(Math.random()-.5)*.35,r:Math.random()*1.8+.6}))};
  size();addEventListener("resize",size);
  new IntersectionObserver(en=>{run=en[0].isIntersecting}).observe(cv);
  (function frame(){requestAnimationFrame(frame);if(!run||document.hidden)return;
   ctx.clearRect(0,0,W,H);
   for(const p of pts){p.x+=p.vx;p.y+=p.vy;if(p.x<0||p.x>W)p.vx*=-1;if(p.y<0||p.y>H)p.vy*=-1;
    ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,7);ctx.fillStyle="rgba(52,211,153,.75)";ctx.fill()}
   ctx.strokeStyle="rgba(52,211,153,.14)";
   for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){
    const dx=pts[i].x-pts[j].x,dy=pts[i].y-pts[j].y;
    if(dx*dx+dy*dy<11000){ctx.beginPath();ctx.moveTo(pts[i].x,pts[i].y);ctx.lineTo(pts[j].x,pts[j].y);ctx.stroke()}}
  })()};
 if("requestIdleCallback"in window)requestIdleCallback(start,{timeout:2500});else setTimeout(start,900);
}
/* ---------- boot ---------- */
if(typeof document!=="undefined")document.addEventListener("DOMContentLoaded",()=>{
 paintXP();streak();
 const topWrap=$("header.top .wrap");
 if(topWrap&&!$(".lang-toggle")){const sp=document.createElement("span");sp.innerHTML=langToggleHTML();
  topWrap.insertBefore(sp.firstChild,$(".xp-pill",topWrap));
  $$(".lang-btn").forEach(b=>b.addEventListener("click",()=>{store.set("cm_lang",b.dataset.lang);applyLang()}))}
 if("serviceWorker"in navigator)navigator.serviceWorker.register("/sw.js").catch(()=>{});
 $$("[data-install]").forEach(b=>b.addEventListener("click",async()=>{
  if(deferredInstall){deferredInstall.prompt();await deferredInstall.userChoice;deferredInstall=null;b.style.display="none"}
  else b.textContent="Use your browser menu → Add to Home screen"}));
 heroCanvas();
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
 applyLang();
 window.CodeMint={runCode,gradeJS,gradePy,gradeSQL,addXP,xp,store,esc,wireIDE,decodeError,showFriendError,t,uiLang,applyLang};
});
if(typeof module!=="undefined"&&module.exports)module.exports={decodeError,I18N,ERR_TEXT,BLANKS};
})();
