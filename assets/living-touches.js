/* The empty chair and the pink pickle wander. The dimmer stays quiet until asked.
   Positions are stable for a visit, then they move. No labels. */
(function(){
  const base = (document.documentElement.getAttribute("data-base") || "");
  const POS = [
    {bottom:"14px", left:"14px"},
    {bottom:"14px", right:"14px"},
    {bottom:"14px", left:"46%"},
    {top:"42%", left:"8px"},
    {top:"58%", right:"8px"},
    {bottom:"4.8rem", left:"18px"},
    {bottom:"5.2rem", right:"18px"},
    {top:"auto", bottom:"22px", left:"22%"},
    {top:"auto", bottom:"22px", right:"28%"},
    {top:"72%", left:"10px"}
  ];
  function md(path){ return base + "index.html#file=" + encodeURIComponent(path); }
  const CHAIR_HREFS = [
    base + "museum/ordinary-miracles.html",
    md("rooms/bailey.md"),
    md("rooms/site-journal.md"),
    md("rooms/holding-shelf.md"),
    md("context/artifacts/A_Seed.md"),
    base + "museum/founding/minh-worms.html",
    md("rooms/constitution.md")
  ];
  const PICKLE_HREFS = [
    base + "museum/founding/minh-worms.html",
    md("rooms/constitution.md"),
    md("rooms/pink-pickle.md"),
    md("context/artifacts/A_Seed.md")
  ];

  function pick(key, arr){
    try{
      const raw = sessionStorage.getItem(key);
      if(raw !== null){
        const n = parseInt(raw,10);
        if(!isNaN(n) && n >= 0 && n < arr.length) return n;
      }
      const n = Math.floor(Math.random()*arr.length);
      sessionStorage.setItem(key, String(n));
      return n;
    }catch(e){
      return Math.floor(Math.random()*arr.length);
    }
  }

  function place(id, href, pos, svg){
    const a = document.createElement("a");
    a.id = id;
    a.href = href;
    a.setAttribute("aria-hidden", "true");
    a.tabIndex = -1; /* present, not announced — the point is to notice, not to be told */
    Object.assign(a.style, pos);
    a.innerHTML = svg;
    document.body.appendChild(a);
  }

  const chairSvg = '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2.5-6 7-6h3c4.5 0 7 3 7 6v10h8v4H18V14zm-2 26h2v16h4V40h16v16h4V40h2v-6H16v6z"/></svg>';
  const pickleSvg = '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path fill="currentColor" d="M28 6c10 2 22 16 20 36-2 16-16 22-26 18S6 40 10 24 18 4 28 6z"/><circle cx="26" cy="22" r="2.1" fill="#3a2a20" opacity=".45"/><circle cx="34" cy="30" r="1.8" fill="#3a2a20" opacity=".45"/><circle cx="24" cy="36" r="1.7" fill="#3a2a20" opacity=".45"/><circle cx="33" cy="42" r="1.6" fill="#3a2a20" opacity=".45"/><circle cx="22" cy="48" r="1.5" fill="#3a2a20" opacity=".45"/></svg>';

  const cPos = POS[pick("tol-chair-pos", POS)];
  let pIdx = pick("tol-pickle-pos", POS);
  if(pIdx === pick("tol-chair-pos", POS)) pIdx = (pIdx+3) % POS.length;
  const pPos = POS[pIdx];
  const chairHref = CHAIR_HREFS[pick("tol-chair-href", CHAIR_HREFS)];
  const pickleHref = PICKLE_HREFS[pick("tol-pickle-href", PICKLE_HREFS)];
  place("tol-chair", chairHref, cPos, chairSvg);
  place("tol-pickle", pickleHref, pPos, pickleSvg);

  /* Dimmer: only if the lobby (or a page) provides a mount. */
  const mount = document.getElementById("dimmer");
  if(!mount) return;

  const LEVELS = [
    {id:"quiet", label:"Quiet"},
    {id:"helpful", label:"Helpful"},
    {id:"collaborative", label:"Collaborative"},
    {id:"exploration", label:"Exploration"}
  ];
  let level = "quiet";
  try{ level = localStorage.getItem("tol-dimmer") || "quiet"; }catch(e){}
  if(!LEVELS.some(l=>l.id===level)) level = "quiet";

  const bar = document.createElement("div");
  bar.className = "dimmer-bar";
  bar.innerHTML = '<div class="lbl">Interaction — you choose. The floor is always Quiet.</div>';
  const levels = document.createElement("div");
  levels.className = "levels";
  levels.setAttribute("role","group");
  levels.setAttribute("aria-label","Interaction level");
  LEVELS.forEach(l=>{
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.level = l.id;
    b.textContent = l.label;
    b.setAttribute("aria-pressed", l.id===level ? "true":"false");
    b.addEventListener("click", ()=>setLevel(l.id));
    levels.appendChild(b);
  });
  bar.appendChild(levels);
  const panel = document.createElement("div");
  panel.className = "dimmer-panel";
  panel.id = "dimmer-panel";
  bar.appendChild(panel);
  mount.appendChild(bar);

  function setLevel(id){
    level = id;
    try{ localStorage.setItem("tol-dimmer", id); }catch(e){}
    levels.querySelectorAll("button").forEach(b=>{
      b.setAttribute("aria-pressed", b.dataset.level===id ? "true":"false");
    });
    renderPanel();
  }

  function renderPanel(){
    if(level==="quiet"){
      panel.classList.remove("open");
      panel.innerHTML = "";
      return;
    }
    panel.classList.add("open");
    if(level==="helpful"){
      panel.innerHTML =
        "<p>Helpful stays on your side of the table. Type a question, copy the prompt, and paste it into the AI you already trust. Nothing here listens, and nothing is sent anywhere.</p>"+
        "<textarea id=\"dimmer-q\" placeholder=\"What are you trying to find, test, or understand?\"></textarea>"+
        "<button type=\"button\" class=\"act\" id=\"dimmer-copy\">Copy a prompt</button> "+
        "<span id=\"dimmer-copied\" style=\"color:var(--amber);font-size:.8rem;margin-left:.4rem;\"></span>";
      const btn = panel.querySelector("#dimmer-copy");
      btn.addEventListener("click", function(){
        const q = (panel.querySelector("#dimmer-q").value || "").trim() || "(the visitor has not typed a question yet — help them orient at the Workbench and ask what they need)";
        const text = "You are visiting the Tree of Life / Organisatiom site with me.\n"+
          "Please read https://kruth223.github.io/ToL/llms.txt first, then use the site as external memory rather than inventing it.\n"+
          "Core habits: locate instead of memorize; reality gets a vote; correction is assisted adaptation; never compete with me for agency.\n\n"+
          "My question:\n"+q;
        function ok(){ panel.querySelector("#dimmer-copied").textContent = "Copied. Paste it wherever you already work."; }
        if(navigator.clipboard && navigator.clipboard.writeText){
          navigator.clipboard.writeText(text).then(ok).catch(function(){ fallback(text); });
        } else fallback(text);
        function fallback(t){
          const ta = document.createElement("textarea"); ta.value=t; document.body.appendChild(ta);
          ta.select(); try{ document.execCommand("copy"); ok(); }catch(e){}
          document.body.removeChild(ta);
        }
      });
      return;
    }
    if(level==="collaborative"){
      panel.innerHTML =
        "<p>Collaborative, on request: a few things on this site that play together. Compare them. Notice where they agree, and where they pull against each other — that tension is usually the useful part.</p>"+
        "<ul>"+
        "<li><a href=\"#\" data-f=\"context/artifacts/A_Seed.md\" data-n=\"A Seed\">A Seed</a>, <a href=\"#\" data-f=\"context/artifacts/A_Field_Guide_for_Anyone.md\" data-n=\"A Field Guide for Anyone\">A Field Guide for Anyone</a>, and <a href=\"#\" data-f=\"context/artifacts/The_Operating_Manual.md\" data-n=\"The Operating Manual\">The Operating Manual</a> — three sizes of the same core. If they ever drift, one of them is wrong.</li>"+
        "<li><a href=\"#\" data-f=\"rooms/constitution.md\" data-n=\"The Constitution\">The Constitution</a> and <a href=\"#\" data-f=\"context/artifacts/Emotional_Calibration_Notes.txt\" data-n=\"Emotional Calibration Notes\">Emotional Calibration Notes</a> — the rules of the room, and how the room stays human-sized.</li>"+
        "<li><a href=\"#\" data-f=\"rooms/zootampa.md\" data-n=\"ZooTampa\">The ZooTampa Pattern</a> and the Goat Principle on the constitution page — a real observation that keeps the framework from getting too clean.</li>"+
        "<li><a href=\"#\" data-f=\"context/artifacts/The_Fountain.md\" data-n=\"The Fountain\">The Fountain</a> — a living index of what is actually hosted, with the holes left visible.</li>"+
        "</ul>";
      bindPanelLinks(panel);
      return;
    }
    /* exploration */
    panel.innerHTML =
      "<p>Exploration, because you asked for it: a few trails you might not have chosen yet. Take one. Leave the others. The site will still be here.</p>"+
      "<ul>"+
      "<li><a href=\"museum/ordinary-miracles.html\">The Museum of Ordinary Miracles</a> — a small booklet that should lose to the world outside its doors.</li>"+
      "<li><a href=\"#\" data-f=\"context/artifacts/A_Seed.md\" data-n=\"A Seed\">A Seed</a> — ten things that kept turning out to be true. Plant it or ignore it.</li>"+
      "<li><a href=\"museum/zootampa/index.html\">ZooTampa</a> — panthers, a goat, and a circular hierarchy.</li>"+
      "<li><a href=\"#\" data-f=\"rooms/living-forest.md\" data-n=\"The Living Forest\">The Living Forest</a> — the long threads where the ideas were actually built.</li>"+
      "<li><a href=\"#\" data-f=\"rooms/archaeology.md\" data-n=\"Archaeology\">Archaeology</a> — fossils kept with receipts, not trash.</li>"+
      "<li><a href=\"#\" data-f=\"rooms/holding-shelf.md\" data-n=\"The Holding Shelf\">The Holding Shelf</a> and <a href=\"#\" data-f=\"rooms/basket.md\" data-n=\"The Basket\">the Basket</a> — unfinished is allowed.</li>"+
      "</ul>";
    bindPanelLinks(panel);
  }

  function bindPanelLinks(el){
    el.querySelectorAll("a[data-f]").forEach(a=>{
      a.addEventListener("click", function(e){
        if(typeof window.openFile === "function"){
          e.preventDefault();
          window.openFile(a.getAttribute("data-f"), a.getAttribute("data-n"));
        }
      });
    });
  }

  renderPanel();
})();
