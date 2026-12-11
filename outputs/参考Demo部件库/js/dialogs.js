(() => {
  "use strict";
  const $ = (s) => document.querySelector(s),
    $$ = (s) => [...document.querySelectorAll(s)];
  const sd = $("#service-dialog"),
    jd = $("#join-dialog");
  function openJoin(interest) {
    if (sd?.open) sd.close();
    $("#form-result").textContent = "";
    const select = $("#interest");
    if (interest && [...select.options].some((o) => o.value === interest))
      select.value = interest;
    else select.value = "加入 AI³ 社群";
    if (!jd.open) jd.showModal();
  }
  $$("[data-join]").forEach((b) =>
    b.addEventListener("click", () => openJoin(b.dataset.interest)),
  );
  if (sd) {
    $$("[data-service]").forEach((b) => {
      b.addEventListener("pointermove", (e) => {
        const r = b.getBoundingClientRect();
        b.style.setProperty("--mx", e.clientX - r.left + "px");
        b.style.setProperty("--my", e.clientY - r.top + "px");
      });
      b.addEventListener("click", () => {
        const i = Number(b.dataset.service),
          [title, desc, items] = services[i];
        $("#service-index").textContent =
          "Service / " + String(i + 1).padStart(2, "0");
        $("#service-title").textContent = title;
        $("#service-desc").textContent = desc;
        const ul = $("#service-items");
        ul.replaceChildren(
          ...items.map((x) => {
            const li = document.createElement("li");
            li.textContent = x;
            return li;
          }),
        );
        $("#service-join").onclick = () => openJoin(title);
        sd.showModal();
      });
    });
  }
  $$("[data-close]").forEach(
    (b) => (b.onclick = () => b.closest("dialog").close()),
  );
  [sd, jd].filter(Boolean).forEach((d) =>
    d.addEventListener("click", (e) => {
      if (e.target === d) {
        const r = d.getBoundingClientRect();
        if (
          e.clientX < r.left ||
          e.clientX > r.right ||
          e.clientY < r.top ||
          e.clientY > r.bottom
        )
          d.close();
      }
    }),
  );
  $("#join-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    let saved = false;
    try {
      localStorage.setItem(
        "ai3-reference-demo-intent",
        JSON.stringify({ ...data, createdAt: new Date().toISOString() }),
      );
      saved = true;
    } catch {}
    $("#form-result").textContent = saved
      ? "已保存在当前浏览器。Demo 未向任何服务器发送数据。"
      : "当前浏览器不允许本地存储；本次填写未被发送或保存。";
  });
})();
