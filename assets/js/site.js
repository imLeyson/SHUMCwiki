/* SHUMC鼠鼠茶屋 Wiki：侧边栏、页内目录、页底导航框、物品格悬停提示、站内搜索、菜单图灯箱。无需构建。 */
(function () {
  "use strict";
  var NAV = window.SHUMC_NAV || [];
  var GROUPS = window.SHUMC_GROUPS || [];
  var gIcon = {};
  GROUPS.forEach(function (g) { gIcon[g.name] = g.icon; });
  var here = (location.pathname.split("/").pop() || "index.html").split("?")[0] || "index.html";
  if (!/\.html$/.test(here)) here = "index.html";
  var forcedPage = document.documentElement.getAttribute("data-page");
  if (forcedPage) here = forcedPage;

  function el(tag, attrs, html) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function slug(text, used) {
    var base = text.replace(/[\s·、，。：:（）()\/【】「」？！!?,.]+/g, "-").replace(/^-+|-+$/g, "").toLowerCase() || "sec";
    var s = base, i = 2;
    while (used[s]) s = base + "-" + i++;
    used[s] = 1;
    return s;
  }

  /* ---- 给标题补 id ---- */
  var main = document.querySelector("main.content");
  var used = {};
  if (main) {
    main.querySelectorAll("h2, h3").forEach(function (h) {
      if (!h.id) h.id = slug(h.textContent, used); else used[h.id] = 1;
    });
  }

  /* ---- 侧边栏（按「想做什么」分组） ---- */
  var side = document.getElementById("sidebar");
  if (side) {
    var lastGroup = null, ul = null;
    NAV.forEach(function (p) {
      if (p.group !== lastGroup) {
        lastGroup = p.group;
        side.appendChild(el("div", { "class": "nav-title" }, (gIcon[p.group] ? '<img src="' + gIcon[p.group] + '" alt="">' : "") + esc(p.group || "目录")));
        ul = el("ul");
        side.appendChild(ul);
      }
      var li = el("li");
      var a = el("a", { href: p.href, "class": "nav-link", title: p.desc || "" },
        '<img class="px" src="' + p.icon + '" alt="">' + "<span>" + esc(p.title) + "</span>");
      li.appendChild(a);
      if (p.href === here) {
        li.className = "current";
        a.setAttribute("aria-current", "page");
        if (main) {
          var toc = el("ul", { "class": "toc" });
          main.querySelectorAll("h2").forEach(function (h) {
            var t = el("li");
            t.appendChild(el("a", { href: "#" + h.id }, esc(h.textContent.trim())));
            toc.appendChild(t);
          });
          if (toc.children.length) li.appendChild(toc);
        }
      }
      ul.appendChild(li);
    });
    side.addEventListener("click", function (e) { if (e.target.closest("a")) document.body.classList.remove("nav-open"); });
    var shade = el("div", { "class": "nav-shade" });
    document.body.appendChild(shade);
    shade.addEventListener("click", function () { document.body.classList.remove("nav-open"); });
    var cur = side.querySelector("li.current");
    if (cur) { try { side.scrollTop = Math.max(0, cur.offsetTop - 80); } catch (e) {} }
  }
  var toggle = document.querySelector(".menu-toggle");
  if (toggle) toggle.addEventListener("click", function () { document.body.classList.toggle("nav-open"); });

  /* ---- 上一页 / 下一页 + 页底导航框 ---- */
  var idx = NAV.findIndex(function (p) { return p.href === here; });
  if (main && idx >= 0) {
    var pn = el("nav", { "class": "page-nav" });
    if (idx > 0) pn.appendChild(el("a", { href: NAV[idx - 1].href, "class": "prev" }, "<small>← 上一页</small>" + esc(NAV[idx - 1].title)));
    if (idx < NAV.length - 1) pn.appendChild(el("a", { href: NAV[idx + 1].href, "class": "next" }, "<small>下一页 →</small>" + esc(NAV[idx + 1].title)));
    main.appendChild(pn);
  }
  if (main && NAV.length) {
    var nb = el("details", { "class": "navbox" });
    if (window.matchMedia && window.matchMedia("(min-width: 960px)").matches) nb.setAttribute("open", "");
    var html = "<summary>SHUMC鼠鼠茶屋 百科目录</summary>";
    var order = GROUPS.length ? GROUPS.map(function (g) { return g.name; }) : NAV.map(function (p) { return p.group; }).filter(function (g, i, a) { return a.indexOf(g) === i; });
    order.forEach(function (g) {
      var links = NAV.filter(function (p) { return p.group === g; }).map(function (p) {
        return '<a href="' + p.href + '"' + (p.href === here ? ' class="cur" aria-current="page"' : "") + ">" + esc(p.title) + "</a>";
      });
      if (!links.length) return;
      html += '<div class="nb-row"><div class="nb-group">' + (gIcon[g] ? '<img src="' + gIcon[g] + '" alt="">' : "") + esc(g) + '</div><div class="nb-links">' + links.join("") + "</div></div>";
    });
    nb.innerHTML = html;
    main.appendChild(nb);
  }

  /* ---- 物品格悬停提示（MC 式紫边黑底；手机上点一下出现，再点别处收起） ---- */
  var tip = el("div", { "class": "mc-tip", role: "tooltip" });
  document.body.appendChild(tip);
  var tipFor = null;
  function showTip(slot, x, y) {
    var name = slot.getAttribute("data-tip");
    if (!name) return;
    var lore = slot.getAttribute("data-lore") || "", id = slot.getAttribute("data-id") || "", r = slot.getAttribute("data-rarity") || "";
    var col = slot.getAttribute("data-color");
    var h = '<div class="tn' + (r ? " r-" + r : "") + '"' + (col && /^#[0-9a-f]{6}$/i.test(col) ? ' style="color:' + col + '"' : "") + ">" + esc(name) + "</div>";
    lore.split("\n").forEach(function (l) { if (l) h += '<div class="tl">' + esc(l) + "</div>"; });
    if (id) h += '<div class="tid">' + esc(id) + "</div>";
    tip.innerHTML = h;
    tip.classList.add("open");
    tipFor = slot;
    place(x, y);
  }
  function place(x, y) {
    var w = tip.offsetWidth, hh = tip.offsetHeight, vw = window.innerWidth, vh = window.innerHeight;
    var left = x + 14, top = y - hh - 10;
    if (left + w > vw - 6) left = Math.max(6, x - w - 14);
    if (top < 6) top = y + 18;
    if (top + hh > vh - 6) top = vh - hh - 6;
    tip.style.left = left + "px"; tip.style.top = top + "px";
  }
  function hideTip() { tip.classList.remove("open"); tipFor = null; }
  document.addEventListener("mouseover", function (e) {
    var s = e.target.closest && e.target.closest(".slot[data-tip]");
    if (s && s !== tipFor) showTip(s, e.clientX, e.clientY);
    else if (!s && tipFor) hideTip();
  });
  document.addEventListener("mousemove", function (e) { if (tipFor) place(e.clientX, e.clientY); });
  document.addEventListener("click", function (e) {
    var s = e.target.closest && e.target.closest(".slot[data-tip]");
    if (s) {
      var r = s.getBoundingClientRect();
      if (tipFor === s && e.pointerType !== "mouse") hideTip(); else showTip(s, r.left + r.width / 2, r.top);
    } else if (tipFor) hideTip();
  });
  document.addEventListener("focusin", function (e) {
    var s = e.target.closest && e.target.closest(".slot[data-tip]");
    if (s) { var r = s.getBoundingClientRect(); showTip(s, r.left + r.width / 2, r.top); }
  });
  window.addEventListener("scroll", function () { if (tipFor && !matchMedia("(hover: hover)").matches) hideTip(); }, { passive: true });

  /* ---- 灯箱（点击菜单图看带按钮说明的完整图） ---- */
  var lb = el("div", { "class": "lightbox" });
  document.body.appendChild(lb);
  lb.addEventListener("click", function () { lb.classList.remove("open"); lb.innerHTML = ""; });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { lb.classList.remove("open"); lb.innerHTML = ""; closeResults(); hideTip(); } });
  document.querySelectorAll("figure.menu-shot a").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      var cap = a.parentNode.querySelector("figcaption");
      lb.innerHTML = '<div class="lb-cap">' + (cap ? esc(cap.textContent) : "") + "（点任意处关闭）</div>";
      var img = el("img", { src: a.getAttribute("href"), alt: cap ? cap.textContent.replace(/\s*·\s*点图看每个按钮的说明\s*$/, "") + "（完整菜单图）" : "完整菜单图" });
      lb.appendChild(img);
      lb.classList.add("open");
    });
  });

  /* ---- 站内搜索：先读预先生成的 assets/search-index.json（tools/build_search.py），读不到再现场抓页面 ---- */
  var input = document.getElementById("search");
  var box = document.getElementById("search-results");
  var index = null, loading = null, activeIdx = -1;
  var CACHE = "shumc-search-v38";

  function crawl() {
    return Promise.all(NAV.map(function (p) {
      return fetch(p.href).then(function (r) { return r.text(); }).then(function (html) {
        var doc = new DOMParser().parseFromString(html, "text/html");
        var m = doc.querySelector("main.content");
        if (!m) return [];
        var u = {}, out = [];
        var cur = { p: p.title, h: p.href, id: "", t: p.title, x: "" };
        m.querySelectorAll("h2, h3").forEach(function (h) { if (!h.id) h.id = slug(h.textContent, u); else u[h.id] = 1; });
        m.querySelectorAll("h1, h2, h3, p, li, td, th, figcaption, .i-name, .i-sub, .card-title, .card-desc, .t-name, .t-note").forEach(function (n) {
          if (/^H[23]$/.test(n.tagName)) { out.push(cur); cur = { p: p.title, h: p.href, id: n.id, t: n.textContent.trim(), x: "" }; }
          else if (n.tagName !== "H1" && !(n.parentElement && n.parentElement.closest("li, td, p"))) cur.x += " " + n.textContent.replace(/\s+/g, " ");
        });
        out.push(cur);
        return out;
      }).catch(function () { return []; });
    })).then(function (lists) { return { sections: [].concat.apply([], lists), items: [] }; });
  }
  function buildIndex() {
    if (loading) return loading;
    try {
      var cached = sessionStorage.getItem(CACHE);
      if (cached) { index = JSON.parse(cached); return (loading = Promise.resolve(index)); }
    } catch (e) {}
    loading = fetch("assets/search-index.json").then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(crawl).then(function (d) {
      index = d;
      try { sessionStorage.setItem(CACHE, JSON.stringify(d)); } catch (e) {}
      return d;
    });
    return loading;
  }
  function highlight(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) { if (t) out = out.split(esc(t)).join("<mark>" + esc(t) + "</mark>"); });
    return out;
  }
  function closeResults() { if (box) { box.classList.remove("open"); activeIdx = -1; } }
  function runSearch(q) {
    q = q.trim();
    if (!q) { closeResults(); return; }
    var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    buildIndex().then(function (d) {
      var html = "", n = 0, seenName = {};
      /* 物品查询：名字 / 别名 / 全拼 / 首字母，最多 5 件，链到 items-db.html#id */
      var qq = terms.join(""), dbHits = [];
      (d.db || []).forEach(function (it, i) {
        var name = it.n.toLowerCase(), sc = 0;
        if (name === qq) sc = 100;
        else if (name.indexOf(qq) === 0) sc = 85;
        else if (terms.every(function (t) { return name.indexOf(t) >= 0; })) sc = 70;
        (it.a || []).forEach(function (a) { a = a.toLowerCase(); if (a === qq) sc = Math.max(sc, 75); else if (a.indexOf(qq) >= 0) sc = Math.max(sc, 55); });
        if (/^[a-z0-9]+$/.test(qq) && it.py) {
          if (it.py === qq || it.pi === qq) sc = Math.max(sc, 80);
          else if (it.py.indexOf(qq) === 0) sc = Math.max(sc, 60);
          else if (qq.length >= 2 && it.pi.indexOf(qq) === 0) sc = Math.max(sc, 58);
        }
        if (sc) dbHits.push({ it: it, sc: sc, i: i });
      });
      dbHits.sort(function (a, b) { return b.sc - a.sc || a.i - b.i; });
      dbHits.slice(0, 5).forEach(function (h) {
        var it = h.it;
        seenName[it.n] = 1;
        html += '<a href="' + it.h + '"><span class="slot"><img src="' + it.i + '" alt=""></span><span class="r-body"><span class="r-title"><span class="r-kind">物品</span>' +
          highlight(it.n, terms) + '</span><span class="r-page">' + esc(it.p) + "</span>" + (it.d ? '<div class="r-snip">' + esc(it.d) + "</div>" : "") + "</span></a>";
      });
      if (dbHits.length > 5) html += '<a href="items-db.html?q=' + encodeURIComponent(q) + '"><span class="r-body"><span class="r-title">在物品查询里看全部 ' + dbHits.length + ' 件</span></span></a>';
      n = dbHits.length ? 2 : 0;
      (d.items || []).forEach(function (it) {
        if (n >= 4 || seenName[it.n]) return;
        var name = it.n.toLowerCase();
        if (terms.every(function (t) { return name.indexOf(t) >= 0; })) {
          n++;
          html += '<a href="' + it.h + '"><span class="slot"><img src="' + it.i + '" alt=""></span><span class="r-body"><span class="r-title"><span class="r-kind">物品</span>' +
            highlight(it.n, terms) + '</span><span class="r-page">' + esc(it.p) + "</span>" + (it.d ? '<div class="r-snip">' + esc(it.d) + "</div>" : "") + "</span></a>";
        }
      });
      var scored = [];
      (d.sections || []).forEach(function (s) {
        var title = s.t.toLowerCase(), text = s.x.toLowerCase(), score = 0, ok = true;
        terms.forEach(function (t) {
          var inT = title.indexOf(t) >= 0, inX = text.indexOf(t) >= 0;
          if (!inT && !inX) ok = false;
          score += (inT ? 10 : 0) + (inX ? 1 + Math.min(5, text.split(t).length - 1) : 0);
        });
        if (ok) scored.push({ s: s, score: score });
      });
      scored.sort(function (a, b) { return b.score - a.score; });
      scored.slice(0, 14).forEach(function (r) {
        var s = r.s, t0 = terms[0], pos = s.x.toLowerCase().indexOf(t0);
        var snip = pos >= 0 ? s.x.slice(Math.max(0, pos - 24), pos + 60) : s.x.slice(0, 80);
        html += '<a href="' + s.h + (s.id ? "#" + s.id : "") + '"><span class="r-body"><span class="r-title">' + highlight(s.t, terms) +
          '</span><span class="r-page">' + esc(s.p) + '</span><div class="r-snip">…' + highlight(snip.trim(), terms) + "…</div></span></a>";
      });
      box.innerHTML = html || '<div class="r-empty">没有找到「' + esc(q) + '」。试试指令名（如 /sell）或玩法名（如 锦鲤）。</div>';
      box.classList.add("open");
      activeIdx = -1;
    });
  }
  if (input && box) {
    var timer;
    input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { runSearch(input.value); }, 120); });
    input.addEventListener("focus", function () { buildIndex(); if (input.value.trim()) runSearch(input.value); });
    input.addEventListener("keydown", function (e) {
      var links = box.querySelectorAll("a");
      if (!links.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        activeIdx = (activeIdx + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links.forEach(function (l, i) { l.classList.toggle("active", i === activeIdx); });
      } else if (e.key === "Enter") {
        (links[activeIdx >= 0 ? activeIdx : 0]).click();
      }
    });
    document.addEventListener("click", function (e) { if (!e.target.closest(".search-wrap")) closeResults(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== input && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); input.focus(); }
    });
  }
})();

/* QQ 群一键加群：手机上直接唤起 QQ 打开群资料卡；同时复制群号，电脑或未装 QQ 时可手动搜索 */
(function () {
  function toast(msg) {
    var t = document.createElement("div");
    t.className = "qq-toast";
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add("show"); }, 10);
    setTimeout(function () { t.classList.remove("show"); setTimeout(function () { t.remove(); }, 300); }, 2600);
  }
  function fallback(text) {
    var ta = document.createElement("textarea");
    ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    ta.remove();
    return Promise.resolve();
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).catch(function () { return fallback(text); });
    return fallback(text);
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".qq-join");
    if (!a) return;
    var num = a.getAttribute("data-qq");
    var mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
    copy(num).catch(function () {}).then(function () {
      toast(mobile ? "正在打开 QQ…群号 " + num + " 已复制" : "群号 " + num + " 已复制，在 QQ 里搜索加群");
    });
    if (!mobile) e.preventDefault();
  });
})();
