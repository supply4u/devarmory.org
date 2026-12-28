(function () {
  "use strict";

  if (window.__DA_ENH_LOADED) return;
  window.__DA_ENH_LOADED = true;

  function goHome() {
    if (location.pathname === "/" || location.pathname === "/index.html") {
      var hubNav = document.querySelector('[data-tool="hub"], [data-top-nav="hub"]');
      var hubPanel = document.getElementById("panel-hub");
      if (hubPanel && !hubPanel.classList.contains("active")) {
        document.querySelectorAll(".tool-panel.active").forEach(function (p) { p.classList.remove("active"); });
        hubPanel.classList.add("active");
        if (hubNav) hubNav.classList.add("active");
        var h1 = document.getElementById("activeToolHeading");
        if (h1) h1.textContent = "Free Developer Tools";
        window.scrollTo({ top: 0, behavior: "smooth" });
        return;
      }
    }
    location.href = "/";
  }


  function encodeState(obj) {
    return btoa(unescape(encodeURIComponent(JSON.stringify(obj))));
  }

  function decodeState(str) {
    try { return JSON.parse(decodeURIComponent(escape(atob(str)))); } catch (e) { return null; }
  }

  function collectActiveInputs() {
    var vals = [];
    document.querySelectorAll(".workspace textarea, .workspace input[type='text']").forEach(function (el) {
      if (el.id === "toolSearch" || el.id === "hubFilterInput" || el.readOnly) return;
      vals.push({ id: el.id || "", v: el.value || "" });
    });
    return { p: location.pathname, vals: vals };
  }

  function restoreFromHash() {
    var h = location.hash || "";
    if (h.indexOf("#da=") !== 0) return;
    var data = decodeState(h.slice(4));
    if (!data || !Array.isArray(data.vals)) return;
    setTimeout(function () {
      var els = document.querySelectorAll(".workspace textarea, .workspace input[type='text']");
      var idx = 0;
      els.forEach(function (el) {
        if (el.id === "toolSearch" || el.id === "hubFilterInput" || el.readOnly) return;
        var item = data.vals.find(function (x) { return x.id && x.id === el.id; }) || data.vals[idx];
        if (item && typeof item.v === "string") {
          el.value = item.v;
          el.dispatchEvent(new Event("input", { bubbles: true }));
        }
        idx++;
      });
    }, 350);
  }

  function toggleDrawer() {
    var sidebar = document.querySelector("aside.sidebar");
    var backdrop = document.getElementById("daDrawerBackdrop");
    if (!sidebar) return;
    sidebar.classList.toggle("da-open");
    if (backdrop) backdrop.classList.toggle("da-open");
    // On narrow screens the menu's tool list starts collapsed, so expand it with the menu.
    if (sidebar.classList.contains("da-open") && !sidebar.classList.contains("mobile-open")) {
      var expandBtn = sidebar.querySelector(".mobile-menu-toggle");
      if (expandBtn) expandBtn.click();
    }
  }

  function setupDrawerToggle() {
    var topInfo = document.querySelector(".current-tool-info");
    var sidebar = document.querySelector("aside.sidebar");
    if (!topInfo || !sidebar) return;

    var backdrop = document.getElementById("daDrawerBackdrop");
    if (!backdrop) {
      backdrop = document.createElement("div");
      backdrop.id = "daDrawerBackdrop";
      document.body.appendChild(backdrop);
    }
    backdrop.addEventListener("click", function () {
      sidebar.classList.remove("da-open");
      backdrop.classList.remove("da-open");
    });

    // "Close" in the menu header collapses the tool list, so slide the empty menu away too.
    sidebar.addEventListener("click", function (e) {
      if (e.target.closest(".mobile-menu-toggle") && !sidebar.classList.contains("mobile-open")) {
        sidebar.classList.remove("da-open");
        backdrop.classList.remove("da-open");
      }
    });

    var btn = document.getElementById("daDrawerBtn");
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.id = "daDrawerBtn";
      btn.className = "btn-header da-float-btn";
      btn.title = "Open Tools Menu";
      btn.innerHTML = "<span>☰ Tools</span>";
      topInfo.insertBefore(btn, topInfo.firstChild);
    }
    btn.addEventListener("click", toggleDrawer);

    var homeBtn = document.getElementById("daTopHomeBtn");
    if (!homeBtn) {
      homeBtn = document.createElement("a");
      homeBtn.href = "/";
      homeBtn.id = "daTopHomeBtn";
      homeBtn.className = "btn-header da-float-btn da-home-pill";
      homeBtn.title = "Back to Main Screen";
      homeBtn.innerHTML = "<span>🏠 Home</span>";
      topInfo.insertBefore(homeBtn, btn.nextSibling);
    }
    homeBtn.addEventListener("click", function (e) { if (location.pathname === "/" || location.pathname === "/index.html") { e.preventDefault(); goHome(); } });
  }

  function copyShareLink(btnEl) {
    var payload = encodeState(collectActiveInputs());
    var shareUrl = location.origin + location.pathname + "#da=" + payload;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(shareUrl).then(function () {
        var orig = btnEl.innerHTML;
        btnEl.innerHTML = "<span>✓ Copied</span>";
        setTimeout(function () { btnEl.innerHTML = orig; }, 1800);
      });
    } else {
      location.hash = "da=" + payload;
    }
  }

  function addShareButton() {
    var bar = document.querySelector(".top-bar-actions");
    if (!bar) return;
    var btn = document.getElementById("daShareStateBtn");
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.id = "daShareStateBtn";
      btn.className = "btn-header da-float-btn";
      btn.title = "Copy shareable link with current tool input";
      btn.innerHTML = "<span>🔗 Share</span>";
      bar.insertBefore(btn, bar.firstChild);
    }
    btn.addEventListener("click", function () { copyShareLink(btn); });
  }

  function addPopularQuickLaunch() {
    var hero = document.querySelector(".hub-hero");
    if (!hero || document.getElementById("daQuickLaunch")) return;
    var row = document.createElement("div");
    row.id = "daQuickLaunch";
    row.className = "da-quick-launch";
    var items = [
      ["{ } JSON Formatter", "/json-formatter/", "cyan"],
      ["⚡ cURL to Code", "/curl-to-code/", "indigo"],
      ["🔐 JWT Inspector", "/jwt-inspector/", "purple"],
      ["✳️ Regex Tester", "/regex-tester/", "emerald"],
      ["⇄ Diff Checker", "/diff-checker/", "amber"],
      ["⏱ Cron Explainer", "/cron-explainer/", "rose"]
    ];
    row.innerHTML = '<span class="da-ql-label">Popular</span>' + items.map(function (it) {
      return '<a class="da-ql-pill da-pill-' + it[2] + '" href="' + it[1] + '">' + it[0] + '</a>';
    }).join("");
    hero.appendChild(row);
  }

  function getCardTheme(cat, title) {
    var t = (cat + " " + title).toLowerCase();
    if (t.indexOf("security") !== -1 || t.indexOf("jwt") !== -1 || t.indexOf("password") !== -1 || t.indexOf("hash") !== -1) {
      return { cls: "da-card-purple", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>' };
    }
    if (t.indexOf("design") !== -1 || t.indexOf("css") !== -1 || t.indexOf("color") !== -1 || t.indexOf("image") !== -1) {
      return { cls: "da-card-rose", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="13.5" cy="6.5" r=".5"/><circle cx="17.5" cy="10.5" r=".5"/><circle cx="8.5" cy="7.5" r=".5"/><circle cx="6.5" cy="12.5" r=".5"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>' };
    }
    if (t.indexOf("devops") !== -1 || t.indexOf("cidr") !== -1 || t.indexOf("chmod") !== -1 || t.indexOf("cron") !== -1 || t.indexOf("unix") !== -1 || t.indexOf("base") !== -1) {
      return { cls: "da-card-emerald", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>' };
    }
    if (t.indexOf("web") !== -1 || t.indexOf("url") !== -1 || t.indexOf("http") !== -1 || t.indexOf("curl") !== -1 || t.indexOf("qr") !== -1) {
      return { cls: "da-card-indigo", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>' };
    }
    if (t.indexOf("diff") !== -1 || t.indexOf("sql") !== -1 || t.indexOf("markdown") !== -1) {
      return { cls: "da-card-amber", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>' };
    }
    return { cls: "da-card-cyan", svg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>' };
  }

  function enhanceHubCards() {
    var cards = document.querySelectorAll("#hubToolsGrid .hub-tool-card, #hubToolsGrid .hub-card");
    if (!cards.length) return;
    cards.forEach(function (card) {
      if (card.dataset.da3dReady) return;
      card.dataset.da3dReady = "1";

      var catEl = card.querySelector(".hub-card-cat");
      var titleEl = card.querySelector("h3, h4, .hub-card-title");
      var cat = catEl ? catEl.textContent : "";
      var title = titleEl ? titleEl.textContent : "";
      var theme = getCardTheme(cat, title);
      card.classList.add(theme.cls);

      // 3D Icon Badge + Watermark Graphic
      var iconWrap = document.createElement("div");
      iconWrap.className = "da-card-3d-icon";
      iconWrap.innerHTML = theme.svg;
      card.insertBefore(iconWrap, card.firstChild);

      var wm = document.createElement("div");
      wm.className = "da-card-watermark";
      wm.setAttribute("aria-hidden", "true");
      wm.innerHTML = theme.svg;
      card.appendChild(wm);

      // Interactive 3D perspective tilt on hover
      card.addEventListener("mousemove", function (e) {
        var r = card.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - 0.5;
        var y = (e.clientY - r.top) / r.height - 0.5;
        card.style.transform = "perspective(800px) translateY(-6px) rotateX(" + (-y * 7).toFixed(2) + "deg) rotateY(" + (x * 7).toFixed(2) + "deg)";
      });
      card.addEventListener("mouseleave", function () {
        card.style.transform = "";
      });
    });
  }

  function addFloatingDock() {
    if (document.getElementById("daFloatingDock")) return;
    var dock = document.createElement("div");
    dock.id = "daFloatingDock";
    dock.className = "da-floating-dock";
    dock.innerHTML =
      '<a href="/" class="da-dock-btn da-dock-home" id="daDockHome" style="text-decoration:none;">🏠 Home</a>' +
      '<button type="button" class="da-dock-btn da-dock-primary" id="daDockTools">☰ Tools</button>' +
      '<button type="button" class="da-dock-btn" id="daDockSearch">⌘K Search</button>' +
      '<button type="button" class="da-dock-btn" id="daDockShare">🔗 Share</button>' +
      '<button type="button" class="da-dock-btn" id="daDockTop">↑ Top</button>';
    document.body.appendChild(dock);

    document.getElementById("daDockHome").addEventListener("click", function (e) { if (location.pathname === "/" || location.pathname === "/index.html") { e.preventDefault(); goHome(); } });
    document.getElementById("daDockTools").addEventListener("click", toggleDrawer);
    document.getElementById("daDockSearch").addEventListener("click", function () {
      var sb = document.getElementById("searchBoxTrigger");
      if (sb) sb.click();
    });
    document.getElementById("daDockShare").addEventListener("click", function () {
      copyShareLink(this);
    });
    document.getElementById("daDockTop").addEventListener("click", function () {
      var vp = document.querySelector(".tool-viewport") || document.querySelector("main.workspace");
      if (vp) vp.scrollTo({ top: 0, behavior: "smooth" });
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  function addCopyButtons() {
    document.querySelectorAll(".workspace pre").forEach(function (pre) {
      if (pre.dataset.daCopyAttached) return;
      pre.dataset.daCopyAttached = "1";
      pre.style.position = "relative";
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = "Copy";
      b.style.cssText = "position:absolute;top:8px;right:8px;padding:4px 10px;font-size:12px;font-weight:600;border-radius:6px;border:1px solid rgba(56,189,248,0.4);background:rgba(15,23,42,0.9);color:#38bdf8;cursor:pointer;z-index:2;";
      b.addEventListener("click", function () {
        var text = (pre.innerText || pre.textContent || "").replace(/^Copy\s*/, "").trim();
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(function () {
            b.textContent = "Copied!";
            setTimeout(function () { b.textContent = "Copy"; }, 1500);
          });
        }
      });
      pre.appendChild(b);
    });
  }

  function daInitAll() {
    setupDrawerToggle();
    addShareButton();
    addPopularQuickLaunch();
    addFloatingDock();
    addCopyButtons();
    restoreFromHash();
    enhanceHubCards();
    setTimeout(enhanceHubCards, 300);
  }
  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", daInitAll); } else { daInitAll(); }
})();
