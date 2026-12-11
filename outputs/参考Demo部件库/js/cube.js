(() => {
  "use strict";
  const $ = (s) => document.querySelector(s),
    $$ = (s) => [...document.querySelectorAll(s)];
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  let reduce = preference.matches,
    onScreen = false,
    handle = 0;
  function schedule() {
    if (!onScreen || document.hidden || handle) return;
    handle = requestAnimationFrame((t) => {
      handle = 0;
      draw(t);
    });
  }
  const canvas = $("#cube"),
    ctx = canvas.getContext("2d");
  let w = 0,
    h = 0,
    dpr = 1,
    ax = -0.44,
    ay = 0.66,
    drag = false,
    px = 0,
    py = 0,
    mouseX = 0,
    mouseY = 0,
    targetX = 0,
    targetY = 0,
    frame = 0;
  const points = [];
  for (let x = 0; x < 4; x++)
    for (let y = 0; y < 4; y++)
      for (let z = 0; z < 4; z++) points.push([x - 1.5, y - 1.5, z - 1.5]);
  const idx = (x, y, z) => x * 16 + y * 4 + z;
  const edges = [];
  for (let x = 0; x < 4; x++)
    for (let y = 0; y < 4; y++)
      for (let z = 0; z < 4; z++) {
        let a = idx(x, y, z);
        if (x < 3)
          edges.push([
            a,
            idx(x + 1, y, z),
            y === 0 || y === 3 ? z === 0 || z === 3 : false,
          ]);
        if (y < 3)
          edges.push([
            a,
            idx(x, y + 1, z),
            x === 0 || x === 3 ? z === 0 || z === 3 : false,
          ]);
        if (z < 3)
          edges.push([
            a,
            idx(x, y, z + 1),
            x === 0 || x === 3 ? y === 0 || y === 3 : false,
          ]);
      }
  const faces = [];
  for (let i = 0; i < 3; i++)
    for (let j = 0; j < 3; j++) {
      faces.push([
        idx(0, i, j),
        idx(0, i + 1, j),
        idx(0, i + 1, j + 1),
        idx(0, i, j + 1),
      ]);
      faces.push([
        idx(3, i, j),
        idx(3, i + 1, j),
        idx(3, i + 1, j + 1),
        idx(3, i, j + 1),
      ]);
      faces.push([
        idx(i, 0, j),
        idx(i + 1, 0, j),
        idx(i + 1, 0, j + 1),
        idx(i, 0, j + 1),
      ]);
      faces.push([
        idx(i, 3, j),
        idx(i + 1, 3, j),
        idx(i + 1, 3, j + 1),
        idx(i, 3, j + 1),
      ]);
      faces.push([
        idx(i, j, 0),
        idx(i + 1, j, 0),
        idx(i + 1, j + 1, 0),
        idx(i, j + 1, 0),
      ]);
      faces.push([
        idx(i, j, 3),
        idx(i + 1, j, 3),
        idx(i + 1, j + 1, 3),
        idx(i, j + 1, 3),
      ]);
    }
  const stars = Array.from({ length: 125 }, (_, i) => {
    const r = 2.6 + Math.random() * 2.8,
      a = Math.random() * Math.PI * 2,
      b = Math.acos(Math.random() * 2 - 1);
    return [
      r * Math.sin(b) * Math.cos(a),
      r * Math.cos(b),
      r * Math.sin(b) * Math.sin(a),
      Math.random(),
      i,
    ];
  });
  function resize() {
    const r = canvas.getBoundingClientRect();
    w = r.width;
    h = r.height;
    dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    schedule();
  }
  new ResizeObserver(resize).observe(canvas);
  resize();
  function rotate(p) {
    const cy = Math.cos(ay),
      sy = Math.sin(ay),
      cx = Math.cos(ax),
      sx = Math.sin(ax);
    const x = p[0] * cy - p[2] * sy,
      z = p[0] * sy + p[2] * cy;
    return [x, p[1] * cx - z * sx, p[1] * sx + z * cx];
  }
  function project(p) {
    const r = rotate(p),
      pers = 8 / (8 - r[2]),
      size = Math.min(w, h) * 0.18;
    return [
      w * 0.51 + r[0] * size * pers + mouseX * 9,
      h * 0.44 + r[1] * size * pers + mouseY * 9,
      r[2],
      pers,
    ];
  }
  function path(ps, close = false) {
    ctx.beginPath();
    ps.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
    if (close) ctx.closePath();
  }
  let last = 0;
  function draw(t) {
    if (!w || !h) return;
    const dt = Math.min(35, t - last || 16);
    last = t;
    if (!reduce) frame += dt * 0.001;
    mouseX += (targetX - mouseX) * 0.06;
    mouseY += (targetY - mouseY) * 0.06;
    if (!reduce && !drag) {
      ay += dt * 0.00013;
      ax += (-0.46 + mouseY * 0.12 - ax) * 0.018;
    }
    ctx.clearRect(0, 0, w, h);
    const center = project([0, 0, 0]);
    let g = ctx.createRadialGradient(
      center[0],
      center[1],
      3,
      center[0],
      center[1],
      Math.min(w, h) * 0.46,
    );
    g.addColorStop(0, "rgba(255,206,119,.25)");
    g.addColorStop(0.28, "rgba(96,150,255,.14)");
    g.addColorStop(1, "rgba(12,42,135,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    for (let ring = 0; ring < 3; ring++) {
      let ps = [];
      for (let i = 0; i <= 100; i++) {
        const a = (i / 100) * Math.PI * 2,
          rad = 2.85 + ring * 0.36;
        let p = [
          Math.cos(a) * rad,
          Math.sin(a) * rad * 0.31,
          Math.sin(a) * rad * 0.88,
        ];
        if (ring === 1) p = [p[1], p[0], p[2]];
        if (ring === 2) p = [p[0], p[2], p[1]];
        ps.push(project(p));
      }
      path(ps);
      ctx.strokeStyle = ["#d0b06c70", "#a9c5ff38", "#e3c68b35"][ring];
      ctx.lineWidth = 0.65;
      ctx.stroke();
      const j = Math.floor((frame * (8 + ring * 3) + ring * 31) % 100),
        s = ps[j];
      ctx.beginPath();
      ctx.arc(s[0], s[1], 2.4, 0, Math.PI * 2);
      ctx.fillStyle = "#ffe8bc";
      ctx.shadowBlur = 12;
      ctx.shadowColor = "#ffc773";
      ctx.fill();
      ctx.shadowBlur = 0;
    }
    const pp = points.map(project);
    const fs = faces
      .map((f) => ({
        ps: f.map((i) => pp[i]),
        z: f.reduce((s, i) => s + pp[i][2], 0) / 4,
      }))
      .sort((a, b) => a.z - b.z);
    for (const f of fs) {
      path(f.ps, true);
      ctx.fillStyle =
        f.z > 0 ? "rgba(123,170,255,.045)" : "rgba(100,130,206,.023)";
      ctx.fill();
    }
    const core = [
      [-0.49, -0.49, -0.49],
      [0.49, -0.49, -0.49],
      [0.49, 0.49, -0.49],
      [-0.49, 0.49, -0.49],
      [-0.49, -0.49, 0.49],
      [0.49, -0.49, 0.49],
      [0.49, 0.49, 0.49],
      [-0.49, 0.49, 0.49],
    ].map(project);
    const cf = [
      [0, 1, 2, 3],
      [4, 5, 6, 7],
      [0, 1, 5, 4],
      [2, 3, 7, 6],
      [0, 3, 7, 4],
      [1, 2, 6, 5],
    ].sort(
      (a, b) =>
        a.reduce((n, i) => n + core[i][2], 0) -
        b.reduce((n, i) => n + core[i][2], 0),
    );
    for (const f of cf) {
      path(
        f.map((i) => core[i]),
        true,
      );
      ctx.fillStyle = "rgba(255,193,104,.11)";
      ctx.fill();
      ctx.strokeStyle = "#ffdc98c4";
      ctx.lineWidth = 1.1;
      ctx.stroke();
    }
    const es = edges
      .map((e) => ({ e, z: (pp[e[0]][2] + pp[e[1]][2]) / 2 }))
      .sort((a, b) => a.z - b.z);
    for (const { e, z } of es) {
      path([pp[e[0]], pp[e[1]]]);
      ctx.strokeStyle = e[2]
        ? `rgba(239,213,158,${0.47 + Math.max(z, 0) * 0.13})`
        : `rgba(179,207,255,${0.14 + Math.max(z, 0) * 0.09})`;
      ctx.lineWidth = e[2] ? 1.25 : 0.7;
      ctx.stroke();
    }
    for (let i = 0; i < pp.length; i++) {
      let p = pp[i];
      const bright = i % 7 === 0 || i % 13 === 0,
        a = 0.28 + Math.max(p[2], 0) * 0.18;
      ctx.beginPath();
      ctx.arc(p[0], p[1], bright ? 2.0 : 1.1, 0, Math.PI * 2);
      ctx.fillStyle = bright ? "#ffe1a5" : `rgba(193,218,255,${a})`;
      if (bright) {
        ctx.shadowColor = "#ffd383";
        ctx.shadowBlur = 12;
      }
      ctx.fill();
      ctx.shadowBlur = 0;
    }
    for (const s of stars) {
      const p = project(s),
        pulse = 0.2 + 0.65 * (0.5 + 0.5 * Math.sin(frame * 1.6 + s[4]));
      ctx.beginPath();
      ctx.arc(p[0], p[1], s[3] > 0.96 ? 1.9 : 0.7 + s[3] * 0.6, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${s[3] > 0.7 ? "255,219,155" : "168,200,255"},${pulse})`;
      ctx.fill();
    }
    const c = project([0, 0, 0]),
      r = Math.min(w, h) * 0.041;
    g = ctx.createRadialGradient(c[0], c[1], 0, c[0], c[1], r);
    g.addColorStop(0, "#fff8d7");
    g.addColorStop(0.2, "#ffe0a5d9");
    g.addColorStop(1, "#ffd38c00");
    ctx.fillStyle = g;
    ctx.fillRect(c[0] - r, c[1] - r, r * 2, r * 2);
    if (!reduce) schedule();
  }
  canvas.addEventListener("pointerdown", (e) => {
    drag = true;
    px = e.clientX;
    py = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    const r = canvas.getBoundingClientRect();
    targetX = (e.clientX - r.left) / r.width - 0.5;
    targetY = (e.clientY - r.top) / r.height - 0.5;
    if (drag) {
      ay += (e.clientX - px) * 0.009;
      ax += (e.clientY - py) * 0.009;
      px = e.clientX;
      py = e.clientY;
    }
    schedule();
  });
  const stop = () => {
    drag = false;
    targetX = targetY = 0;
  };
  canvas.addEventListener("pointerup", stop);
  canvas.addEventListener("pointercancel", stop);
  canvas.addEventListener("pointerleave", () => {
    if (!drag) stop();
  });
  canvas.addEventListener("keydown", (e) => {
    if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(e.key)) {
      e.preventDefault();
      ay += e.key === "ArrowRight" ? 0.14 : e.key === "ArrowLeft" ? -0.14 : 0;
      ax += e.key === "ArrowDown" ? 0.14 : e.key === "ArrowUp" ? -0.14 : 0;
      schedule();
    }
  });
  new IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    schedule();
  }).observe(canvas);
  document.addEventListener("visibilitychange", schedule);
  preference.addEventListener("change", () => {
    reduce = preference.matches;
    schedule();
  });
})();
