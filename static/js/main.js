/* European Morning Brief — main.js */

(function () {
  "use strict";

  /* ---- Dark mode ---- */
  const THEME_KEY = "emb-theme";
  const html = document.documentElement;
  const btn = document.getElementById("themeToggle");

  function applyTheme(theme) {
    html.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
    if (btn) {
      btn.querySelector(".theme-icon").textContent = theme === "dark" ? "○" : "◐";
      btn.title = theme === "dark" ? "Modo claro" : "Modo escuro";
    }
  }

  // Load saved theme or system preference
  const saved = localStorage.getItem(THEME_KEY);
  const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (systemDark ? "dark" : "light"));

  if (btn) {
    btn.addEventListener("click", () => {
      const current = html.getAttribute("data-theme");
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }

  /* ---- Animate topic bars ---- */
  function animateBars() {
    const fills = document.querySelectorAll(".topic-bar-fill");
    fills.forEach((el) => {
      const target = el.style.width;
      el.style.width = "0";
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          el.style.width = target;
        });
      });
    });
  }

  if (document.querySelector(".topic-bar-fill")) {
    animateBars();
  }

  /* ---- Reading progress indicator ---- */
  function addReadingProgress() {
    if (!document.querySelector(".briefing-container")) return;

    const bar = document.createElement("div");
    bar.style.cssText =
      "position:fixed;top:0;left:0;height:3px;background:var(--eu-gold);width:0;z-index:200;transition:width 0.1s;";
    document.body.prepend(bar);

    window.addEventListener("scroll", () => {
      const h = document.documentElement;
      const pct = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
      bar.style.width = Math.min(pct, 100) + "%";
    }, { passive: true });
  }

  addReadingProgress();

  /* ---- Smooth anchor scroll for news items ---- */
  document.querySelectorAll('a[href^="#news-"]').forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const target = document.querySelector(link.getAttribute("href"));
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });

})();
