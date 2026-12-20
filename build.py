#!/usr/bin/env python3
"""CodeMint static site generator."""
import json, os, html, shutil, datetime, hashlib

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
<textarea spellcheck="false" autocorrect="off" autocapitalize="off" autocomplete="off" aria-label="{name} code editor">{esc(code)}</textarea></div></div>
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
<meta name="msvalidate.01" content="1E87C6B7FD19545AFC1FB12AB9DDC39A">
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#00B761">
<link rel="stylesheet" href="/assets/app.css?v=rounded18">{sch}
<!-- GA-ready: add gtag.js measurement ID here when property is created -->
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:site_name" content="CodeMint">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"CodeMint","url":"https://codemint-lab.pages.dev/","publisher":{{"@type":"Organization","name":"CodeMint","logo":{{"@type":"ImageObject","url":"https://codemint-lab.pages.dev/logo.png"}}}}}}</script>
<!-- brand-fix-13dec --></head><body>
<header class="top"><div class="wrap">
<a class="logo" href="/"><span class="mark">&lt;/&gt;</span>Code<em>Mint</em></a>
<nav class="main"><a href="/playground/" data-i18n="playground">Playground</a><a href="/learn-python/">Python</a>
<a href="/learn-javascript/">JavaScript</a><a href="/learn-html-css/">HTML/CSS</a>
<a href="/learn-sql/">SQL</a><a href="/challenges/" data-i18n="challenges">Challenges</a><a href="/projects/" data-i18n="projects">Projects</a><a href="/exam-packs/" data-i18n="exams">Exam packs</a></nav>
<span class="xp-pill">⚡ 0 XP</span></div></header>
{cr}{body}
<div class="wrap"><div class="ad-slot" data-slot="page-bottom"></div></div>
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
</div>
<div class="share-row"><b data-i18n="shareProgress">Share my progress</b>
<a class="wa" data-share-wa href="#" target="_blank" rel="noopener">WhatsApp</a>
<a class="tg" data-share-tg href="#" target="_blank" rel="noopener">Telegram</a>
<a class="xs" data-share-x href="#" target="_blank" rel="noopener">X</a>
<button class="install-btn" data-install type="button" data-i18n="install">📲 Install CodeMint (works offline)</button></div>
<p style="color:#9FB4A7;font-size:14px" data-i18n="dataSaver">Data-saver: first Python run downloads the engine once (~14 MB), then it is cached for offline use. Lessons and pages work offline after your first visit.</p>
<p style="margin-top:14px;font-size:14px">Related free sites: <a href="https://typingtesthub.pages.dev/?ref=codemint-footer">Typing Test Hub</a> — faster, accurate typing helps you code · <a href="https://test-arena-1nz.pages.dev/?ref=codemint-footer">Test Arena</a> — timed mock tests &amp; exam practice</p>
<p style="margin-top:18px;font-size:14px">© 2026 CodeMint. Your code runs on your device — we never see it.</p>
</div></footer>
<script src="/assets/app.js?v=pyfix20dec"></script>
<script src="/assets/js/ads.js" defer></script>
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

AD = '<div class="ad-slot" data-slot="tool-bottom"></div>'  # Native below tool/result (16 Dec ads audit)

# ---------------- homepage ----------------
course_cards = ""
for c in courses:
    lang = {"python": "python", "javascript": "javascript", "html-css": "html", "sql": "sql"}[c["id"]]
    name, _, color, ic = LANG_META[lang]
    course_cards += f'''<a class="card" href="/learn-{c["id"]}/"><span class="ic" style="background:{color}">{ic}</span>
<h3>Learn {esc(c["title"])}</h3><p>{esc(c["tagline"])}</p>
<p style="margin-top:12px"><span class="tag">{len(c["lessons"])} lessons</span><span class="tag">Free</span><span class="tag">Phone-friendly</span></p></a>'''

home = f'''
<div class="hero-dark"><canvas id="hero-canvas" aria-hidden="true"></canvas><div class="wrap fade">
<h1><span data-i18n="heroH1a">The easiest coding site on a phone —</span> <span class="hl kinetic" data-i18n="heroH1b">in your language.</span></h1>
<p class="lead" data-i18n="heroLead">No sign-up. No paywall. Run real Python, JavaScript, HTML and SQL in 5 seconds — and when your code breaks, the error is explained like a friend, in English, Roman Urdu or Hindi.</p>
<div class="cta"><a class="btn" href="/playground/" data-i18n="startFree">▶ Start coding free</a>
<a class="btn ghost" href="/exam-packs/" data-i18n="examPacks">Exam practical packs</a>
<a class="btn ghost" href="/python-in-urdu/">Python Roman Urdu mein</a>
<a class="btn ghost" href="/python-in-hindi/">Python Hindi mein</a></div>
<div class="stats glass" style="margin-top:34px">
<div><b>{N_LESSONS}</b><span>interactive lessons</span></div>
<div><b>{N_CH}</b><span>auto-graded challenges</span></div>
<div><b>4</b><span>languages that really run</span></div>
<div><b>$0</b><span>forever, no account</span></div>
</div></div></div>
<section><div class="wrap">
<h2 class="sec" data-i18n="tryNow">Try it now — this editor is live</h2>
<p class="sub">Change the code and press Run. This is real Python executing on your device.</p>
{ide("python")}
</div></section>
<section class="soft"><div class="wrap">
<h2 class="sec">Free courses, lesson by lesson</h2>
<p class="sub">Every lesson has runnable code and a quiz. Progress and XP are saved on your device — no account, works offline after your first visit.</p>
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
<section class="soft"><div class="wrap">
<h2 class="sec">Exam practical packs — runnable, with viva answers</h2>
<p class="sub">Built for board practicals: every program runs here on your phone, with the viva questions examiners actually ask.</p>
<div class="grid">
<a class="card" href="/cbse-class-11-python-practicals/"><span class="ic" style="background:#3776AB">11</span><h3>CBSE Class 11 Python practicals</h3><p>20 report-file style programs (CS 083), runnable, with viva Q&amp;A.</p></a>
<a class="card" href="/cbse-class-12-python-sql-practicals/"><span class="ic" style="background:#0E7C86">12</span><h3>CBSE Class 12 Python + SQL practicals</h3><p>Python programs, SQL query sets and Python–SQL connectivity, runnable.</p></a>
<a class="card" href="/pakistan-ics-computer-science/"><span class="ic" style="background:#00894A">PK</span><h3>Pakistan ICS Computer Science</h3><p>Board topics mapped to runnable practice. Boards vary — check yours.</p></a>
</div>
<div class="share-row"><b data-i18n="shareProgress">Share my progress</b>
<a class="wa" data-share-wa href="#" target="_blank" rel="noopener">WhatsApp</a>
<a class="tg" data-share-tg href="#" target="_blank" rel="noopener">Telegram</a>
<a class="xs" data-share-x href="#" target="_blank" rel="noopener">X</a>
<button class="install-btn" data-install type="button" data-i18n="install">📲 Install CodeMint (works offline)</button></div>
<p class="data-note" data-i18n="dataSaver">Data-saver: first Python run downloads the engine once (~14 MB), then it is cached for offline use. Lessons and pages work offline after your first visit.</p>
</div></section>
'''
page("/", "CodeMint — Learn Coding Free: Run Python, JavaScript, HTML & SQL Online",
     "Free in-browser coding platform: run Python, JavaScript, HTML/CSS and SQL instantly, take interactive courses, solve auto-graded challenges and build projects. No sign-up.",
     home)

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

# Python lesson translations: slug -> (ur_title, ur_intro, ur_task, hi_title, hi_intro, hi_task)
PY_I18N = {
"hello-python": ("Hello Python — print aur comments",
 "print() screen par kuch bhi dikhata hai. Jo text quotes \" \" mein ho, woh waisa hi chhapta hai. # se shuru hone wali line comment hai — Python use ignore karta hai, woh sirf insaanon ke liye note hai.",
 "Messages badal kar apna taaruf likho: apna naam, apna sheher, aur Python seekhne ka ek maqsad — har ek alag line mein print karo.",
 "Hello Python — print aur comments",
 "print() screen par kuch bhi dikhata hai. Jo text quotes \" \" mein ho, woh waisa hi chhapta hai. # se shuru hone wali line comment hai — Python use ignore karta hai, woh sirf insaanon ke liye note hai.",
 "Messages badal kar apna parichay likho: apna naam, apna shahar, aur Python seekhne ka ek lakshya — har ek alag line mein print karo."),
"variables": ("Variables — values mehfooz karna",
 "Variable ek naam wala dabba hai jismein value rakhi jati hai, masalan name = \"Ali\". Baad mein sirf naam likhne se value mil jati hai, aur value kabhi bhi badli ja sakti hai.",
 "Ek kitab ke title, author aur page count ke variables banao. Teeno se ek jumla print karo, phir page count 20 barha kar dobara print karo.",
 "Variables — values rakhna",
 "Variable ek naam wala dabba hai jismein value rakhi jati hai, jaise name = \"Ali\". Baad mein sirf naam likhne se value mil jati hai, aur value kabhi bhi badli ja sakti hai.",
 "Ek kitab ke title, author aur page count ke variables banao. Teeno se ek vakya print karo, phir page count 20 badha kar dobara print karo."),
"numbers-and-math": ("Numbers aur hisaab",
 "Python calculator ki tarah kaam karta hai: + jama, - tafreeq, * zarb, / taqseem, % baaqi (remainder), ** power. round() number ko gol karta hai.",
 "Notebook 180 ki, pen 60 ka. 4 notebooks aur 7 pens ki qeemat nikalo, total print karo aur per item average 2 decimal tak round karke print karo.",
 "Numbers aur maths",
 "Python calculator ki tarah kaam karta hai: + jod, - ghata, * guna, / bhaag, % shesh (remainder), ** power. round() number ko gol karta hai.",
 "Notebook 180 ki, pen 60 ka. 4 notebooks aur 7 pens ki keemat nikalo, total print karo aur per item average 2 decimal tak round karke print karo."),
"strings": ("Strings — text ke sath kaam",
 "String text hai jo quotes mein hota hai. .upper() bare harf karta hai, len() lambai batata hai, 'in' check karta hai ke lafz mojood hai ya nahi, aur [0:5] pehle paanch harf deta hai.",
 "Ek jumla variable mein rakho. Use uppercase mein print karo, uski lambai print karo, check karo 'Python' lafz hai ya nahi, aur pehle paanch harf print karo.",
 "Strings — text ke saath kaam",
 "String text hai jo quotes mein hota hai. .upper() bade akshar karta hai, len() lambai batata hai, 'in' check karta hai ki shabd maujood hai ya nahi, aur [0:5] pehle paanch akshar deta hai.",
 "Ek vakya variable mein rakho. Use uppercase mein print karo, uski lambai print karo, check karo 'Python' shabd hai ya nahi, aur pehle paanch akshar print karo."),
"input-and-types": ("Input aur types — user se data",
 "input() hamesha text (string) deta hai, chahe user number hi kyun na likhe. Hisaab se pehle int() ya float() se number mein badalna parta hai. type() batata hai value kis qisam ki hai.",
 "Faraz karo do qeematein text mein aayi: '450' aur '275'. Dono ko number mein badlo, jama karo, total print karo. Type conversion se pehle aur baad mein bhi print karo.",
 "Input aur types — user se data",
 "input() hamesha text (string) deta hai, chahe user number hi kyun na likhe. Hisaab se pehle int() ya float() se number mein badalna padta hai. type() batata hai value kis kisam ki hai.",
 "Maan lo do keematein text mein aayi: '450' aur '275'. Dono ko number mein badlo, jodo, total print karo. Type conversion se pehle aur baad mein bhi print karo."),
"conditionals": ("Conditionals — faisle karna",
 "if / elif / else program ko faisla karna sikhata hai: agar shart sach hai to ye karo, warna woh. Shart ke akhir mein colon : lazmi hai, aur andar wali lines 4 spaces se shuru hoti hain.",
 "Ticket pricer likho: 12 saal se kam 200, 12–59 saal 500, 60 ya zyada 300. Variable badal kar 9, 30 aur 65 umar test karo.",
 "Conditionals — faisle karna",
 "if / elif / else program ko faisla karna sikhata hai: agar shart sach hai to ye karo, varna woh. Shart ke aakhir mein colon : zaroori hai, aur andar wali lines 4 spaces se shuru hoti hain.",
 "Ticket pricer likho: 12 saal se kam 200, 12–59 saal 500, 60 ya zyada 300. Variable badal kar 9, 30 aur 65 umar test karo."),
"loops": ("Loops — kaam dohrana",
 "Loop ek hi kaam baar baar karta hai. for loop range() ke sath gin kar chalta hai; while loop tab tak chalta hai jab tak shart sach rahe. While mein shart badalna na bhoolo warna loop rukega nahi.",
 "for loop se 7 ka table 7 x 1 se 7 x 10 tak print karo. Phir while loop se 5 se 1 tak ulti ginti print karo.",
 "Loops — kaam dohrana",
 "Loop ek hi kaam baar baar karta hai. for loop range() ke saath gin kar chalta hai; while loop tab tak chalta hai jab tak shart sach rahe. While mein shart badalna na bhoolo varna loop rukega nahi.",
 "for loop se 7 ka pahada 7 x 1 se 7 x 10 tak print karo. Phir while loop se 5 se 1 tak ulti ginti print karo."),
"lists": ("Lists — tartib wali cheezein",
 "List ek hi variable mein kai values rakhti hai: scores = [80, 90, 70]. Ginti 0 se shuru hoti hai. max(), min(), sum() aur .append() aam kaam asaan karte hain.",
 "Paanch test scores ki list banao. Sab se zyada, sab se kam aur average print karo. Phir chhata score append karke naya average print karo.",
 "Lists — kram wali cheezein",
 "List ek hi variable mein kai values rakhti hai: scores = [80, 90, 70]. Ginti 0 se shuru hoti hai. max(), min(), sum() aur .append() aam kaam asaan karte hain.",
 "Paanch test scores ki list banao. Sab se zyada, sab se kam aur average print karo. Phir chhatha score append karke naya average print karo."),
"dictionaries": ("Dictionaries — naam wali maloomat",
 "Dictionary mein har value ka ek naam (key) hota hai: product = {\"name\": \"Pen\", \"price\": 60}. Value key se milti hai: product[\"price\"]. Nayi key kabhi bhi add ho sakti hai.",
 "Product ki dictionary banao: name, price, stock. Stock 10 barhao, category key add karo, phir har key aur value print karo.",
 "Dictionaries — naam wali jaankari",
 "Dictionary mein har value ka ek naam (key) hota hai: product = {\"name\": \"Pen\", \"price\": 60}. Value key se milti hai: product[\"price\"]. Nayi key kabhi bhi add ho sakti hai.",
 "Product ki dictionary banao: name, price, stock. Stock 10 badhao, category key add karo, phir har key aur value print karo."),
"functions": ("Functions — dobara istemal wale hisse",
 "Function code ka naam wala hissa hai jo baar baar chal sakta hai. def se banta hai, andar value (parameter) leta hai, aur return se jawab wapas deta hai.",
 "celsius_to_fahrenheit(c) function likho jo c * 9 / 5 + 32 return kare. Use 0, 25 aur 100 degree par call karke har natija print karo.",
 "Functions — dobara istemal wale hisse",
 "Function code ka naam wala hissa hai jo baar baar chal sakta hai. def se banta hai, andar value (parameter) leta hai, aur return se jawab wapas deta hai.",
 "celsius_to_fahrenheit(c) function likho jo c * 9 / 5 + 32 return kare. Use 0, 25 aur 100 degree par call karke har natija print karo."),
"errors-and-debugging": ("Ghaltiyan aur debugging",
 "Error program ka rukna nahi, ishara hai: aakhri line ghalti ki qisam batati hai. try/except program ko ghalti par girne ki bajaye dostana message dene deta hai. CodeMint har error ko dost ki tarah samjhata bhi hai.",
 "Code likho jo try/except mein '250' aur phir 'hello' ko int mein badle, aur jab conversion fail ho to dostana message print kare.",
 "Galtiyan aur debugging",
 "Error program ka rukna nahi, ishara hai: aakhri line galti ki kisam batati hai. try/except program ko galti par girne ki bajaye dostana message dene deta hai. CodeMint har error ko dost ki tarah samjhata bhi hai.",
 "Code likho jo try/except mein '250' aur phir 'hello' ko int mein badle, aur jab conversion fail ho to dostana message print kare."),
"python-mini-project": ("Mini project — kharcha tracker",
 "Ab sab kuch mila kar asal program: list, dictionary, loop, function aur conditional — yahi asal programming hai. Chhote hisse jod kar bara kaam banta hai.",
 "Tracker ko barhao: do aur kharche add karo, sab se bara ek kharcha print karo, aur agar total 8000 se barh jaye to warning print karo.",
 "Mini project — kharcha tracker",
 "Ab sab kuch mila kar asal program: list, dictionary, loop, function aur conditional — yahi asal programming hai. Chhote hisse jod kar bada kaam banta hai.",
 "Tracker ko badhao: do aur kharche add karo, sab se bada ek kharcha print karo, aur agar total 8000 se badh jaye to warning print karo."),
}

# ---------------- courses + lessons ----------------

def py_i18n_script(cid, les):
    if cid != "python" or les["slug"] not in PY_I18N:
        return ""
    u = PY_I18N[les["slug"]]
    data = {"en": {"title": les["title"], "task": les.get("task","")},
            "ur": {"title": u[0], "intro": u[1], "task": u[2]},
            "hi": {"title": u[3], "intro": u[4], "task": u[5]}}
    return "<script>window.CM_LESSON_I18N=" + json.dumps(data, ensure_ascii=False) + ";</script>"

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
            opts = "".join(f"<label><input type='radio' name='q{hashlib.md5(q["q"].encode()).hexdigest()[:12]}'> {esc(o)}</label>" for o in q["options"])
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
{py_i18n_script(cid, les)}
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
   '<textarea autocorrect=\"off\" autocapitalize=\"off\" autocomplete=\"off\" spellcheck="false" aria-label="Your solution"></textarea></div></div>'+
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
     pre.textContent=lines.join("\\n");if(r.html)pre.innerHTML+=r.html;if(r.err)CM.showFriendError(out,"sql",r.err);
   }}else{{
     const res=it.lang==="javascript"?await CM.gradeJS(ed.ta.value,it.tests):await CM.gradePy(ed.ta.value,it.tests,out);
     pass=res.every(r=>r.pass);
     lines=res.map((r,i)=>(r.pass?"✅":"❌")+" Test "+(i+1)+": solve("+r.args.map(a=>JSON.stringify(a)).join(", ")+") → "+
       (r.err?("error: "+r.err):JSON.stringify(r.got))+(r.pass?"":" (expected "+JSON.stringify(r.exp)+")"));
     pre.textContent=lines.join("\\n")+"\\n\\n"+(pass?"🎉 All tests passed!":"Keep going — fix the failing tests.");
     if(!pass)pre.className="err";
   }}
   if(!pass){{const fe=(it.lang==="sql"?null:(res.find(r=>r.err)||{{}}).err);CM.showFriendError(out,it.lang,fe)}}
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

# ---------------- syllabus / exam packs + language landing pages ----------------
def prog_html(items, lang="python", start=1):
    out = ""
    for i, (title, aim, code, vq, va) in enumerate(items, start):
        out += f'''<div class="prog"><h3>{i}. {esc(title)}</h3><p>{esc(aim)}</p>
{ide(lang, code, examples=False)}
<div class="viva"><p><b>Viva:</b> {esc(vq)}</p><p><b>Answer:</b> {esc(va)}</p></div></div>'''
    return out

CBSE11 = [
 ("Welcome message","Display a welcome message (suggested practical: welcome message display).",
  'print("Welcome to Computer Science!")\nprint("Class XI - Python Practical")',
  "What does print() do?","It displays output on the screen. Text must be inside quotes."),
 ("Biggest of three numbers","Find the bigger number among three inputs (values fixed here — change them and re-run).",
  'a, b, c = 45, 78, 62\nbiggest = a\nif b > biggest: biggest = b\nif c > biggest: biggest = c\nprint("Biggest:", biggest)',
  "Why not use max() in the exam?","max() is allowed, but showing if-logic proves you understand comparison; either is correct if output matches."),
 ("Number pattern with loops","Display a number pattern using loops.",
  'for i in range(1, 6):\n    for j in range(1, i + 1):\n        print(j, end=" ")\n    print()',
  "What does end=\" \" do?","It prints a space instead of a new line, so numbers stay on the same row."),
 ("Sum of series 1 + x + x² + … + xⁿ","Sum of series like 1 + x + x^2 + ... + x^n.",
  'x, n = 2, 5\ntotal = 0\nfor i in range(n + 1):\n    total += x ** i\nprint("Sum =", total)',
  "What is ** in Python?","The power operator: x ** i means x raised to the power i."),
 ("Check prime number","Test whether a number is prime.",
  'n = 29\nprime = n > 1\nfor i in range(2, int(n ** 0.5) + 1):\n    if n % i == 0:\n        prime = False\n        break\nprint(n, "is prime" if prime else "is not prime")',
  "Why check only up to square root?","If a factor larger than sqrt(n) existed, its pair factor would be smaller and already found."),
 ("Palindrome check","Check whether a string/number reads the same backwards.",
  's = "madam"\nprint(s, "is palindrome" if s == s[::-1] else "is not palindrome")',
  "What does s[::-1] do?","Slicing with step -1 reverses the string."),
 ("Factorial of a number","Compute factorial using a loop.",
  'n = 6\nfact = 1\nfor i in range(1, n + 1):\n    fact *= i\nprint(n, "! =", fact)',
  "What is 0! ?","1 by definition — the loop simply never runs and fact stays 1."),
 ("Fibonacci series","Print the first 10 Fibonacci numbers.",
  'a, b = 0, 1\nfor _ in range(10):\n    print(a, end=" ")\n    a, b = b, a + b',
  "How does a, b = b, a + b work?","Python evaluates the right side first, then assigns both — no temporary variable needed."),
 ("Armstrong number","Check whether a 3-digit number is an Armstrong number.",
  'n = 153\ntotal = sum(int(d) ** 3 for d in str(n))\nprint(n, "is Armstrong" if total == n else "is not Armstrong")',
  "Define Armstrong number.","Sum of cubes of its digits equals the number itself, e.g. 153 = 1+125+27."),
 ("Count vowels and consonants","Count vowels in a string.",
  's = "Computer Science"\nv = sum(1 for ch in s.lower() if ch in "aeiou")\nprint("Vowels:", v)\nprint("Consonants:", sum(1 for ch in s.lower() if ch.isalpha()) - v)',
  "Why s.lower()?","So capital vowels (A, E) are counted too."),
 ("Largest, smallest and average of a list","List operations: max, min, average.",
  'marks = [78, 92, 65, 88, 74]\nprint("Largest:", max(marks))\nprint("Smallest:", min(marks))\nprint("Average:", sum(marks) / len(marks))',
  "What does len() return?","The number of elements in the list."),
 ("Bubble sort","Sort a list using bubble sort (write the logic, not sorted()).",
  'a = [64, 34, 25, 12, 22]\nfor i in range(len(a)):\n    for j in range(len(a) - i - 1):\n        if a[j] > a[j + 1]:\n            a[j], a[j + 1] = a[j + 1], a[j]\nprint("Sorted:", a)',
  "Why is it called bubble sort?","Larger elements 'bubble up' to the end through repeated adjacent swaps."),
 ("Count word frequency with dictionary","Dictionary practical: frequency of each word.",
  'text = "python is easy python is powerful"\nfreq = {}\nfor w in text.split():\n    freq[w] = freq.get(w, 0) + 1\nprint(freq)',
  "What does dict.get(key, 0) do?","Returns the value if the key exists, else 0 — avoids KeyError."),
 ("Reverse a string without slicing","Reverse text using a loop.",
  's = "Python"\nrev = ""\nfor ch in s:\n    rev = ch + rev\nprint(rev)',
  "Why ch + rev and not rev + ch?","Putting each new character at the front builds the reverse order."),
 ("Leap year check","Apply the full leap-year rule.",
  'year = 2028\nleap = (year % 400 == 0) or (year % 4 == 0 and year % 100 != 0)\nprint(year, "is a leap year" if leap else "is not a leap year")',
  "Is 1900 a leap year? 2000?","1900 no (divisible by 100, not 400); 2000 yes (divisible by 400)."),
 ("Grade from percentage","if-elif ladder for grades.",
  'p = 86\nif p >= 90: g = "A+"\nelif p >= 80: g = "A"\nelif p >= 70: g = "B"\nelif p >= 60: g = "C"\nelif p >= 50: g = "D"\nelse: g = "E"\nprint("Grade:", g)',
  "Why elif instead of separate ifs?","Only the first true condition runs; separate ifs could print multiple grades."),
 ("Simple interest","Formula program with variables.",
  'p, r, t = 10000, 8, 3\nsi = p * r * t / 100\nprint("Simple Interest =", si)\nprint("Amount =", p + si)',
  "State the formula.","SI = (Principal × Rate × Time) / 100."),
 ("Multiplication table","Table of a number using a for loop.",
  'n = 7\nfor i in range(1, 11):\n    print(n, "x", i, "=", n * i)',
  "Why range(1, 11) and not range(10)?","range stops before the end value, so 11 gives 1..10."),
 ("Sum of even and odd numbers","Separate sums using % operator.",
  'even = odd = 0\nfor i in range(1, 21):\n    if i % 2 == 0: even += i\n    else: odd += i\nprint("Even sum:", even, "| Odd sum:", odd)',
  "What does i % 2 give?","The remainder after dividing by 2 — 0 means even."),
 ("Menu-driven calculator (functions)","Functions + conditionals combined, a favourite viva program.",
  'def calc(a, b, op):\n    if op == "+": return a + b\n    if op == "-": return a - b\n    if op == "*": return a * b\n    if op == "/": return a / b if b != 0 else "Cannot divide by zero"\nprint(calc(20, 4, "+"), calc(20, 4, "/"), calc(20, 0, "/"))',
  "Why check b != 0?","Division by zero raises ZeroDivisionError; the check prevents the crash."),
]

CBSE12_PY = [
 ("Read a text file line by line, words separated by #","Suggested practical: display each word separated by #. In-memory file used here so it runs in your browser; in the lab use open('file.txt').",
  'import io\nf = io.StringIO("Python is fun\\nSQL is powerful")\nfor line in f:\n    print("#".join(line.split()))',
  "Which mode opens a file for reading?","'r' (default). 'w' writes/erases, 'a' appends."),
 ("Count vowels, consonants, uppercase, lowercase in a file","File handling + counting.",
  'import io\ntext = io.StringIO("Hello Python 2026").read()\nprint("Vowels:", sum(1 for c in text.lower() if c in "aeiou"))\nprint("Upper:", sum(1 for c in text if c.isupper()))\nprint("Lower:", sum(1 for c in text if c.islower()))',
  "Difference between read() and readlines()?","read() returns the whole file as one string; readlines() returns a list of lines."),
 ("Copy file, removing lines with 'a'","Suggested practical style: filter lines while copying.",
  'import io\nsrc = io.StringIO("apple\\nbanana\\ncherry\\ngrape")\nout = [l for l in src if "a" not in l]\nprint("".join(out))',
  "Why open output in 'w' mode carefully?","'w' erases the file first; use 'a' to append without losing data."),
 ("Stack push/pop with list","Data structure practical: stack operations.",
  'stack = []\ndef push(x): stack.append(x)\ndef pop(): return stack.pop() if stack else "Stack empty"\npush(10); push(20); push(30)\nprint("Stack:", stack)\nprint("Popped:", pop(), "| Now:", stack)',
  "Which principle does a stack follow?","LIFO — Last In, First Out."),
 ("Queue using list","Queue operations (enqueue/dequeue).",
  'q = []\nq.append("A"); q.append("B"); q.append("C")\nprint("Queue:", q)\nprint("Served:", q.pop(0), "| Remaining:", q)',
  "Which principle does a queue follow?","FIFO — First In, First Out."),
 ("Recursive factorial and Fibonacci","Recursion practical.",
  'def fact(n):\n    return 1 if n <= 1 else n * fact(n - 1)\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\nprint("5! =", fact(5))\nprint([fib(i) for i in range(8)])',
  "What is a base case?","The condition that stops recursion, e.g. n <= 1 in factorial."),
 ("Binary search","Search in a sorted list.",
  'a = [10, 20, 30, 40, 50, 60]\ntarget, lo, hi = 40, 0, len(a) - 1\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if a[mid] == target:\n        print("Found at index", mid); break\n    elif a[mid] < target: lo = mid + 1\n    else: hi = mid - 1\nelse:\n    print("Not found")',
  "Condition for binary search?","The list must be sorted."),
 ("Linear search with count","Search and count occurrences.",
  'a = [5, 8, 5, 2, 5, 9]\nprint("5 occurs", a.count(5), "times")\nprint("First index:", a.index(5))',
  "Linear vs binary search speed?","Linear checks one by one O(n); binary halves each time O(log n) but needs sorted data."),
 ("CSV-style records with dictionary","Store student records and display toppers.",
  'students = [{"name": "Asha", "marks": 92}, {"name": "Ravi", "marks": 85}, {"name": "Meera", "marks": 96}]\ntop = max(students, key=lambda s: s["marks"])\nprint("Topper:", top["name"], top["marks"])',
  "What is a lambda?","A small anonymous function written in one line."),
 ("Random numbers: dice and OTP-style","random module practical.",
  'import random\nrandom.seed(7)\nprint("Dice rolls:", [random.randint(1, 6) for _ in range(5)])\nprint("OTP:", random.randint(100000, 999999))',
  "randint vs randrange?","randint(a,b) includes both ends; randrange stops before the end, like range."),
 ("String functions showcase","upper, title, replace, split, join.",
  's = "  computer science  "\nprint(s.strip().title())\nprint(s.strip().replace("science", "Science"))\nprint("-".join(s.split()))',
  "Are strings mutable?","No — methods return a new string; the original is unchanged."),
 ("List comprehensions","Squares, evens, filtering in one line.",
  'nums = range(1, 11)\nprint("Squares:", [n * n for n in nums])\nprint("Evens:", [n for n in nums if n % 2 == 0])',
  "Why use comprehensions?","Shorter, readable code for building lists from other lists."),
 ("Exception handling: safe division and int conversion","try/except/else/finally practical.",
  'for v in ["250", "hello"]:\n    try:\n        print(int(v) * 2)\n    except ValueError:\n        print(v, "is not a number")\n    finally:\n        print("---")',
  "When does finally run?","Always — whether an exception occurred or not."),
 ("Tuple operations and swapping","Tuples, unpacking, swap without temp.",
  'a, b = 10, 20\na, b = b, a\nprint("After swap:", a, b)\nt = (1, 2, 3, 2)\nprint("Count of 2:", t.count(2), "| Index of 3:", t.index(3))',
  "List vs tuple?","List is mutable [ ]; tuple is immutable ( ) and slightly faster."),
 ("Python–SQL connectivity (sqlite3, in-memory)","Connectivity practical: create table, insert, query — runs here with sqlite3; in school lab the same pattern uses mysql.connector.",
  'import sqlite3\ncon = sqlite3.connect(":memory:")\ncur = con.cursor()\ncur.execute("CREATE TABLE student (roll INT, name TEXT, marks INT)")\ncur.executemany("INSERT INTO student VALUES (?,?,?)", [(1,"Asha",92),(2,"Ravi",85),(3,"Meera",96)])\nfor row in cur.execute("SELECT name, marks FROM student WHERE marks > 90"):\n    print(row)\ncon.close()',
  "What does commit() do in MySQL connectivity?","Saves INSERT/UPDATE/DELETE changes permanently to the database."),
]

CBSE12_SQL = [
 ("SQL set 1 — SELECT with WHERE and ORDER BY","Query set on one table (sample table: employees).",
  "SELECT name, dept, salary\nFROM employees\nWHERE salary > 60000\nORDER BY salary DESC;",
  "Difference between WHERE and HAVING?","WHERE filters rows before grouping; HAVING filters groups after GROUP BY."),
 ("SQL set 2 — GROUP BY with aggregates","COUNT, AVG per department.",
  "SELECT dept, COUNT(*) AS people, AVG(salary) AS avg_salary, MAX(salary) AS top\nFROM employees\nGROUP BY dept;",
  "Name aggregate functions.","COUNT, SUM, AVG, MAX, MIN."),
 ("SQL set 3 — JOIN two tables","Who ordered what (employees + orders).",
  "SELECT e.name, o.product, o.amount\nFROM employees e\nJOIN orders o ON o.employee_id = e.id\nORDER BY o.amount DESC;",
  "What is a primary key / foreign key?","Primary key uniquely identifies a row; foreign key references another table's primary key."),
 ("SQL set 4 — LIKE, IN, BETWEEN","Pattern and range conditions.",
  "SELECT name, salary FROM employees\nWHERE name LIKE 'A%' OR dept IN ('HR','Sales')\nAND salary BETWEEN 50000 AND 80000;",
  "What do % and _ mean in LIKE?","% = any number of characters; _ = exactly one character."),
 ("SQL set 5 — INSERT, UPDATE, DELETE, then verify","DML commands (reload page to reset sample data).",
  "INSERT INTO employees VALUES (7,'Sara','HR',58000,'2024-01-10');\nUPDATE employees SET salary = salary + 5000 WHERE dept = 'HR';\nDELETE FROM employees WHERE id = 4;\nSELECT * FROM employees ORDER BY id;",
  "DDL vs DML?","DDL defines structure (CREATE, ALTER, DROP); DML manipulates data (INSERT, UPDATE, DELETE, SELECT)."),
]

PK_PACK = [
 ("Decision making — grade calculator","ICS concept: if / else-if ladder (C concept, practised here in Python — logic is identical).",
  'marks = 76\nif marks >= 80: g = "A+"\nelif marks >= 70: g = "A"\nelif marks >= 60: g = "B"\nelif marks >= 50: g = "C"\nelse: g = "F"\nprint("Grade:", g)',
  "In C, what ends every statement?","A semicolon ; — Python uses a new line instead."),
 ("Loops — table and factorial","ICS concept: for / while loops.",
  'n = 9\nfor i in range(1, 11):\n    print(n, "x", i, "=", n * i)',
  "Three parts of a C for loop?","Initialization; condition; increment — for(i=1; i<=10; i++)."),
 ("Functions — area and perimeter","ICS concept: user-defined functions, passing arguments, return value.",
  'def area_rect(l, w):\n    return l * w\ndef perimeter_rect(l, w):\n    return 2 * (l + w)\nprint("Area:", area_rect(12, 5), "| Perimeter:", perimeter_rect(12, 5))',
  "Function declaration vs definition (C)?","Declaration (prototype) announces name/return type; definition contains the body."),
 ("Arrays — sum, max, search","ICS concept: one-dimensional arrays (Python list here).",
  'a = [23, 45, 12, 67, 34]\nprint("Sum:", sum(a), "| Max:", max(a), "| Min:", min(a))\nprint("67 at index:", a.index(67))',
  "First index of an array in C?","0 — same as Python lists."),
 ("String handling — length, reverse, count","ICS concept: character arrays / strings.",
  's = "Pakistan"\nprint("Length:", len(s))\nprint("Reverse:", s[::-1])\nprint("Letter a count:", s.lower().count("a"))',
  "How does C mark end of a string?","With the null character '\\0'."),
 ("File handling — write and read","ICS concept: file open/read/write/close (in-memory here; lab version uses open()).",
  'import io\nf = io.StringIO()\nf.write("ICS Computer Science\\n")\nf.write("Practical file\\n")\nf.seek(0)\nprint(f.read())',
  "Modes in C fopen?","\"r\" read, \"w\" write (erases), \"a\" append."),
 ("Database basics — SELECT queries","ICS database section: tables, records, fields, simple queries (sample table: employees).",
  "SELECT name, dept FROM employees WHERE dept = 'Engineering';",
  "Field vs record?","Field = one column/attribute; record = one complete row."),
 ("Database — aggregate queries","COUNT, SUM, AVG with GROUP BY.",
  "SELECT dept, COUNT(*) AS staff, AVG(salary) AS avg_pay\nFROM employees\nGROUP BY dept;",
  "What is a DBMS?","Software to create, store, query and manage databases, e.g. MS Access, MySQL."),
 ("Number systems — binary/decimal conversion","ICS theory favourite: conversions, practised by running code.",
  'n = 45\nprint("Decimal", n, "= Binary", bin(n)[2:])\nprint("Binary 101101 = Decimal", int("101101", 2))\nprint("Decimal", n, "= Hex", hex(n)[2:].upper())',
  "Convert (1010)2 to decimal.","8 + 2 = 10."),
 ("Logic gates — truth tables","AND, OR, NOT truth table by program.",
  'print("A B | AND OR NOT A")\nfor a in (0, 1):\n    for b in (0, 1):\n        print(a, b, "|", a & b, " ", a | b, "  ", 1 - a)',
  "NAND gate output when both inputs 1?","0 — NAND is NOT of AND."),
]

def exam_page(path, title, desc, intro, items, lang="python", extra=""):
    body = f'''<section><div class="wrap"><h1 class="page">{esc(title)}</h1>
<p class="sub">{intro}</p>{prog_html(items, lang)}{extra}{AD}
<div class="share-row"><b>Share with your class</b>
<a class="wa" data-share-wa href="#" target="_blank" rel="noopener">WhatsApp</a>
<a class="tg" data-share-tg href="#" target="_blank" rel="noopener">Telegram</a>
<a class="xs" data-share-x href="#" target="_blank" rel="noopener">X</a></div>
</div></section>'''
    page(path, title + " | CodeMint", desc, body,
         crumb='<a href="/">Home</a> › <a href="/exam-packs/">Exam packs</a>')

page("/exam-packs/", "Exam Practical Packs — CBSE & Pakistan ICS, Runnable with Viva | CodeMint",
     "Board practical packs that run on your phone: CBSE Class 11/12 Computer Science (083) Python and SQL practicals, Pakistan ICS topics, each with viva Q&A. Free, no sign-up.",
     '''<section><div class="wrap"><h1 class="page">Exam practical packs</h1>
<p class="sub">Every program runs right here — change values, press Run, read the viva answer. No sign-up, works offline after your first visit.</p>
<div class="grid">
<a class="card" href="/cbse-class-11-python-practicals/"><span class="ic" style="background:#3776AB">11</span><h3>CBSE Class 11 Python practicals</h3><p>20 report-file style programs, CS 083, with viva Q&amp;A.</p></a>
<a class="card" href="/cbse-class-12-python-sql-practicals/"><span class="ic" style="background:#0E7C86">12</span><h3>CBSE Class 12 Python + SQL practicals</h3><p>15 Python programs + 5 SQL query sets + connectivity.</p></a>
<a class="card" href="/pakistan-ics-computer-science/"><span class="ic" style="background:#00894A">PK</span><h3>Pakistan ICS Computer Science</h3><p>Board concepts mapped to runnable practice.</p></a>
</div></div></section>''', crumb='<a href="/">Home</a> › Exam packs')

exam_page("/cbse-class-11-python-practicals/",
 "CBSE Class 11 Python Practical Programs (CS 083) — 20 Runnable Programs with Viva",
 "CBSE Class 11 Computer Science (083) practical file: 20 Python programs that run in your browser, each with viva questions and answers. Free, no sign-up.",
 "For CBSE Computer Science (083) Class XI, the practical is 30 marks: lab test 12, project 8, report file of minimum 20 Python programs 7, viva 3 (2025-26 syllabus structure). Below are 20 report-file style programs — run each one, change the values, and learn the viva answer. Values are fixed in code so they run instantly on a phone; in your lab file, take them with input(). Always confirm the current syllabus on cbseacademic.nic.in.",
 CBSE11)

exam_page("/cbse-class-12-python-sql-practicals/",
 "CBSE Class 12 Python + SQL Practical Programs (CS 083) — Runnable with Viva",
 "CBSE Class 12 Computer Science (083) practicals: 15 Python programs, 5 SQL query sets and Python-SQL connectivity, all runnable in your browser with viva Q&A.",
 "For CBSE Computer Science (083) Class XII, theory is 70 marks (Python 40, Computer Networks 10, Database Management 20) and practical is 30: lab test (Python program 8 + 4 SQL queries 4), report file (minimum 15 Python programs, 5 SQL query sets, 4 Python–SQL connectivity programs) 7, project 8, viva 3 (2025-26 syllabus structure). Run everything below on your phone. Always confirm the current syllabus on cbseacademic.nic.in.",
 CBSE12_PY,
 extra='<h2 class="sec" style="margin-top:40px">SQL query sets (sample database included)</h2>' + prog_html(CBSE12_SQL, "sql"))

exam_page("/pakistan-ics-computer-science/",
 "Pakistan ICS Computer Science Practical Practice — Runnable Programs with Viva",
 "Pakistan Intermediate (ICS) Computer Science practice: decision making, loops, functions, arrays, files, database queries, number systems and logic gates — runnable programs with viva answers.",
 "Honest note first: Pakistan boards differ. One published BISE Lahore intermediate syllabus document lists Computer Science as theory 75 + practical 25, with Class XII split between Database Basics and Programming using C (or Visual Basic); other boards and newer curricula differ, and some now include Python. <b>Check your own board's current syllabus.</b> CodeMint does not run C yet, so below each board concept (decisions, loops, functions, arrays, files, databases) is practised in Python — the logic transfers directly to C, and the viva answers name the C facts examiners ask.",
 PK_PACK)

for slug, langname, code, h1, lead in [
 ("python-in-urdu", "Roman Urdu", "ur", "Python Roman Urdu Mein Seekho — Muft, Phone Par",
  "Python seekhna hai magar English mushkil lagti hai? Yahan har Python lesson ke headings, task aur ahem wazahat Roman Urdu mein hai — code English mein rehta hai, jaisa asal programming mein hota hai. Na sign-up, na fees. Neeche code chalao, phir pehla lesson shuru karo."),
 ("python-in-hindi", "Roman Hindi", "hi", "Python Hindi Mein Seekho — Muft, Phone Par",
  "Python seekhna hai magar English mushkil lagti hai? Yahan har Python lesson ke headings, task aur khaas samjhaya gaya hissa Roman Hindi mein hai — code English mein rehta hai, jaisa asal programming mein hota hai. Na sign-up, na fees. Neeche code chalao, phir pehla lesson shuru karo.")]:
    page(f"/{slug}/", f"{h1} | CodeMint",
         f"Learn Python in {langname} free on your phone: runnable lessons, friendly error explanations in {langname}, no sign-up, no paywall.",
         f'''<section><div class="wrap"><h1 class="page">{esc(h1)}</h1>
<p class="sub">{esc(lead)}</p>
<p><a class="btn" href="/learn-python/hello-python/?lang={code}">▶ Pehla lesson shuru karo</a>
<a class="btn ghost" href="/learn-python/?lang={code}">Saare Python lessons</a></p>
{ide("python")}{AD}
<p class="data-note">Note: headings, tasks aur ahem wazahat {langname} mein hain; kuch tafseeli lesson text abhi English mein hai. Ghalti (error) aaye to woh bhi {langname} mein dost ki tarah samjhai jati hai.</p>
</div></section>''', crumb=f'<a href="/">Home</a> › Python in {langname}')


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


# PWA: manifest, icons, service worker (offline core; engines cached on first use)
open(f"{ROOT}/manifest.webmanifest", "w").write(json.dumps({
 "name": "CodeMint — Learn Coding Free", "short_name": "CodeMint",
 "description": "The easiest coding site on a phone, in your language. Run Python, JavaScript, HTML and SQL free, no sign-up.",
 "start_url": "/", "scope": "/", "display": "standalone",
 "background_color": "#050505", "theme_color": "#00B761",
 "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
           {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
           {"src": "/assets/logo.svg", "sizes": "any", "type": "image/svg+xml"}]}))
try:
    from PIL import Image, ImageDraw, ImageFont
    for sz in (192, 512):
        im = Image.new("RGB", (sz, sz), (0, 183, 97))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([sz*0.06, sz*0.06, sz*0.94, sz*0.94], radius=sz*0.2, fill=(0, 137, 74))
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(sz*0.34))
        d.text((sz/2, sz/2), "</>", fill="white", anchor="mm", font=font)
        im.save(f"{ROOT}/assets/icon-{sz}.png")
except Exception as e:
    print("icon generation skipped:", e)
CORE = ["/", "/playground/", "/python-online-compiler/", "/javascript-playground/",
        "/html-editor/", "/sql-playground/", "/learn-python/", "/learn-javascript/",
        "/learn-html-css/", "/learn-sql/", "/challenges/", "/projects/",
        "/exam-packs/", "/cbse-class-11-python-practicals/",
        "/cbse-class-12-python-sql-practicals/", "/pakistan-ics-computer-science/",
        "/python-in-urdu/", "/python-in-hindi/", "/learn-coding-free/",
        "/assets/app.css?v=rounded18", "/assets/app.js?v=pyfix20dec", "/assets/logo.svg",
        "/assets/icon-192.png", "/manifest.webmanifest", "/data/challenges.json"]
open(f"{ROOT}/sw.js", "w").write(
 "const CACHE='codemint-v4-pyfix20dec';const CORE=" + json.dumps(CORE) + ";\n"
 "self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});\n"
 "self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});\n"
 "self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;"
 "e.respondWith(caches.match(e.request).then(hit=>{"
 "const net=fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c))}return r}).catch(()=>hit);"
 "return hit||net}))});\n")

# 404 + assets + sitemap
open(f"{ROOT}/404.html", "w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<title>Page not found — CodeMint</title><link rel="stylesheet" href="/assets/app.css?v=rounded18"><link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:site_name" content="CodeMint">
<meta property="og:image" content="https://codemint-lab.pages.dev/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://codemint-lab.pages.dev/og-image.png">
<meta name="theme-color" content="#00b761">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"CodeMint","url":"https://codemint-lab.pages.dev/","publisher":{{"@type":"Organization","name":"CodeMint","logo":{{"@type":"ImageObject","url":"https://codemint-lab.pages.dev/logo.png"}}}}}}</script>
<!-- brand-fix-13dec --></head>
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
