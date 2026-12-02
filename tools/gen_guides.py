#!/usr/bin/env python3
"""
gen_guides.py: regenerates field-guide.html and operating-manual.html from
their raw sources in context/artifacts/. Run from the repo root:

    python3 tools/gen_guides.py

The .md files are the source of truth. The HTML pages are DERIVED, so the
readable pages and the raw files can never drift apart. Edit the .md, rerun,
commit. Every line of each source is checked to appear on its page.
"""
import html, re, sys

FG_SRC = "context/artifacts/A_Field_Guide_for_Anyone.md"
OM_SRC = "context/artifacts/The_Operating_Manual.md"
SITE = "https://kruth223.github.io/ToL/"

# Short lines in the Field Guide that read as pull quotes, not paragraphs.
FG_PULL = {
    "Differentiate before you evaluate. Separate before you conclude.",
    "A perfect answer nobody can use is fragile. A humble practice that keeps helping is durable.",
    "Different views, honestly connected, catch what no single view can see.",
    "A mind alone can optimize. Only connected perspectives can correct.",
    "The goal isn’t comfort. It’s reality — and the willingness to understand it even when that isn’t comfortable.",
}
OM_PULL = {
    "Dangerous ideas are not dangerous because they are false. They are dangerous because of what people do to themselves while holding them.",
}

e = lambda s: html.escape(s, quote=False)

def blocks(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    out, cur = [], []
    for ln in lines:
        if ln.strip() == "":
            if cur: out.append(cur); cur = []
        else:
            cur.append(ln.rstrip())
    if cur: out.append(cur)
    return out

def head(title, desc, canon):
    return f"""<!doctype html>
<html lang="en" data-base="">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{e(title)} | Tree of Life</title>
<meta name="description" content="{html.escape(desc)}" />
<meta property="og:title" content="{html.escape(title)}" />
<meta property="og:description" content="{html.escape(desc)}" />
<meta property="og:type" content="article" />
<meta property="og:url" content="{SITE}{canon}" />
<link rel="canonical" href="{SITE}{canon}" />
<link rel="stylesheet" href="assets/site.css" />
<link rel="stylesheet" href="assets/front-door.css" />
<link rel="stylesheet" href="assets/living-touches.css" />
</head>
<body>
<div class="wrap">
"""

FOOT = """
</div>
<script src="assets/living-touches.js" defer></script>
</body>
</html>
"""

TRYIT = """
  <section class="tryit" id="try" aria-labelledby="try-h">
    <span class="eyebrow">Try it · about five minutes</span>
    <h2 id="try-h">Bring one thing you aren't sure about.</h2>
    <p class="hint">A worry, a belief, a plan, a headline, something someone said. Type it or pick one below.
      Then walk it through four plain questions.</p>
    <label for="topic">What are you looking at?</label>
    <input type="text" id="topic" maxlength="300" placeholder="e.g. They didn't text back, so they must be upset with me" autocomplete="off" />
    <div class="chips" id="chips" aria-label="Example starting points">
      <button type="button">Someone didn't reply, so they must be upset with me</button>
      <button type="button">I'm just not a person who is good at this</button>
      <button type="button">This new idea feels profound, so it must be true</button>
      <button type="button">AI is going to make everything worse</button>
      <button type="button">My plan will definitely work</button>
    </div>
    <div class="progress" id="progress" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
    <ol class="qsteps" id="qsteps">
      <li data-step="0"><div class="qn">Question 1 of 4</div>
        <label for="q0">What do I currently think?</label>
        <p class="qh">Say it plainly, the way it sounds in your head. No need to be fair yet.</p>
        <textarea id="q0"></textarea></li>
      <li data-step="1"><div class="qn">Question 2 of 4</div>
        <label for="q1">What am I assuming?</label>
        <p class="qh">What did you actually see, and what did you add? Which parts are guesses wearing the costume of facts?</p>
        <textarea id="q1"></textarea></li>
      <li data-step="2"><div class="qn">Question 3 of 4</div>
        <label for="q2">What might prove me wrong?</label>
        <p class="qh">What would you expect to find if you were mistaken? What's the smallest way to let reality weigh in?</p>
        <textarea id="q2"></textarea></li>
      <li data-step="3"><div class="qn">Question 4 of 4</div>
        <label for="q3">What did I discover by looking?</label>
        <p class="qh">Now that you've looked: what changed, even a little? "Not sure yet" is an honest answer.</p>
        <textarea id="q3"></textarea></li>
    </ol>
    <div class="stepnav" id="stepnav" hidden>
      <button type="button" class="btn ghost" id="back">← Back</button>
      <button type="button" class="btn" id="next">Next →</button>
    </div>
    <div class="summary" id="summary" aria-live="polite">
      <span class="eyebrow">Your notes, side by side</span>
      <p class="topic" id="s-topic"></p>
      <div class="sgrid">
        <div><h4>What I currently think</h4><p id="s0"></p></div>
        <div><h4>What I'm assuming</h4><p id="s1"></p></div>
        <div><h4>What might prove me wrong</h4><p id="s2"></p></div>
        <div><h4>What I discovered by looking</h4><p id="s3"></p></div>
      </div>
      <div class="stepnav">
        <button type="button" class="btn" id="copy">Copy my notes</button>
        <button type="button" class="btn ghost" id="edit">Edit</button>
        <button type="button" class="btn ghost" id="reset">Start over</button>
        <span class="copied" id="copied" role="status"></span>
      </div>
      <p class="hint" style="margin-top:.9rem;">If it helped, the guide below has eight more tools like this.
        If it didn't, that's useful too. Reality gets a vote.</p>
    </div>
    <p class="privacy">Your notes stay only in this tab's memory. They are not saved to local browser storage, and they are not sent anywhere. Refresh or close the tab and they're gone.</p>
  </section>
<script>
(function(){
  document.documentElement.classList.add("js");
  var steps=[].slice.call(document.querySelectorAll("#qsteps li")), cur=0;
  var nav=document.getElementById("stepnav"), next=document.getElementById("next"),
      back=document.getElementById("back"), sum=document.getElementById("summary"),
      bars=[].slice.call(document.querySelectorAll("#progress span")),
      topic=document.getElementById("topic"), list=document.getElementById("qsteps");
  nav.hidden=false;
  function show(i){
    cur=i; sum.classList.remove("on"); list.style.display=""; nav.hidden=false;
    steps.forEach(function(li,k){li.classList.toggle("on",k===i);});
    bars.forEach(function(b,k){b.classList.toggle("done",k<=i);});
    back.disabled=(i===0); back.style.visibility=i===0?"hidden":"visible";
    next.textContent=i===steps.length-1?"See my notes →":"Next →";
  }
  function val(id){return (document.getElementById(id).value||"").trim();}
  function summary(){
    list.style.display="none"; nav.hidden=true; sum.classList.add("on");
    bars.forEach(function(b){b.classList.add("done");});
    var t=val("topic"); document.getElementById("s-topic").textContent=t?("Looking at: "+t):"";
    for(var k=0;k<4;k++){var p=document.getElementById("s"+k), v=val("q"+k);
      p.textContent=v||"(left blank, and that's allowed)"; p.className=v?"":"empty";}
    sum.scrollIntoView({block:"nearest"});
  }
  next.onclick=function(){ if(cur<steps.length-1){show(cur+1);document.getElementById("q"+cur).focus();} else summary(); };
  back.onclick=function(){ if(cur>0)show(cur-1); };
  document.getElementById("edit").onclick=function(){show(3);};
  document.getElementById("reset").onclick=function(){
    topic.value=""; for(var k=0;k<4;k++)document.getElementById("q"+k).value="";
    document.getElementById("copied").textContent=""; show(0); topic.focus();
  };
  [].forEach.call(document.querySelectorAll("#chips button"),function(b){
    b.onclick=function(){topic.value=b.textContent; show(0); document.getElementById("q0").focus();};
  });
  function notes(){
    var Q=["What do I currently think?","What am I assuming?","What might prove me wrong?","What did I discover by looking?"];
    var s="My notes (A Field Guide for Anyone)\\n";
    if(val("topic"))s+="Looking at: "+val("topic")+"\\n";
    for(var k=0;k<4;k++)s+="\\n"+Q[k]+"\\n"+(val("q"+k)||"(blank)")+"\\n";
    return s;
  }
  document.getElementById("copy").onclick=function(){
    var msg=document.getElementById("copied"), text=notes();
    function fallback(){var ta=document.createElement("textarea");ta.value=text;ta.style.position="fixed";ta.style.opacity="0";
      document.body.appendChild(ta);ta.select();var ok=false;try{ok=document.execCommand("copy");}catch(e){}
      document.body.removeChild(ta);msg.textContent=ok?"Copied.":"Couldn't copy. Select the notes and copy by hand.";}
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(function(){msg.textContent="Copied.";},fallback);}
    else fallback();
  };
  show(0);
})();
</script>
"""

def check_complete(src_blocks, page):
    text = html.unescape(re.sub(r"<[^>]+>", "", page))
    text = re.sub(r"\s+", " ", text).lower()
    bad = []
    for b in src_blocks:
        for ln in b:
            ln = re.sub(r"^#\s*", "", ln)
            ln = re.sub(r"\s+", " ", ln).strip()
            if ln.lower() not in text: bad.append(ln)
    return bad

def field_guide():
    bl = blocks(FG_SRC)
    title = re.sub(r"^#\s*", "", bl[0][0])
    sub1, sub2 = bl[0][1], bl[0][2]
    intro = bl[1]
    body_blocks, closing = bl[2:-1], bl[-1]
    # merge a lone heading block (e.g. "4. ..." followed by a blank line) with the next block
    merged = []
    for b in body_blocks:
        if merged and len(merged[-1]) == 1 and (re.match(r"^\d+\.\s", merged[-1][0]) or merged[-1][0] == "How to use this"):
            merged[-1] = merged[-1] + b
        else:
            merged.append(b)
    toc, sec = [], []
    for b in merged:
        h = b[0]
        m = re.match(r"^(\d+)\.\s+(.*)$", h)
        sid = f"s{m.group(1)}" if m else "how"
        toc.append(f'<a href="#{sid}">{e(h)}</a>')
        sec.append(f'  <h2 id="{sid}">{e(h)}</h2>')
        for ln in b[1:]:
            if ln in FG_PULL: sec.append(f'  <blockquote class="pull">{e(ln)}</blockquote>')
            else: sec.append(f"  <p>{e(ln)}</p>")
    page = head("A Field Guide for Anyone",
                "How to think a little more clearly and stay a little more present. No background required. Try the four questions, then read the eight short tools.",
                "field-guide.html")
    page += f"""
  <header class="page">
    <span class="eyebrow"><span class="sans">Tree of Life · Try it</span></span>
    <h1>{e(title.title().replace("For", "for"))}</h1>
    <p class="sub">{e(sub1)}<br>{e(sub2)}</p>
    <a class="back" href="index.html">← Home</a>
  </header>
  <nav class="trail" aria-label="Site">
    <a href="index.html">Home</a>
    <a href="#try">Try the four questions</a>
    <a href="#guide">Read the guide</a>
    <a href="operating-manual.html">The Operating Manual →</a>
    <a href="index.html#explore">The Forest</a>
    <a href="{FG_SRC}">Raw .md</a>
  </nav>
{TRYIT}
  <article class="prose guide" id="guide">
    <span class="eyebrow">The full guide</span>
    <p class="epigraph">{e(intro[0])}</p>
"""
    for ln in intro[1:]: page += f"    <p>{e(ln)}</p>\n"
    page += '    <nav class="toc" aria-label="Sections">' + "".join(toc) + "</nav>\n"
    page += "\n".join(sec) + "\n"
    page += '    <div class="closing">\n' + "".join(f"      <p>{e(ln)}</p>\n" for ln in closing) + "    </div>\n"
    page += f"""    <div class="nextdoor">
      <a class="btn" href="operating-manual.html">Next: The Operating Manual →</a>
      <a class="btn ghost" href="index.html#explore">Explore the Forest</a>
      <a class="btn ghost" href="index.html">Home</a>
    </div>
    <p class="note" style="margin-top:1.6rem;">This page is generated from the raw source,
      <a href="{FG_SRC}">{FG_SRC}</a>, so the two cannot drift apart. Spread it if it's useful. Prune it if it isn't.</p>
  </article>
  <footer class="foot">Transparent by design: every file is raw and inspectable.<br>
    Permission to change your mind without losing your place in the room.</footer>
"""
    page += FOOT
    return bl, page

def operating_manual():
    bl = blocks(OM_SRC)
    title = re.sub(r"^#\s*", "", bl[0][0])
    sub1, sub2 = bl[0][1], bl[0][2]
    intro, steps, breath, closing = bl[1], bl[2], bl[3], bl[4]
    page = head("The Operating Manual",
                "How to explore dangerous ideas without becoming an idiot. Ten steps. No background required. Works for anyone, about anything.",
                "operating-manual.html")
    toc = []
    body = []
    for ln in steps:
        m = re.match(r"^(\d+)\.\s+(.*)$", ln)
        if ln == "The Ten Steps":
            body.append(f'  <h2 id="steps">{e(ln)}</h2>')
        elif m:
            n = m.group(1)
            toc.append(f'<a href="#step-{n}">{n}. {e(m.group(2))}</a>')
            body.append(f'  <h3 class="step" id="step-{n}"><span class="n">{n}.</span> {e(m.group(2))}</h3>')
        elif ln.startswith("The tell:"):
            body.append(f'  <p class="tell"><b>The tell:</b> {e(ln[len("The tell:"):].strip())}</p>')
        else:
            body.append(f"  <p>{e(ln)}</p>")
    page += f"""
  <header class="page">
    <span class="eyebrow"><span class="sans">Tree of Life · Understand it</span></span>
    <h1>{e(title.title())}</h1>
    <p class="sub">{e(sub1)}<br>{e(sub2)}</p>
    <a class="back" href="index.html">← Home</a>
  </header>
  <nav class="trail" aria-label="Site">
    <a href="index.html">Home</a>
    <a href="field-guide.html">← A Field Guide for Anyone</a>
    <a href="#steps">The Ten Steps</a>
    <a href="#breath">In one breath</a>
    <a href="index.html#explore">The Forest</a>
    <a href="index.html#file=rooms/workbench.md">The Workbench</a>
    <a href="{OM_SRC}">Raw .md</a>
  </nav>
  <article class="prose guide">
"""
    for ln in intro:
        page += (f'    <blockquote class="pull">{e(ln)}</blockquote>\n' if ln in OM_PULL else f"    <p>{e(ln)}</p>\n")
    page += '    <nav class="toc" aria-label="Steps">' + "".join(toc) + "</nav>\n"
    page += "\n".join(body) + "\n"
    page += f'  <h2 id="breath">{e(breath[0])}</h2>\n' + "".join(f"  <p>{e(ln)}</p>\n" for ln in breath[1:])
    page += '  <div class="closing">\n'
    for ln in closing:
        cls = ' class="sig"' if ln.startswith("—") else ""
        page += f"    <p{cls}>{e(ln)}</p>\n"
    page += "  </div>\n"
    page += f"""    <div class="nextdoor">
      <a class="btn" href="index.html#explore">Explore the Forest →</a>
      <a class="btn ghost" href="index.html#file=rooms/workbench.md">Open the Workbench</a>
      <a class="btn ghost" href="field-guide.html">← The Field Guide</a>
      <a class="btn ghost" href="index.html">Home</a>
    </div>
    <p class="note" style="margin-top:1.6rem;">This page is generated from the raw source,
      <a href="{OM_SRC}">{OM_SRC}</a>, so the two cannot drift apart. Nothing here was softened.</p>
  </article>
  <footer class="foot">Explore freely. Hold loosely. Correct quickly. Come home.</footer>
"""
    page += FOOT
    return bl, page

def main():
    ok = True
    for fn, out in [(field_guide, "field-guide.html"), (operating_manual, "operating-manual.html")]:
        bl, page = fn()
        missing = check_complete(bl, page)
        open(out, "w", encoding="utf-8").write(page)
        print(f"{out}: {len(page)//1024}k written, source lines missing: {len(missing)}")
        for m in missing: print("   MISSING:", m); ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
