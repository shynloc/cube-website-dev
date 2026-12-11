(() => {
  "use strict";
  const $ = (s) => document.querySelector(s),
    $$ = (s) => [...document.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  $$(".team-card").forEach((card) => {
    const p = card.querySelector(".portrait"),
      img = p.querySelector("img"),
      cv = p.querySelector("canvas"),
      ct = cv.getContext("2d");
    let touchOpen = false,
      rr = 0,
      goal = 0,
      x = 0.5,
      y = 0.5,
      raf = 0;
    function renderDots() {
      if (!img.complete || !img.naturalWidth) return;
      const W = p.clientWidth,
        H = p.clientHeight;
      if (!W || !H) return;
      const dp = Math.min(devicePixelRatio || 1, 2),
        step = 4.6;
      cv.width = W * dp;
      cv.height = H * dp;
      ct.setTransform(dp, 0, 0, dp, 0, 0);
      const sw = Math.ceil(W / step),
        sh = Math.ceil(H / step),
        tmp = document.createElement("canvas");
      tmp.width = sw;
      tmp.height = sh;
      const tc = tmp.getContext("2d");
      tc.drawImage(img, 0, 0, sw, sh);
      const a = tc.getImageData(0, 0, sw, sh).data;
      ct.fillStyle = "#0c1731";
      ct.fillRect(0, 0, W, H);
      ct.fillStyle = "#c5c4b9";
      for (let j = 0; j < sh; j++)
        for (let i = 0; i < sw; i++) {
          const k = (j * sw + i) * 4,
            l = (a[k] * 0.299 + a[k + 1] * 0.587 + a[k + 2] * 0.114) / 255;
          const r = Math.pow(l, 0.8) * step * 0.51;
          if (r < 0.35) continue;
          ct.beginPath();
          ct.arc((i + 0.5) * step, (j + 0.5) * step, r, 0, Math.PI * 2);
          ct.fill();
        }
    }
    img.addEventListener("load", renderDots);
    if (img.complete) renderDots();
    new ResizeObserver(renderDots).observe(p);
    function animate() {
      rr += (goal - rr) * (goal > rr ? 0.16 : 0.1);
      p.style.setProperty("--r", Math.max(0, rr) + "px");
      p.style.setProperty("--mx", x * 100 + "%");
      p.style.setProperty("--my", y * 100 + "%");
      if (Math.abs(goal - rr) > 0.4) {
        raf = requestAnimationFrame(animate);
      } else {
        rr = goal;
        p.style.setProperty("--r", rr + "px");
        raf = 0;
      }
    }
    function start() {
      if (reduce) {
        rr = goal;
        p.style.setProperty("--r", rr + "px");
        p.style.setProperty("--mx", x * 100 + "%");
        p.style.setProperty("--my", y * 100 + "%");
        return;
      }
      if (!raf) raf = requestAnimationFrame(animate);
    }
    card.addEventListener("pointermove", (e) => {
      if (e.pointerType === "touch") return;
      const r = p.getBoundingClientRect();
      x = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      y = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height));
      goal = Math.max(r.width, r.height) * 0.72;
      start();
      if (!reduce && e.pointerType === "mouse") {
        const b = card.getBoundingClientRect(),
          tx = (e.clientX - b.left) / b.width - 0.5,
          ty = (e.clientY - b.top) / b.height - 0.5;
        card.style.transform = `perspective(850px) rotateX(${-ty * 5}deg) rotateY(${tx * 6}deg) translateY(-3px)`;
      }
    });
    card.addEventListener("pointerleave", (e) => {
      if (e.pointerType === "touch") return;
      goal = 0;
      start();
      card.style.transform = "";
    });
    card.addEventListener("focus", () => {
      if (!card.matches(":focus-visible")) return;
      x = y = 0.5;
      goal = p.clientWidth * 1.4;
      start();
    });
    card.addEventListener("blur", () => {
      touchOpen = false;
      goal = 0;
      start();
    });
    card.addEventListener("click", (e) => {
      if (e.pointerType === "touch") {
        x = y = 0.5;
        touchOpen = !touchOpen;
        goal = touchOpen ? p.clientWidth * 1.4 : 0;
        start();
      }
    });
  });
  const strip = $("#team-strip"),
    cards = $$(".team-card"),
    count = $("#team-count"),
    progress = $("#team-progress");
  function cardStep() {
    return cards.length > 1
      ? cards[1].offsetLeft - cards[0].offsetLeft
      : strip.clientWidth;
  }
  function updateTeam() {
    const max = strip.scrollWidth - strip.clientWidth;
    const n = Math.min(
      cards.length,
      Math.round(strip.scrollLeft / Math.max(1, cardStep())) + 1,
    );
    count.textContent =
      String(n).padStart(2, "0") +
      " / " +
      String(cards.length).padStart(2, "0");
    const ratio = Math.min(1, strip.clientWidth / strip.scrollWidth);
    progress.style.width = ratio * 100 + "%";
    progress.style.transform = `translateX(${max > 0 ? (((strip.scrollLeft / max) * (1 - ratio)) / ratio) * 100 : 0}%)`;
    $("#team-prev").style.opacity = strip.scrollLeft <= 2 ? 0.45 : 1;
    $("#team-next").style.opacity = strip.scrollLeft >= max - 2 ? 0.45 : 1;
  }
  strip.addEventListener("scroll", updateTeam, { passive: true });
  new ResizeObserver(updateTeam).observe(strip);
  updateTeam();
  function step(dir) {
    const max = strip.scrollWidth - strip.clientWidth;
    let next = strip.scrollLeft + dir * cardStep();
    if (dir > 0 && strip.scrollLeft >= max - 2) next = 0;
    else if (dir < 0 && strip.scrollLeft <= 2) next = max;
    strip.scrollTo({
      left: Math.max(0, Math.min(max, next)),
      behavior: reduce ? "instant" : "smooth",
    });
  }
  $("#team-prev").onclick = () => step(-1);
  $("#team-next").onclick = () => step(1);
})();
