(() => {
  "use strict";
  const $ = (s) => document.querySelector(s),
    $$ = (s) => [...document.querySelectorAll(s)];
  const menu = $(".menu-toggle"),
    nav = $("#nav-links");
  menu.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    menu.setAttribute("aria-expanded", String(open));
    menu.textContent = open ? "×" : "☰";
  });
  $$(".nav-links a").forEach((a) =>
    a.addEventListener("click", () => {
      nav.classList.remove("open");
      menu.setAttribute("aria-expanded", "false");
      menu.textContent = "☰";
    }),
  );
  const sections = $$("main section[id]");
  function updateNav() {
    let active = "home";
    for (const s of sections) {
      if (s.getBoundingClientRect().top <= innerHeight * 0.32) active = s.id;
    }
    $$(".nav-links a").forEach((a) =>
      a.classList.toggle("active", a.hash === "#" + active),
    );
  }
  addEventListener("scroll", updateNav, { passive: true });
  updateNav();
})();
