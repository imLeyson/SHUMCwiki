/* 物品查询（items-db.html）：读 assets/items-db.json（tools/gen_items.py 生成）。
   搜索：中文名 / 别名 / 全拼 / 首字母；分类筛选；#物品id 打开详情（全站搜索也链到这里）。不用 emoji。 */
(function () {
  var CACHE = "shumc-items-v38";
  var $ = function (id) { return document.getElementById(id); };
  var qEl = $("idb-q"), catsEl = $("idb-cats"), listEl = $("idb-list"), countEl = $("idb-count"), detEl = $("idb-detail"), wrapEl = $("idb-browse");
  if (!qEl || !listEl) return;
  var DB = null, BY = {}, CAT = {}, curCat = "", lastScroll = 0, PAGE = 60, shown = PAGE;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }
  function norm(s) { return String(s || "").toLowerCase().replace(/[\s·・'’\-_]/g, ""); }

  function load() {
    try { var c = sessionStorage.getItem(CACHE); if (c) return Promise.resolve(JSON.parse(c)); } catch (e) {}
    return fetch("assets/items-db.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      try { sessionStorage.setItem(CACHE, JSON.stringify(d)); } catch (e) {}
      return d;
    });
  }

  /* ---------- 搜索打分 ---------- */
  function score(it, q) {
    if (!q) return 1;
    var n = norm(it.n), s = 0;
    if (n === q) s = 100;
    else if (n.indexOf(q) === 0) s = 85;
    else if (n.indexOf(q) >= 0) s = 70;
    (it.a || []).forEach(function (a) { a = norm(a); if (a === q) s = Math.max(s, 75); else if (a.indexOf(q) >= 0) s = Math.max(s, 55); });
    if (/^[a-z0-9]+$/.test(q)) {
      var py = it.py || "", pi = it.pi || "";
      if (py === q || pi === q) s = Math.max(s, 80);
      else if (py.indexOf(q) === 0) s = Math.max(s, 60);
      else if (pi.indexOf(q) === 0) s = Math.max(s, 58);
      else if (py.indexOf(q) >= 0) s = Math.max(s, 40);
      else if (q.length >= 2 && pi.indexOf(q) >= 0) s = Math.max(s, 35);
      if (it.id.indexOf(q) >= 0) s = Math.max(s, 30);
    }
    if (!s && q.length >= 2) {
      if ((it.tg || []).some(function (t) { return norm(t).indexOf(q) >= 0; })) s = 12;
      else if (norm((it.e || []).join(" ")).indexOf(q) >= 0) s = 6;
    }
    if (s && it.x) s -= 1;   // 尚未开放的排在同分的后面
    return s;
  }

  function filtered() {
    var q = norm(qEl.value), out = [];
    DB.items.forEach(function (it, i) {
      if (curCat && it.c !== curCat) return;
      var s = score(it, q);
      if (s > 0) out.push({ it: it, s: s, i: i });
    });
    if (q) out.sort(function (a, b) { return b.s - a.s || a.i - b.i; });
    return out;
  }

  function icon(src, alt, big) {
    return '<span class="slot' + (big ? " big" : "") + '">' + (src ? '<img src="' + esc(src) + '" alt="' + esc(alt || "") + '" loading="lazy">' : "") + "</span>";
  }

  function renderList() {
    var res = filtered(), html = "";
    countEl.textContent = (qEl.value.trim() || curCat ? "找到 " + res.length + " 件" : "共 " + res.length + " 件") +
      (curCat ? "（" + CAT[curCat].n + "）" : "");
    res.slice(0, shown).forEach(function (r) {
      var it = r.it;
      html += '<a class="idb-card' + (it.x ? " notopen" : "") + '" href="#' + it.id + '">' + icon(it.i, "", false) +
        '<span class="idb-cb"><span class="idb-cn">' + esc(it.n) + (it.x ? '<span class="tag t-closed">尚未开放</span>' : "") + "</span>" +
        '<span class="idb-cs">' + esc(CAT[it.c] ? CAT[it.c].n : "") + (it.s ? " · 出售 " + esc(it.s) : "") + "</span>" +
        (it.e && it.e[0] ? '<span class="idb-ce">' + esc(it.e[0]) + "</span>" : "") + "</span></a>";
    });
    if (!res.length) html = '<p class="idb-empty">没有找到「' + esc(qEl.value) + '」。试试别的叫法、拼音首字母（如 cq = 茶签），或者清空分类筛选。</p>';
    listEl.innerHTML = html;
    var more = $("idb-more");
    if (res.length > shown) { more.hidden = false; more.textContent = "再显示 " + Math.min(PAGE, res.length - shown) + " 件（还有 " + (res.length - shown) + " 件）"; }
    else more.hidden = true;
  }

  function renderCats() {
    var cnt = {};
    DB.items.forEach(function (it) { cnt[it.c] = (cnt[it.c] || 0) + 1; });
    var html = '<button type="button" class="chip' + (curCat ? "" : " on") + '" data-c="">全部</button>';
    DB.cats.forEach(function (c) {
      if (!cnt[c.k]) return;
      html += '<button type="button" class="chip' + (curCat === c.k ? " on" : "") + '" data-c="' + c.k + '">' + esc(c.n) + " <small>" + cnt[c.k] + "</small></button>";
    });
    catsEl.innerHTML = html;
  }

  /* ---------- 详情 ---------- */
  function refSlot(ref, n) {
    var ct = n > 1 ? '<b class="ct' + (n >= 1000 ? " long" : "") + '">' + n.toLocaleString() + "</b>" : "";
    if (ref.id && BY[ref.id]) {
      var it = BY[ref.id];
      return '<a class="slot" href="#' + it.id + '" title="' + esc(it.n) + '"><img src="' + esc(it.i) + '" alt="' + esc(it.n) + '">' + ct + "</a>";
    }
    if (ref.mc) {
      var m = DB.mc[ref.mc] || {}, nm = ref.as || m.n || ref.mc;
      return '<span class="slot" title="' + esc(nm) + '">' + (m.i ? '<img src="' + esc(m.i) + '" alt="' + esc(nm) + '">' : "<span>" + esc(nm) + "</span>") + ct + "</span>";
    }
    var t = ref.t || ref.id || "";
    return '<span class="slot txt" title="' + esc(t) + '"><span>' + esc(t.length > 6 ? t.slice(0, 6) + "…" : t) + "</span>" + ct + "</span>";
  }
  function refName(ref) {
    if (ref.id && BY[ref.id]) return BY[ref.id].n;
    if (ref.mc) return ref.as || (DB.mc[ref.mc] || {}).n || ref.mc;
    return ref.t || ref.id || "";
  }
  function link(l, text) { return l ? '<a href="' + esc(l) + '">' + text + "</a>" : text; }

  function obtainHtml(it) {
    if (!it.o.length) return "<p>暂时没有整理到。</p>";
    return "<ul class=\"idb-ul\">" + it.o.map(function (o) {
      if (o.r) {
        var r = o.r, ins = r.ins.map(function (x) { return refSlot(x[0], x[1]); }).join('<span class="plus">+</span>');
        var names = r.ins.map(function (x) { return refName(x[0]) + " ×" + x[1].toLocaleString(); }).join("、");
        return '<li class="idb-rc"><div class="idb-rc-h">' + link(o.l, esc(r.st)) + "</div>" +
          '<div class="idb-rc-row"><span class="slots">' + ins + '</span><span class="idb-arr" aria-hidden="true"></span>' + refSlot({ id: it.id }, r.n) + "</div>" +
          '<div class="idb-rc-t">' + esc(names) + " → " + esc(it.n) + (r.n > 1 ? " ×" + r.n : "") + (r.note ? "（" + esc(r.note) + "）" : "") + "</div></li>";
      }
      return "<li>" + esc(o.t) + (o.l ? ' <a class="idb-more-l" href="' + esc(o.l) + '">详细</a>' : "") + "</li>";
    }).join("") + "</ul>";
  }
  function usesHtml(it) {
    if (!it.u.length) return "<p>没有别的用处（或者只是直接用 / 吃 / 摆，见上面的作用）。</p>";
    var into = it.u.filter(function (u) { return u.into; }), plain = it.u.filter(function (u) { return !u.into; });
    var html = "";
    if (plain.length) html += '<ul class="idb-ul">' + plain.map(function (u) { return "<li>" + esc(u.t) + (u.l ? ' <a class="idb-more-l" href="' + esc(u.l) + '">详细</a>' : "") + "</li>"; }).join("") + "</ul>";
    if (into.length) {
      html += '<p class="idb-sub">拿它当材料能做（' + into.length + " 种）：</p><div class=\"idb-into\">" + into.map(function (u) {
        var t = BY[u.into];
        if (!t) return "";
        return '<a class="idb-card mini" href="#' + t.id + '">' + icon(t.i, "", false) + '<span class="idb-cb"><span class="idb-cn">' + esc(t.n) + (t.x ? '<span class="tag t-closed">尚未开放</span>' : "") +
          '</span><span class="idb-cs">要 ' + u.n.toLocaleString() + " 个 · " + esc(u.st) + "</span></span></a>";
      }).join("") + "</div>";
    }
    return html;
  }

  function showDetail(id) {
    var it = BY[id];
    if (!it) return false;
    var c = CAT[it.c] || { n: "", h: "" };
    var rows = "<dt>分类</dt><dd>" + link(c.h, esc(c.n)) + "</dd>";
    if (it.s) rows += "<dt>出售价</dt><dd>" + esc(it.s) + (it.sc ? '<div class="idb-note">茶屋行情「' + esc(it.sc) + '」类底价，每天随行情浮动，以 /hangqing 为准</div>' : "") + "</dd>";
    if (it.st) rows += "<dt>堆叠</dt><dd>" + it.st + "</dd>";
    if (it.tg && it.tg.length) rows += "<dt>标签</dt><dd>" + it.tg.map(function (t) { return '<span class="tag' + (t === "尚未开放" ? " t-closed" : "") + '">' + esc(t) + "</span>"; }).join(" ") + "</dd>";
    if (it.a && it.a.length) rows += "<dt>别名</dt><dd>" + esc(it.a.join("、")) + "</dd>";
    var w = it.w || {};
    var wiki = w.h ? '<a href="' + esc(w.h) + '">' + esc(w.p || w.h) + (w.s ? " · " + esc(w.s) : "") + "</a>" : "";
    detEl.innerHTML =
      '<p class="idb-back"><a href="#" id="idb-back">返回物品列表</a></p>' +
      (it.x ? '<div class="callout warn"><p><strong>尚未开放</strong>：这件东西已经写进插件，但线上服还没打开这个功能，现在游戏里拿不到。开放后以游戏内为准。</p></div>' : "") +
      '<div class="idb-top"><aside class="infobox idb-ib"><div class="ib-title idb-title">' + esc(it.n) + '</div><div class="ib-img">' + icon(it.i, it.n, true) + "</div><dl>" + rows + "</dl></aside>" +
      '<div class="idb-main"><h2 class="idb-h">作用</h2>' + (it.e && it.e.length ? '<ul class="idb-ul">' + it.e.map(function (e) { return "<li>" + esc(e) + "</li>"; }).join("") + "</ul>" : "<p>暂时没有整理到。</p>") +
      (wiki ? '<p class="idb-wiki">百科里讲它的地方：' + wiki + "</p>" : "") + "</div></div>" +
      '<h2 class="idb-h">获取方式</h2>' + obtainHtml(it) +
      '<h2 class="idb-h">用途</h2>' + usesHtml(it);
    document.title = it.n + " · 物品查询 · SHUMC鼠鼠茶屋 新手百科";
    wrapEl.hidden = true;
    detEl.hidden = false;
    $("idb-back").addEventListener("click", function (e) { e.preventDefault(); history.pushState(null, "", location.pathname + location.search); route(); window.scrollTo(0, lastScroll); });
    window.scrollTo(0, 0);
    return true;
  }

  var baseTitle = document.title;
  function route() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (id && BY[id]) { showDetail(id); return; }
    detEl.hidden = true;
    wrapEl.hidden = false;
    document.title = baseTitle;
  }

  load().then(function (d) {
    DB = d;
    d.cats.forEach(function (c) { CAT[c.k] = c; });
    d.items.forEach(function (it) { BY[it.id] = it; });
    var ver = $("idb-ver");
    if (ver && d.versions) ver.textContent = "数据对应 CozyLife " + d.versions.CozyLife + " / CozyAbyss " + d.versions.CozyAbyss + " / CozyFish " + d.versions.CozyFish + " / CozyGames " + d.versions.CozyGames + "，共 " + d.items.length + " 件" + (d.live ? "，价格和限购按线上配置" : "");
    var params = new URLSearchParams(location.search);
    if (params.get("q")) qEl.value = params.get("q");
    renderCats();
    renderList();
    route();
  }).catch(function () {
    listEl.innerHTML = '<p class="idb-empty">物品数据没加载出来，刷新一下试试。</p>';
  });

  var timer;
  qEl.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { shown = PAGE; renderList(); }, 100); });
  qEl.addEventListener("keydown", function (e) {
    if (e.key === "Enter") { var a = listEl.querySelector("a.idb-card"); if (a) { e.preventDefault(); a.click(); } }
  });
  catsEl.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-c]");
    if (!b) return;
    curCat = b.getAttribute("data-c");
    shown = PAGE;
    renderCats();
    renderList();
  });
  $("idb-more").addEventListener("click", function () { shown += PAGE; renderList(); });
  listEl.addEventListener("click", function (e) { if (e.target.closest("a.idb-card")) lastScroll = window.scrollY; });
  window.addEventListener("hashchange", function () { if (DB) route(); });
})();
