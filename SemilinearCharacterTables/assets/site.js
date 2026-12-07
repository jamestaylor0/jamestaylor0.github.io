/* Fills in the header, menu and footer, renders LaTeX, and adds the
   "Expand all / Collapse all" buttons. You normally never need to edit this. */
(function () {
  "use strict";
  var cfg = window.SITE || {};

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  // Header with title and menu
  var header = document.getElementById("site-header");
  if (header) {
    var here = location.pathname.split("/").pop() || "index.html";
    var wrap = el("div", { class: "wrap" });
    var nav = cfg.nav || [];
    wrap.appendChild(el("a", { class: "site-title", href: nav.length ? nav[0][1] : "index.html" }, cfg.title || ""));
    var navEl = el("nav", { "aria-label": "Pages" });
    nav.forEach(function (item) {
      var a = el("a", { href: item[1] }, item[0]);
      if (item[1] === here) a.className = "active";
      navEl.appendChild(a);
    });
    wrap.appendChild(navEl);
    header.appendChild(wrap);
  }

  // Footer
  var footer = document.getElementById("site-footer");
  if (footer) {
    var fw = el("div", { class: "wrap" }, cfg.footer || "");
    footer.appendChild(fw);
  }

  var main = document.querySelector("main");
  if (!main) return;

  // Expand all / Collapse all, shown only on pages with collapsible sections
  var folds = main.querySelectorAll("details");
  if (folds.length) {
    var bar = el("div", { class: "toolbar" });
    [["Expand all", true], ["Collapse all", false]].forEach(function (b) {
      var btn = el("button", { type: "button" }, b[0]);
      btn.addEventListener("click", function () {
        Array.prototype.forEach.call(folds, function (d) { d.open = b[1]; });
      });
      bar.appendChild(btn);
    });
    var h1 = main.querySelector("h1");
    if (h1 && h1.nextSibling) main.insertBefore(bar, h1.nextSibling);
    else main.insertBefore(bar, main.firstChild);
  }

  // LaTeX: $...$ and \(...\) inline, $$...$$ and \[...\] displayed
  if (window.renderMathInElement) {
    renderMathInElement(document.body, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false },
      ],
      macros: Object.assign({}, cfg.macros || {}),
      throwOnError: false,
      strict: "ignore",
    });
  }
})();
