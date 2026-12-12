#!/usr/bin/env python3
"""CodeMint static site generator."""
import json, os, html, shutil, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://codemint-lab.pages.dev"
BRAND = "CodeMint"
courses = json.load(open(f"{ROOT}/data/courses.json"))["courses"]
ch = json.load(open(f"{ROOT}/data/challenges.json"))
SPECS, SQLCH = ch["specs"], ch["sql"]
N_LESSONS = sum(len(c["lessons"]) for c in courses)
N_CH = len(SPECS) * 2 + len(SQLCH)
TODAY = datetime.date.today().isoformat()
urls = []

LANG_META = {
 "python": ("Python", "main.py", "#3776AB", "Py"),
 "javascript": ("JavaScript", "main.js", "#D9A400", "JS"),
 "html": ("HTML/CSS", "index.html", "#E34C26", "</>"),
 "sql": ("SQL", "query.sql", "#0E7C86", "SQL"),
}
EXAMPLES = {
 "python": [
  ("Hello, world", 'print("Hello, world!")\nname = "coder"\nprint(f"Welcome to CodeMint, {name}!")'),
  ("FizzBuzz", 'for i in range(1, 21):\n    if i % 15 == 0: print("FizzBuzz")\n    elif i % 3 == 0: print("Fizz")\n    elif i % 5 == 0: print("Buzz")\n    else: print(i)'),
  ("Fibonacci", 'a, b = 0, 1\nfor _ in range(12):\n    print(a, end=" ")\n    a, b = b, a + b'),
  ("Ask my name", 'name = input("What is your name? ")\nprint("Nice to meet you,", name)'),
 ],
 "javascript": [
  ("Hello, world", 'console.log("Hello, world!");\nconst name = "coder";\nconsole.log(`Welcome to CodeMint, ${name}!`);'),
  ("FizzBuzz", 'for (let i = 1; i <= 20; i++) {\n  if (i % 15 === 0) console.log("FizzBuzz");\n  else if (i % 3 === 0) console.log("Fizz");\n  else if (i % 5 === 0) console.log("Buzz");\n  else console.log(i);\n}'),
  ("Array magic", 'const nums = [5, 12, 8, 130, 44];\nconsole.log("big:", nums.filter(n => n > 10));\nconsole.log("doubled:", nums.map(n => n * 2));\nconsole.log("sum:", nums.reduce((a, b) => a + b, 0));'),
 ],
 "html": [
  ("My first page", '<h1 style="font-family:sans-serif;color:#00B761">Hello, world!</h1>\n<p style="font-family:sans-serif">I built this page in my browser.</p>\n<button onclick="alert(\'It works!\')" style="background:#00B761;color:#fff;border:0;padding:12px 22px;border-radius:10px;font-weight:700;cursor:pointer">Click me</button>'),
  ("Colour card", '<div style="font-family:sans-serif;max-width:320px;margin:30px auto;padding:26px;border-radius:18px;background:linear-gradient(135deg,#00B761,#0E7C86);color:#fff">\n  <h2 style="margin:0 0 8px">CodeMint Card</h2>\n  <p style="margin:0;opacity:.9">Edit the colours and text, then press Run.</p>\n</div>'),
 ],
 "sql": [
  ("All employees", "SELECT * FROM employees;"),
  ("Top earners", "SELECT name, dept, salary\nFROM employees\nWHERE salary > 70000\nORDER BY salary DESC;"),
  ("Average by department", "SELECT dept, COUNT(*) AS people, AVG(salary) AS avg_salary\nFROM employees\nGROUP BY dept;"),
  ("Who ordered what", "SELECT e.name, o.product, o.amount\nFROM employees e\nJOIN orders o ON o.employee_id = e.id\nORDER BY o.amount DESC;"),
 ],
}
STARTER = {k: v[0][1] for k, v in EXAMPLES.items()}

def esc(s): return html.escape(s, quote=True)

def ide(lang, code=None, examples=True, height=None):
    name, fname, color, _ = LANG_META[lang]
    code = STARTER[lang] if code is None else code
    ex = ""
    if examples and lang in EXAMPLES:
        opts = "".join(f'<option value="{esc(c)}">{esc(t)}</option>' for t, c in EXAMPLES[lang])
        ex = f'<select data-examples aria-label="Examples"><option value="">Examples…</option>{opts}</select>'
    preview = '<iframe class="preview" title="Live preview" sandbox="allow-scripts"></iframe>' if lang == "html" else ""
    return f'''<div class="ide" data-lang="{lang}">
<div class="ide-bar"><span class="dots"><i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i><i style="background:#28C840"></i></span>
<span class="fname">{fname}</span>{ex}
<button data-copy type="button">Copy</button><button data-share type="button">Share</button>
<button data-download type="button">Download</button>
<button class="run" data-run type="button">▶ Run</button></div>
<div class="ed"><div class="gutter">1</div><div class="codewrap"><pre aria-hidden="true"></pre>
<textarea spellcheck="false" aria-label="{name} code editor">{esc(code)}</textarea></div></div>
{preview}
<div class="out"><div class="lbl">Output</div><pre>Press ▶ Run to execute your {name} code.</pre></div>
</div>'''

def page(path, title, desc, body, schema=None, crumb=None):
    url = BASE + path
    urls.append(path)
    sch = f'<script type="application/ld+json">{json.dumps(schema)}</script>' if schema else ""
    cr = f'<div class="wrap"><p class="crumb">{crumb}</p></div>' if crumb else ""
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.svg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/app.css">{sch}
<!-- GA-ready: add gtag.js measurement ID here when property is created -->
</head><body>
<header class="top"><div class="wrap">
<a class="logo" href="/"><span class="mark">&lt;/&gt;</span>Code<em>Mint</em></a>
<nav class="main"><a href="/playground/">Playground</a><a href="/learn-python/">Python</a>
<a href="/learn-javascript/">JavaScript</a><a href="/learn-html-css/">HTML/CSS</a>
<a href="/learn-sql/">SQL</a><a href="/challenges/">Challenges</a><a href="/projects/">Projects</a></nav>
<span class="xp-pill">⚡ 0 XP</span></div></header>
{cr}{body}
<footer><div class="wrap"><div class="cols">
<div><a class="logo" href="/" style="color:#fff"><span class="mark">&lt;/&gt;</span>Code<em>Mint</em></a>
<p>Real code, running in your browser. Free courses, challenges and projects — no sign-up, nothing to install.</p></div>
<div><h4>Run code</h4><ul><li><a href="/python-online-compiler/">Python online compiler</a></li>
<li><a href="/javascript-playground/">JavaScript playground</a></li>
<li><a href="/html-editor/">HTML editor</a></li><li><a href="/sql-playground/">SQL playground</a></li></ul></div>
<div><h4>Learn</h4><ul><li><a href="/learn-python/">Learn Python free</a></li>
<li><a href="/learn-javascript/">Learn JavaScript</a></li><li><a href="/learn-html-css/">Learn HTML &amp; CSS</a></li>
<li><a href="/learn-sql/">Learn SQL</a></li></ul></div>
<div><h4>Practice</h4><ul><li><a href="/challenges/">Coding challenges</a></li>
<li><a href="/projects/">Guided projects</a></li><li><a href="/learn-coding-free/">Learn coding free</a></li>
<li><a href="/about/">About</a></li><li><a href="/privacy/">Privacy</a></li></ul></div>
</div><p style="margin-top:30px;font-size:14px">© 2026 CodeMint. Your code runs on your device — we never see it.</p>
</div></footer>
<script src="/assets/app.js"></script>
</body></html>'''
    out = os.path.join(ROOT, path.lstrip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(doc)

def faq_schema(pairs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}

def faq_html(pairs):
    return '<div class="faq">' + "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in pairs) + "</div>"

AD = '<div class="ad-slot" data-ad-ready="true">Advertisement</div>'

# ---------------- homepage ----------------
course_cards = ""
for c in courses:
    lang = {"python": "python", "javascript": "javascript", "html-css": "html", "sql": "sql"}[c["id"]]
    name, _, color, ic = LANG_META[lang]
    course_cards += f'''<a class="card" href="/learn-{c["id"]}/"><span class="ic" style="background:{color}">{ic}</span>
<h3>Learn {esc(c["title"])}</h3><p>{esc(c["tagline"])}</p>
<p style="margin-top:12px"><span class="tag">{len(c["lessons"])} lessons</span><span class="tag">Free</span><span class="tag">Certificate</span></p></a>'''

home = f'''
<div class="hero"><div class="wrap fade">
<h1>Learn to code by <span class="hl">actually coding</span> — right here.</h1>
<p class="lead">Real Python, JavaScript, HTML and SQL running in your browser. No sign-up, nothing to install. Write code, press Run, see it work.</p>
<div class="cta"><a class="btn" href="/playground/">▶ Start coding free</a>
<a class="btn ghost" href="/challenges/">Take a challenge</a></div>
<div class="stats">
<div><b>{N_LESSONS}</b><span>interactive lessons</span></div>
<div><b>{N_CH}</b><span>auto-graded challenges</span></div>
<div><b>4</b><span>languages that really run</span></div>
<div><b>$0</b><span>forever, no account</span></div>
</div></div></div>
<section><div class="wrap">
<h2 class="sec">Try it now — this editor is live</h2>
<p class="sub">Change the code and press Run. This is real Python executing on your device.</p>
{ide("python")}
</div></section>
<section class="soft"><div class="wrap">
<h2 class="sec">Free courses, lesson by lesson</h2>
<p class="sub">Every lesson has runnable code and a quiz. Progress and XP are saved on your device, and finishing a course earns a printable certificate.</p>
<div class="grid">{course_cards}</div>
{AD}
</div></section>
<section><div class="wrap">
<h2 class="sec">Practice until it clicks</h2>
<p class="sub">{N_CH} challenges with instant auto-grading in Python, JavaScript and SQL — hints when you are stuck, solutions after you try.</p>
<div class="grid">
<a class="card" href="/challenges/"><span class="ic" style="background:#6D28D9">⚔</span><h3>Coding challenges</h3><p>Easy to hard, graded by real test cases in your browser.</p></a>
<a class="card" href="/projects/"><span class="ic" style="background:#FFB300">🛠</span><h3>Guided projects</h3><p>Build a calculator, to-do app, quiz game and more, step by step.</p></a>
<a class="card" href="/playground/"><span class="ic" style="background:#00B761">&lt;/&gt;</span><h3>Playground</h3><p>Four languages, shareable links, download your code anytime.</p></a>
</div></div></section>
'''
page("/", "CodeMint — Learn Coding Free: Run Python, JavaScript, HTML & SQL Online",
     "Free in-browser coding platform: run Python, JavaScript, HTML/CSS and SQL instantly, take interactive courses, solve auto-graded challenges and build projects. No sign-up.",
     home, {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": BASE + "/"})

# ---------------- playground ----------------
tabs = "".join(f'<button data-tab="{l}" class="{"on" if l=="python" else ""}">{LANG_META[l][0]}</button>'
               for l in ["python", "javascript", "html", "sql"])
panels = "".join(f'<div data-panel="{l}" style="{"display:none" if l!="python" else ""}">{ide(l)}</div>'
                 for l in ["python", "javascript", "html", "sql"])
page("/playground/", "Online Code Playground — Run Python, JavaScript, HTML & SQL | CodeMint",
     "Free online code playground: write and run Python, JavaScript, HTML/CSS and SQL in your browser. Share code with a link, download files, no sign-up.",
     f'''<section><div class="wrap"><h1 class="page">Code playground</h1>
<p class="sub">Four real runtimes in one tab. Press <b>Ctrl+Enter</b> to run. Share sends a link with your exact code inside it.</p>
<div class="tabs">{tabs}</div>{panels}{AD}</div></section>''',
     crumb='<a href="/">Home</a> › Playground')

# ---------------- compiler SEO pages ----------------
COMPILERS = [
 ("python", "/python-online-compiler/", "Python Online Compiler — Run Python 3 Free in Your Browser",
  "Free Python online compiler: write and run Python 3 instantly in your browser with input() support, examples and shareable links. No installation, no sign-up.",
  [("Is this Python compiler really free?", "Yes. CodeMint runs Python on your own device using Pyodide, so there is no server cost and no account. Every feature is free."),
   ("Which Python version runs here?", "A current Python 3 release compiled to WebAssembly (Pyodide). Standard library modules like math, random and json work."),
   ("Can my program ask for input?", "Yes — input() opens a prompt so your program can read what you type."),
   ("Is my code uploaded anywhere?", "No. Your code executes locally in your browser tab and is never sent to a server.")]),
 ("javascript", "/javascript-playground/", "JavaScript Playground — Run JS Online Free with Console",
  "Free JavaScript playground with live console output. Test snippets, learn JS and share code by link — runs instantly in your browser, no sign-up.",
  [("How does the JavaScript runner work?", "Your code runs in a sandboxed frame and console.log output is captured below the editor, exactly like a browser console."),
   ("Can I use modern JavaScript?", "Yes — arrow functions, classes, template literals, destructuring and async/await all work in modern browsers."),
   ("Is it safe to run shared code?", "Code runs in an isolated sandbox without access to this page, and a 5-second limit stops infinite loops.")]),
 ("html", "/html-editor/", "HTML Editor Online — Live Preview HTML/CSS/JS Editor Free",
  "Free online HTML editor with instant live preview. Write HTML, CSS and JavaScript side by side and see the result as you run it. No sign-up.",
  [("Does the preview update live?", "Press Run and the preview below the editor renders your exact HTML, CSS and JavaScript."),
   ("Can I download my page?", "Yes — the Download button saves your code as an .html file you can open anywhere.")]),
 ("sql", "/sql-playground/", "SQL Playground — Run SQL Queries Online Free with Sample Data",
  "Free SQL playground with a real sample database (employees and orders). Practice SELECT, JOIN, GROUP BY and more with instant results. No sign-up.",
  [("Which SQL dialect is this?", "SQLite, running in your browser via sql.js. Standard SELECT, JOIN, GROUP BY, INSERT and UPDATE syntax works."),
   ("What tables can I query?", "employees (id, name, dept, salary, hired) and orders (id, employee_id, product, amount), pre-loaded with sample rows."),
   ("Can I change the data?", "Yes — INSERT, UPDATE and DELETE work for your session. Reload the page to reset the sample data.")]),
]
for lang, path, title, desc, faqs in COMPILERS:
    name = LANG_META[lang][0]
    body = f'''<section><div class="wrap"><h1 class="page">{esc(title.split("—")[0].strip())}</h1>
<p class="sub">{esc(desc)}</p>{ide(lang)}{AD}
<h2 class="sec" style="margin-top:36px">Questions, answered</h2>{faq_html(faqs)}
<p style="margin-top:26px">Ready to learn properly? <a href="/learn-{"html-css" if lang=="html" else lang}/">Start the free {name} course →</a>
or <a href="/challenges/">solve {name} challenges</a>.</p>
</div></section>'''
    page(path, title + " | CodeMint", desc, body, faq_schema(faqs),
         crumb=f'<a href="/">Home</a> › {name} compiler')

# ---------------- courses + lessons ----------------
COURSE_LANG = {"python": "python", "javascript": "javascript", "html-css": "html", "sql": "sql"}
for c in courses:
    cid, lang = c["id"], COURSE_LANG[c["id"]]
    name, _, color, ic = LANG_META[lang]
    cards = ""
    for i, les in enumerate(c["lessons"], 1):
        cards += f'''<a class="card" href="/learn-{cid}/{les["slug"]}/">
<span class="tag">Lesson {i}</span><span class="tag">{les.get("minutes",6)} min</span>
<h3>{esc(les["title"])}</h3><p>{esc(les.get("task",""))[:110]}</p></a>'''
    body = f'''<section><div class="wrap">
<h1 class="page">Learn {esc(c["title"])} free</h1>
<p class="sub">{esc(c["tagline"])} {len(c["lessons"])} interactive lessons — every one runs real code in your browser, with a quiz and XP.</p>
<div id="course-progress"></div>
<div class="grid">{cards}</div>{AD}
<div id="cert-zone"></div>
</div></section>
<script>
document.addEventListener("DOMContentLoaded",()=>{{
 const done=JSON.parse(localStorage.getItem("cm_done")||"{{}}");
 const total={len(c["lessons"])};
 const mine=Object.keys(done).filter(k=>k.startsWith("{cid}/")).length;
 const pct=Math.round(mine/total*100);
 document.getElementById("course-progress").innerHTML=
  '<p style="font-weight:800;margin:0">Your progress: '+mine+' / '+total+' lessons ('+pct+'%)</p>'+
  '<div class="progress"><i style="width:'+pct+'%"></i></div>';
 if(mine>=total){{
  document.getElementById("cert-zone").innerHTML=
  '<div class="cert"><p style="letter-spacing:2px;font-weight:800;color:#4A5A51">CERTIFICATE OF COMPLETION</p>'+
  '<h2>{esc(c["title"])} Course</h2><p>This certifies that</p>'+
  '<p class="name" id="cert-name">Your Name</p>'+
  '<p>completed all '+total+' lessons of the CodeMint {esc(c["title"])} course.</p>'+
  '<p style="color:#4A5A51;font-size:14px">Self-issued by CodeMint on completion of the free course. It records your learning; it is not an accredited qualification.</p>'+
  '<p><input id="cert-input" placeholder="Type your name" style="padding:11px 15px;border:2px solid #DCE8E0;border-radius:11px;font-size:16px"> '+
  '<button class="btn small" onclick="document.getElementById(\\'cert-name\\').textContent=document.getElementById(\\'cert-input\\').value||\\'Your Name\\';window.print()">Print certificate</button></p></div>';
 }}
}});
</script>'''
    page(f"/learn-{cid}/", f"Learn {c['title']} Free — Interactive Course with Runnable Code | CodeMint",
         f"Free {c['title']} course: {len(c['lessons'])} interactive lessons with in-browser code, quizzes, XP and a completion certificate. No sign-up.",
         body, crumb=f'<a href="/">Home</a> › Learn {esc(c["title"])}')

    for i, les in enumerate(c["lessons"]):
        side = "".join(
            f'<a href="/learn-{cid}/{l["slug"]}/" class="{"on" if l["slug"]==les["slug"] else ""}">'
            f'<span data-done-mark="{cid}/{l["slug"]}"></span>{j}. {esc(l["title"])}</a>'
            for j, l in enumerate(c["lessons"], 1))
        quiz = ""
        for q in les.get("quiz", []):
            opts = "".join(f"<label><input type='radio' name='q{id(q)}'> {esc(o)}</label>" for o in q["options"])
            quiz += f'<div class="q" data-answer="{q["answer"]}"><p style="font-weight:800">{esc(q["q"])}</p>{opts}<p class="why">{esc(q.get("why",""))}</p></div>'
        prev = c["lessons"][i-1] if i > 0 else None
        nxt = c["lessons"][i+1] if i+1 < len(c["lessons"]) else None
        nav = '<div style="display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-top:30px">'
        nav += f'<a class="btn ghost small" href="/learn-{cid}/{prev["slug"]}/">← {esc(prev["title"])}</a>' if prev else "<span></span>"
        nav += f'<a class="btn small" href="/learn-{cid}/{nxt["slug"]}/">{esc(nxt["title"])} →</a>' if nxt else f'<a class="btn small" href="/learn-{cid}/">Finish course 🎓</a>'
        nav += "</div>"
        body = f'''<section><div class="wrap"><div class="lesson">
<aside class="side"><h4>{esc(c["title"])} course</h4>{side}</aside>
<article>
<h1 class="page">{esc(les["title"])}</h1>
<p><span class="tag">Lesson {i+1} of {len(c["lessons"])}</span><span class="tag">{les.get("minutes",6)} min</span><span class="tag">+20 XP</span></p>
<div class="prose">{les["body"]}</div>
<h3 style="margin-top:30px">Try it yourself</h3>
{ide(lang, les.get("code",""), examples=False)}
<div class="taskbox"><b>Your task:</b> {esc(les.get("task",""))}</div>
<div class="quiz"><h3>Quick check</h3>{quiz}</div>
<p><button class="btn" data-lesson-done data-course="{cid}" data-slug="{les["slug"]}">Mark lesson complete</button></p>
{nav}{AD}
</article></div></div></section>
<script>document.addEventListener("DOMContentLoaded",()=>{{
 const done=JSON.parse(localStorage.getItem("cm_done")||"{{}}");
 document.querySelectorAll("[data-done-mark]").forEach(el=>{{
  if(done[el.dataset.doneMark])el.innerHTML='<span class="done">✓</span> ';}});
}});</script>'''
        page(f"/learn-{cid}/{les['slug']}/", f"{les['title']} — Learn {c['title']} | CodeMint",
             f"{les['title']}: free interactive {c['title']} lesson with runnable code and quiz. {les.get('task','')[:100]}",
             body, crumb=f'<a href="/">Home</a> › <a href="/learn-{cid}/">Learn {esc(c["title"])}</a> › {esc(les["title"])}')

# ---------------- challenges ----------------
ch_body = f'''<section><div class="wrap">
<h1 class="page">Coding challenges</h1>
<p class="sub">{N_CH} auto-graded challenges. Your solution runs against real test cases in your browser — pass them all to earn XP. Hints are free; solutions unlock after your first attempt.</p>
<div class="tabs" id="ch-filters">
<button data-f="all" class="on">All</button><button data-f="python">Python</button>
<button data-f="javascript">JavaScript</button><button data-f="sql">SQL</button>
<button data-f="Easy">Easy</button><button data-f="Medium">Medium</button><button data-f="Hard">Hard</button>
</div>
<div id="ch-list" class="grid"><p>Loading challenges…</p></div>
<div id="ch-detail" style="display:none"></div>
{AD}</div></section>
<script>
window.addEventListener("load",async()=>{{
 const CM=window.CodeMint, list=document.getElementById("ch-list"), det=document.getElementById("ch-detail");
 const data=await (await fetch("/data/challenges.json")).json();
 const items=[];
 data.specs.forEach(s=>{{items.push({{...s,lang:"python"}});items.push({{...s,lang:"javascript"}})}});
 data.sql.forEach(s=>items.push({{...s,lang:"sql"}}));
 const solved=CM.store.get("cm_solved",{{}});
 function render(f){{
  list.innerHTML=items.filter(i=>f==="all"||i.lang===f||i.level===f).map((i,idx)=>
   '<a class="card" href="#" data-open="'+items.indexOf(i)+'"><span class="tag '+i.level.toLowerCase()+'">'+i.level+'</span>'+
   '<span class="tag">'+i.lang+'</span>'+(i.topic?'<span class="tag">'+CM.esc(i.topic)+'</span>':"")+
   '<h3>'+CM.esc(i.title)+(solved[i.lang+"/"+i.id]?" ✓":"")+'</h3><p>'+CM.esc(i.prompt.slice(0,110))+'…</p></a>').join("");
  list.querySelectorAll("[data-open]").forEach(a=>a.addEventListener("click",e=>{{e.preventDefault();open(items[+a.dataset.open])}}));
 }}
 document.querySelectorAll("#ch-filters button").forEach(b=>b.addEventListener("click",()=>{{
  document.querySelectorAll("#ch-filters button").forEach(x=>x.classList.toggle("on",x===b));render(b.dataset.f)}}));
 function open(it){{
  det.style.display="";list.style.display="none";
  const starter=it.lang==="sql"?it.starter:it[it.lang==="python"?"py":"js"].starter;
  const solution=it.lang==="sql"?it.solution:it[it.lang==="python"?"py":"js"].solution;
  const fname={{python:"solution.py",javascript:"solution.js",sql:"query.sql"}}[it.lang];
  det.innerHTML='<p><a href="#" id="ch-back">← All challenges</a></p><h2 class="sec">'+CM.esc(it.title)+'</h2>'+
   '<p><span class="tag '+it.level.toLowerCase()+'">'+it.level+'</span><span class="tag">'+it.lang+'</span></p>'+
   '<p style="font-size:17px">'+CM.esc(it.prompt)+'</p>'+
   '<div class="ide" data-lang="'+it.lang+'"><div class="ide-bar"><span class="fname">'+fname+'</span>'+
   '<button type="button" id="ch-hint">Hint</button><button type="button" id="ch-sol" disabled>Solution (try first)</button>'+
   '<button class="run" type="button" id="ch-grade">✓ Check my solution</button></div>'+
   '<div class="ed"><div class="gutter">1</div><div class="codewrap"><pre aria-hidden="true"></pre>'+
   '<textarea spellcheck="false" aria-label="Your solution"></textarea></div></div>'+
   '<div class="out"><div class="lbl">Test results</div><pre>Write your solution, then press Check.</pre></div></div>'+
   '<div id="ch-extra"></div>';
  const ed=CM.wireIDE(det.querySelector(".ide"));ed.ta.value=starter;ed.ta.dispatchEvent(new Event("input"));
  const out=det.querySelector(".out"),extra=document.getElementById("ch-extra");
  document.getElementById("ch-back").addEventListener("click",e=>{{e.preventDefault();det.style.display="none";list.style.display="";render("all")}});
  document.getElementById("ch-hint").addEventListener("click",()=>{{
   extra.innerHTML='<div class="taskbox"><b>Hint:</b> '+CM.esc(it.hint)+'</div>'}});
  document.getElementById("ch-sol").addEventListener("click",()=>{{
   extra.innerHTML='<div class="quiz"><h3>One possible solution</h3><pre style="background:#0D1512;color:#E6F2EA;padding:16px;border-radius:12px;overflow:auto">'+CM.esc(solution)+'</pre></div>'}});
  document.getElementById("ch-grade").addEventListener("click",async ev=>{{
   ev.target.disabled=true;ev.target.textContent="Grading…";
   document.getElementById("ch-sol").disabled=false;
   const pre=out.querySelector("pre");pre.className="";pre.textContent="Running tests…";
   let pass=false,lines=[];
   if(it.lang==="sql"){{
     const r=await CM.gradeSQL(ed.ta.value,it.expected,out);pass=r.pass;
     lines=[r.err?("❌ "+r.err):(pass?"✅ Correct — rows match exactly.":"❌ Rows do not match the expected result yet.")];
     if(r.html)lines.push("Your result is shown in the table below.");
     pre.textContent=lines.join("\\n");if(r.html)pre.innerHTML+=r.html;
   }}else{{
     const res=it.lang==="javascript"?await CM.gradeJS(ed.ta.value,it.tests):await CM.gradePy(ed.ta.value,it.tests,out);
     pass=res.every(r=>r.pass);
     lines=res.map((r,i)=>(r.pass?"✅":"❌")+" Test "+(i+1)+": solve("+r.args.map(a=>JSON.stringify(a)).join(", ")+") → "+
       (r.err?("error: "+r.err):JSON.stringify(r.got))+(r.pass?"":" (expected "+JSON.stringify(r.exp)+")"));
     pre.textContent=lines.join("\\n")+"\\n\\n"+(pass?"🎉 All tests passed!":"Keep going — fix the failing tests.");
     if(!pass)pre.className="err";
   }}
   if(pass&&!solved[it.lang+"/"+it.id]){{solved[it.lang+"/"+it.id]=1;CM.store.set("cm_solved",solved);
     CM.addXP(it.level==="Hard"?50:it.level==="Medium"?30:15)}}
   ev.target.disabled=false;ev.target.textContent="✓ Check my solution";
   det.scrollIntoView({{behavior:"smooth"}});
  }});
  det.scrollIntoView({{behavior:"smooth"}});
 }}
 render("all");
}});
</script>'''
page("/challenges/", f"Coding Challenges — {N_CH} Auto-Graded Python, JavaScript & SQL Problems | CodeMint",
     f"Solve {N_CH} free coding challenges with instant auto-grading in Python, JavaScript and SQL. Hints, solutions and XP — no sign-up.",
     ch_body, crumb='<a href="/">Home</a> › Challenges')

# ---------------- projects ----------------
PROJECTS = [
 ("calculator", "Calculator App", "html", "Build a working calculator with buttons, display and keyboard support.",
  ["Create the display and button grid with HTML.", "Style it with CSS grid so every button lines up.", "Wire clicks in JavaScript and evaluate safely."],
  """<div style="font-family:sans-serif;max-width:300px;margin:24px auto;background:#0B120E;padding:20px;border-radius:20px">
<div id="d" style="background:#122019;color:#8FE3B4;font-size:34px;text-align:right;padding:16px;border-radius:12px;min-height:74px;font-family:monospace">0</div>
<div id="g" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:14px"></div></div>
<script>
let cur="0";const d=document.getElementById("d"),g=document.getElementById("g");
"789/456*123-0.=+C".split("").forEach(k=>{const b=document.createElement("button");b.textContent=k;
b.style.cssText="padding:16px 0;font-size:19px;font-weight:700;border:0;border-radius:11px;cursor:pointer;background:"+(k==="="?"#00B761;color:#fff":"#1B2B21;color:#DFF2E6");
b.onclick=()=>{if(k==="C")cur="0";else if(k==="="){try{cur=String(Function("return "+cur)())}catch(e){cur="Error"}}
else cur=cur==="0"||cur==="Error"?k:cur+k;d.textContent=cur};g.appendChild(b)});
</script>"""),
 ("todo-app", "To-Do List App", "html", "Add, complete and delete tasks — saved in your browser.",
  ["Build the input and list.", "Add tasks on button click and Enter.", "Toggle done, delete, and persist with localStorage."],
  """<div style="font-family:sans-serif;max-width:420px;margin:24px auto;padding:8px">
<h2 style="color:#00B761">My Tasks</h2>
<div style="display:flex;gap:8px"><input id="t" placeholder="New task…" style="flex:1;padding:12px;border:2px solid #DCE8E0;border-radius:11px;font-size:16px">
<button id="add" style="background:#00B761;color:#fff;border:0;padding:12px 20px;border-radius:11px;font-weight:800;cursor:pointer">Add</button></div>
<ul id="list" style="list-style:none;padding:0"></ul></div>
<script>
let tasks=JSON.parse(localStorage.getItem("todo")||"[]");
const list=document.getElementById("list"),t=document.getElementById("t");
function draw(){list.innerHTML="";tasks.forEach((x,i)=>{const li=document.createElement("li");
li.style.cssText="display:flex;gap:10px;align-items:center;background:#F2F7F4;padding:12px 15px;border-radius:11px;margin:9px 0";
li.innerHTML='<input type="checkbox" '+(x.done?"checked":"")+'> <span style="flex:1;'+(x.done?"text-decoration:line-through;opacity:.55":"")+'">'+x.text+'</span>';
const del=document.createElement("button");del.textContent="✕";del.style.cssText="border:0;background:none;color:#E02424;font-weight:900;cursor:pointer";
del.onclick=()=>{tasks.splice(i,1);save()};li.querySelector("input").onchange=e=>{x.done=e.target.checked;save()};
li.appendChild(del);list.appendChild(li)});localStorage.setItem("todo",JSON.stringify(tasks))}
function save(){draw()}
document.getElementById("add").onclick=()=>{if(t.value.trim()){tasks.push({text:t.value.trim(),done:false});t.value="";draw()}};
t.onkeydown=e=>{if(e.key==="Enter")document.getElementById("add").click()};draw();
</script>"""),
 ("quiz-game", "Quiz Game", "html", "A scored multiple-choice quiz with instant feedback.",
  ["Store questions as data.", "Render one question at a time.", "Track score and show a result screen."],
  """<div style="font-family:sans-serif;max-width:480px;margin:24px auto;padding:8px" id="app"></div>
<script>
const Q=[{q:"What does HTML stand for?",o:["HyperText Markup Language","HighText Machine Language","Hyperlink Text Mode"],a:0},
{q:"Which symbol starts a Python comment?",o:["//","#","<!--"],a:1},
{q:"What is 7 × 8?",o:["54","56","64"],a:1}];
let i=0,score=0;const app=document.getElementById("app");
function draw(){if(i>=Q.length){app.innerHTML="<h2 style='color:#00B761'>You scored "+score+" / "+Q.length+"</h2><button onclick='location.reload()' style='background:#00B761;color:#fff;border:0;padding:12px 22px;border-radius:11px;font-weight:800;cursor:pointer'>Play again</button>";return}
const q=Q[i];app.innerHTML="<p style='color:#4A5A51;font-weight:700'>Question "+(i+1)+" of "+Q.length+"</p><h2>"+q.q+"</h2>"+
q.o.map((o,j)=>"<button data-j='"+j+"' style='display:block;width:100%;text-align:left;padding:14px 16px;margin:9px 0;border:2px solid #DCE8E0;border-radius:12px;background:#fff;font-size:16px;font-weight:600;cursor:pointer'>"+o+"</button>").join("");
app.querySelectorAll("button").forEach(b=>b.onclick=()=>{if(+b.dataset.j===q.a)score++;i++;draw()})}
draw();
</script>"""),
 ("password-generator", "Password Generator", "javascript", "Generate strong random passwords with options you control.",
  ["Build a character pool.", "Pick random characters securely.", "Add length and symbol options."],
  """function generatePassword(length = 16, symbols = true) {
  let pool = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  if (symbols) pool += "!@#$%^&*()-_=+";
  let out = "";
  const rnd = new Uint32Array(length);
  crypto.getRandomValues(rnd);
  for (let i = 0; i < length; i++) out += pool[rnd[i] % pool.length];
  return out;
}
for (let i = 0; i < 5; i++) console.log(generatePassword(16));
console.log("No symbols:", generatePassword(12, false));"""),
 ("tip-calculator", "Tip Calculator", "python", "Split a bill fairly, including tip, in Python.",
  ["Read the bill, tip percent and people.", "Compute tip and total.", "Print a clean summary."],
  '''def split_bill(bill, tip_percent, people):
    tip = bill * tip_percent / 100
    total = bill + tip
    return tip, total, total / people

tip, total, each = split_bill(2400, 10, 4)
print(f"Tip:        Rs {tip:,.0f}")
print(f"Total:      Rs {total:,.0f}")
print(f"Each pays:  Rs {each:,.0f}")'''),
 ("number-guessing", "Number Guessing Game", "python", "The computer picks a number — can you find it?",
  ["Pick a random number 1–100.", "Loop until the guess is right.", "Give higher/lower hints and count tries."],
  '''import random

secret = random.randint(1, 100)
tries = 0
print("I picked a number between 1 and 100.")
while True:
    guess = int(input("Your guess: "))
    tries += 1
    if guess < secret:
        print("Too low — go higher!")
    elif guess > secret:
        print("Too high — go lower!")
    else:
        print(f"🎉 Correct in {tries} tries!")
        break'''),
 ("countdown-timer", "Countdown Timer", "html", "A visual countdown with start, pause and reset.",
  ["Build the display and controls.", "Use setInterval to tick every second.", "Handle finish state and sound-free alert."],
  """<div style="font-family:sans-serif;text-align:center;margin:36px auto">
<div id="t" style="font-size:84px;font-weight:900;color:#0B120E;font-family:monospace">01:00</div>
<button id="s" style="background:#00B761;color:#fff;border:0;padding:13px 28px;border-radius:12px;font-weight:800;font-size:17px;cursor:pointer">Start</button>
<button id="r" style="background:#F2F7F4;border:2px solid #DCE8E0;padding:13px 24px;border-radius:12px;font-weight:800;font-size:17px;cursor:pointer">Reset</button></div>
<script>
let left=60,timer=null;const t=document.getElementById("t"),s=document.getElementById("s");
const fmt=()=>t.textContent=String(Math.floor(left/60)).padStart(2,"0")+":"+String(left%60).padStart(2,"0");
s.onclick=()=>{if(timer){clearInterval(timer);timer=null;s.textContent="Resume";return}
s.textContent="Pause";timer=setInterval(()=>{left--;fmt();
if(left<=0){clearInterval(timer);timer=null;t.textContent="Done! 🎉";s.textContent="Start";left=60}},1000)};
document.getElementById("r").onclick=()=>{clearInterval(timer);timer=null;left=60;fmt();s.textContent="Start"};
</script>"""),
 ("expense-tracker", "Expense Tracker", "python", "Track spending by category and find your biggest leak.",
  ["Store expenses as dictionaries.", "Total per category.", "Report the top category."],
  '''expenses = [
    {"item": "Groceries", "cat": "Food", "amount": 4500},
    {"item": "Bus pass", "cat": "Transport", "amount": 2000},
    {"item": "Lunch", "cat": "Food", "amount": 800},
    {"item": "Book", "cat": "Learning", "amount": 1500},
    {"item": "Taxi", "cat": "Transport", "amount": 600},
]
totals = {}
for e in expenses:
    totals[e["cat"]] = totals.get(e["cat"], 0) + e["amount"]
for cat, amt in sorted(totals.items(), key=lambda x: -x[1]):
    print(f"{cat:<12} Rs {amt:,}")
print("TOTAL        Rs", f"{sum(totals.values()):,}")
print("Biggest:", max(totals, key=totals.get))'''),
]
pcards = "".join(f'''<a class="card" href="/projects/{slug}/"><span class="ic" style="background:{LANG_META[lang][2]}">{LANG_META[lang][3]}</span>
<h3>{esc(title)}</h3><p>{esc(desc)}</p><p style="margin-top:12px"><span class="tag">{LANG_META[lang][0]}</span><span class="tag">Guided</span></p></a>'''
                 for slug, title, lang, desc, steps, code in PROJECTS)
page("/projects/", "Coding Projects for Beginners — Build Real Apps in Your Browser | CodeMint",
     "Guided beginner coding projects with starter code that runs instantly: calculator, to-do app, quiz game, password generator and more. Free, no sign-up.",
     f'''<section><div class="wrap"><h1 class="page">Guided projects</h1>
<p class="sub">Real, working starter code for every project. Run it, break it, make it yours — then download it.</p>
<div class="grid">{pcards}</div>{AD}</div></section>''',
     crumb='<a href="/">Home</a> › Projects')
for slug, title, lang, desc, steps, code in PROJECTS:
    steps_html = "".join(f"<li>{esc(s)}</li>" for s in steps)
    page(f"/projects/{slug}/", f"{title} Project — Build It in Your Browser | CodeMint",
         f"{desc} Guided {LANG_META[lang][0]} project with runnable starter code, free on CodeMint.",
         f'''<section><div class="wrap"><h1 class="page">{esc(title)}</h1>
<p class="sub">{esc(desc)}</p>
<h2 class="sec">Build plan</h2><ol style="font-size:17px">{steps_html}</ol>
<h2 class="sec" style="margin-top:34px">Starter code — press Run</h2>
{ide(lang, code, examples=False)}
<p style="margin-top:22px">Finished? <a href="/challenges/">Sharpen up with challenges →</a></p>{AD}
</div></section>''', crumb=f'<a href="/">Home</a> › <a href="/projects/">Projects</a> › {esc(title)}')

# ---------------- SEO / info pages ----------------
learn_faqs = [("Can I really learn coding free here?", "Yes. All courses, challenges, projects and code runners on CodeMint are free with no account. Your code runs on your device."),
 ("Which language should a beginner learn first?", "Python for general programming and data, HTML/CSS if you want to build web pages, JavaScript for interactive websites, SQL for working with data."),
 ("Do I need to install anything?", "No. Everything runs in your browser tab, including a real Python interpreter and a real SQL database."),
 ("Do I get a certificate?", "Finishing a course unlocks a printable CodeMint certificate of completion. It is self-issued and records your learning; it is not an accredited qualification.")]
page("/learn-coding-free/", "Learn Coding Free Online — Courses, Challenges & Projects | CodeMint",
     "Learn coding free with interactive Python, JavaScript, HTML/CSS and SQL courses, auto-graded challenges and guided projects. Real code in your browser, no sign-up.",
     f'''<section><div class="wrap"><h1 class="page">Learn coding free — by writing real code</h1>
<p class="sub">Most sites make you watch first and code later. CodeMint flips it: {N_LESSONS} lessons with runnable code in every one, {N_CH} auto-graded challenges, and guided projects — all free, all in your browser.</p>
<div class="grid">{course_cards}</div>{AD}
<h2 class="sec">Questions, answered</h2>{faq_html(learn_faqs)}</div></section>''',
     faq_schema(learn_faqs), crumb='<a href="/">Home</a> › Learn coding free')

page("/about/", "About CodeMint — Real Code in Your Browser",
     "CodeMint is a free coding platform where Python, JavaScript, HTML/CSS and SQL really run in your browser, with courses, challenges and projects.",
     f'''<section><div class="wrap"><h1 class="page">About CodeMint</h1>
<p class="sub">CodeMint exists for one reason: learning to code should start with running code, not installing tools or creating accounts.</p>
<div class="prose"><p>Every editor on this site is real. Python runs through Pyodide (CPython compiled to WebAssembly), SQL runs on a genuine SQLite database via sql.js, JavaScript runs in a sandboxed frame with a live console, and HTML renders in a live preview. Your code executes on your own device — it is never uploaded.</p>
<p>The platform currently offers {N_LESSONS} interactive lessons across four courses, {N_CH} auto-graded challenges, and {len(PROJECTS)} guided projects. Progress, XP and streaks are stored locally in your browser.</p>
<p>Certificates are self-issued records of course completion, clearly labelled as such. Counts on this site are exact — if we say {N_CH} challenges, there are {N_CH} challenges.</p></div>
</div></section>''', crumb='<a href="/">Home</a> › About')

page("/privacy/", "Privacy — CodeMint",
     "CodeMint privacy: your code runs locally, progress is stored in your browser, no account is required.",
     '''<section><div class="wrap"><h1 class="page">Privacy</h1><div class="prose">
<p><b>Your code stays yours.</b> All code you write on CodeMint executes locally in your browser. It is never sent to our servers.</p>
<p><b>No account.</b> We do not ask for your name, email or password. Progress, XP, streaks and solved challenges are stored in your browser's local storage and can be cleared anytime from your browser settings.</p>
<p><b>Shared links.</b> The Share button encodes your code inside the link itself. Anyone with the link can read that code — share thoughtfully.</p>
<p><b>Analytics &amp; ads.</b> This site may use privacy-respecting analytics and advertising slots to stay free. Ad partners may set cookies; you can block them in your browser without losing any feature.</p>
</div></div></section>''', crumb='<a href="/">Home</a> › Privacy')

# 404 + assets + sitemap
open(f"{ROOT}/404.html", "w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<title>Page not found — CodeMint</title><link rel="stylesheet" href="/assets/app.css"></head>
<body><section><div class="wrap" style="text-align:center;padding:70px 0">
<h1 class="page">404 — this page didn't compile</h1>
<p class="sub" style="margin:0 auto 26px">The page you wanted does not exist. The playground does.</p>
<a class="btn" href="/playground/">▶ Open the playground</a></div></section></body></html>''')
open(f"{ROOT}/assets/logo.svg", "w").write(
 '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#00B761"/>'
 '<text x="32" y="43" font-family="monospace" font-size="27" font-weight="bold" fill="#fff" text-anchor="middle">&lt;/&gt;</text></svg>')
open(f"{ROOT}/assets/og.svg", "w").write(
 '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#0B120E"/>'
 '<rect x="80" y="90" width="110" height="110" rx="26" fill="#00B761"/>'
 '<text x="135" y="165" font-family="monospace" font-size="52" font-weight="bold" fill="#fff" text-anchor="middle">&lt;/&gt;</text>'
 '<text x="80" y="320" font-family="sans-serif" font-size="92" font-weight="900" fill="#fff">CodeMint</text>'
 '<text x="80" y="400" font-family="sans-serif" font-size="40" fill="#8FE3B4">Learn to code by actually coding.</text>'
 '<text x="80" y="470" font-family="monospace" font-size="32" fill="#C9D8CE">Python · JavaScript · HTML · SQL — free, in your browser</text></svg>')
open(f"{ROOT}/_headers", "w").write(
 "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
 "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/assets/*\n  Cache-Control: public, max-age=86400\n")
os.makedirs(f"{ROOT}/data", exist_ok=True)
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f"<url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>")
sm.append("</urlset>")
open(f"{ROOT}/sitemap.xml", "w").write("\n".join(sm))
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print(f"pages={len(urls)} lessons={N_LESSONS} challenges={N_CH} projects={len(PROJECTS)}")
