/* Horizon — interakcije. Bez biblioteka. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const I = JSON.parse(($("#i18n") || { textContent: "{}" }).textContent || "{}");
  const fmt = (s, o) => String(s || "").replace(/\{(\w+)\}/g, (_, k) => (o[k] ?? ""));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const fine = matchMedia("(hover: hover) and (pointer: fine)");
  const phone = matchMedia("(max-width: 699px)");
  const qs = new URLSearchParams(location.search);
  if (qs.get("motion") === "on") document.documentElement.classList.add("motion-on");
  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} },
    del(k) { try { sessionStorage.removeItem(k); } catch (e) {} },
  };

  /* ------------------------------------------------ dijalozi */
  function openDialog(d, from) {
    if (!d || d.open) return;
    d._opener = from || document.activeElement;
    d.showModal();
    const h = d.querySelector("[data-dialog-focus]");
    if (h) h.focus();
  }
  document.addEventListener("click", (e) => {
    const c = e.target.closest("[data-close]");
    if (c) { const d = c.closest("dialog"); if (d) d.close(); }
  });
  $$("dialog").forEach((d) => {
    d.addEventListener("close", () => { const o = d._opener; if (o && o.focus && document.contains(o)) o.focus({ preventScroll: true }); });
    // klik van sadržaja (na pozadinu) zatvara
    let downOut = false;
    d.addEventListener("pointerdown", (e) => { downOut = !e.target.closest(".booking__panel"); });
    d.addEventListener("click", (e) => {
      if (d.matches(".booking")) { if (downOut && !e.target.closest(".booking__panel")) d.close(); downOut = false; return; }
      if (e.target === d && !d.matches(".menu,.pv,.lb,.above")) d.close();
    });
  });

  // meni
  $$("[data-open-menu]").forEach((b) => b.addEventListener("click", () => openDialog($("[data-menu]"), b)));

  // panel za zakazivanje (na telefonu ostaje stranica /book/)
  const bk = $("[data-booking-dialog]");
  document.addEventListener("click", (e) => {
    const a = e.target.closest("[data-booking]");
    if (!a || !bk || phone.matches) return;
    e.preventDefault();
    const m = location.pathname.match(/\/(terra|luna)\//); const house = m ? m[1] : "";
    const sel = $("select[name=house]", bk);
    if (sel && !bk.querySelector(".thanks")) sel.value = house || "both";
    openDialog(bk, a);
  });

  /* ------------------------------------------------ forma */
  function formKey(f) { return "form:" + (f.dataset.where || "x") + ":" + location.pathname; }
  function saveForm(f) {
    const o = {};
    $$("input,select,textarea", f).forEach((el) => {
      if (!el.name || el.type === "hidden" || el.name === "company") return;
      o[el.name] = el.type === "checkbox" ? el.checked : el.value;
    });
    store.set(formKey(f), JSON.stringify(o));
  }
  function restoreForm(f) {
    const raw = store.get(formKey(f)); if (!raw) return;
    try {
      const o = JSON.parse(raw);
      Object.entries(o).forEach(([k, v]) => { const el = f.elements[k]; if (!el) return; if (el.type === "checkbox") el.checked = !!v; else el.value = v; });
    } catch (e) {}
  }
  const digits = (s) => s.replace(/[^\d]/g, "");
  function validPhone(v) {
    const t = v.trim().replace(/[\s().\-/]/g, "");
    if (!/^(\+|00)\d+$/.test(t)) return false;
    const d = digits(t.startsWith("00") ? t.slice(2) : t);
    return d.length >= 7 && d.length <= 15;
  }
  function setErr(f, name, bad) {
    const el = f.elements[name]; if (!el) return;
    const id = el.id + "-e"; const p = document.getElementById(id);
    el.setAttribute("aria-invalid", bad ? "true" : "false");
    if (p) p.hidden = !bad;
  }
  function setupForm(f) {
    restoreForm(f);
    f.addEventListener("input", () => saveForm(f));
    f.addEventListener("change", () => saveForm(f));
    $$("a[href*='privacy']", f).forEach((a) => a.addEventListener("click", () => saveForm(f)));
    f.addEventListener("submit", async (e) => {
      e.preventDefault();
      const errs = [];
      const name = f.elements.name.value.trim();
      const phoneV = f.elements.phone.value;
      const email = f.elements.email.value.trim();
      const ok = {
        name: !!name,
        phone: validPhone(phoneV),
        email: !email || /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email),
        consent: f.elements.consent.checked,
      };
      Object.entries(ok).forEach(([k, v]) => { setErr(f, k, !v); if (!v) errs.push(k); });
      const sum = $("[data-summary]", f);
      if (errs.length) {
        const n = errs.length === 1 ? I.e_one : fmt(I.e_many, { n: errs.length });
        sum.innerHTML = "<p>" + fmt(I.e_summary, { n }) + "</p><ul>" +
          errs.map((k) => `<li><a href="#${f.elements[k].id}">${I["e_" + k + "_s"]}</a></li>`).join("") + "</ul>";
        sum.hidden = false;
        $$("a", sum).forEach((a) => a.addEventListener("click", (ev) => { ev.preventDefault(); const t = document.getElementById(a.hash.slice(1)); if (t) t.focus(); }));
        sum.focus();
        return;
      }
      sum.hidden = true;
      const btn = $("[data-submit]", f); const lbl = $("[data-label]", btn);
      const net = $("[data-neterr]", f);
      if (btn.getAttribute("aria-busy") === "true") return;
      btn.setAttribute("aria-busy", "true"); btn.disabled = true;
      lbl.textContent = I.f_sending; btn.insertAdjacentHTML("afterbegin", '<svg class="spin" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 2a7 7 0 1 1-7 7"/></svg>');
      const ctrl = new AbortController(); const to = setTimeout(() => ctrl.abort(), 15000);
      try {
        const body = new URLSearchParams(new FormData(f)).toString();
        const r = await fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body, signal: ctrl.signal });
        if (!r.ok) throw new Error("status " + r.status);
        store.del(formKey(f));
        thanks(f, name);
      } catch (err) {
        net.hidden = false;
        btn.removeAttribute("aria-busy"); btn.disabled = false; lbl.textContent = I.f_submit; const sp = $(".spin", btn); if (sp) sp.remove();
        const rb = $("button", net); if (rb) rb.focus();
      } finally { clearTimeout(to); }
    });
  }
  function thanks(f, name) {
    const house = f.elements.house.value;
    const H = I.houses || {};
    const first = name.split(/\s+/)[0];
    const of = H[house] ? fmt(I.thanks_of, { h: H[house].name }) : "";
    const inPanel = !!f.closest("dialog");
    const back = (!inPanel && H[house])
      ? `<a class="ulink" href="${H[house].url}">${fmt(I.back_to, { h: H[house].name })}</a>`
      : (inPanel ? `<button type="button" class="ulink" data-close>${I.back_close}</button>` : "");
    const div = document.createElement("div");
    div.className = "thanks"; div.setAttribute("role", "status"); div.tabIndex = -1;
    div.innerHTML = `<p class="thanks__h">${fmt(I.thanks, { name: first.replace(/[<>&"]/g, "") })}</p><p class="lead">${fmt(I.thanks_text, { of })}</p>${back}`;
    f.replaceWith(div);
    div.scrollIntoView({ block: "center", behavior: reduce.matches ? "auto" : "smooth" });
    div.focus({ preventScroll: true });
  }
  $$("[data-form]").forEach(setupForm);

  /* ------------------------------------------------ naslovna */
  const home = $("[data-home]");
  if (home) {
    const stage = $("[data-home-stage]", home);
    const heroImg = $(".home__img img", home);
    const loader = $("[data-loader]");
    let done = false;
    const rest = [$(".skip"), $(".hdr"), home].filter(Boolean);
    if (loader) rest.forEach((el) => (el.inert = true));
    const finish = () => { if (done) return; done = true; rest.forEach((el) => (el.inert = false)); loader && loader.classList.add("is-done"); setTimeout(() => loader && loader.remove(), 450); };
    if (heroImg.complete && heroImg.naturalWidth) finish(); else { heroImg.addEventListener("load", finish); heroImg.addEventListener("error", finish); }
    setTimeout(() => { if (!done && loader) { const s = $("[data-slow]", loader); if (s) s.hidden = false; } }, 8000);
    setTimeout(finish, 20000);

    // natpisi kuća: sidro u izvornoj slici -> tačka na ekranu
    function placeLabels() {
      const r = stage.getBoundingClientRect();
      const W = r.width, H = r.height, iw = 1920, ih = 1084;
      const s = Math.max(W / iw, H / ih);
      const pos = getComputedStyle(heroImg).objectPosition.split(" ").map((v) => parseFloat(v) / 100);
      const ox = isNaN(pos[0]) ? 0.5 : pos[0], oy = isNaN(pos[1]) ? 0.5 : pos[1];
      $$(".hlabel", home).forEach((a) => {
        const [fx, fy] = a.dataset.pt.split(",").map(Number);
        const x = fx * iw * s + (W - iw * s) * ox, y = fy * ih * s + (H - ih * s) * oy;
        a.style.left = x + "px"; a.style.top = y + 4 + "px";
      });
    }
    placeLabels();
    addEventListener("resize", placeLabels);
    if (document.fonts) document.fonts.ready.then(placeLabels);

    // otvaranje kuće
    const views = Object.fromEntries($$("[data-view]", home).map((v) => [v.dataset.view, v]));
    let current = null, returnTo = null, hoverT = null, suppress = false, lastPt = [-1, -1];
    addEventListener("pointermove", (e) => { lastPt = [e.clientX, e.clientY]; }, { passive: true });
    function layout(view) {
      const st = $("[data-stage]", view), pnl = $(".ov__panel", view);
      const R = st.getBoundingClientRect(), P = pnl.getBoundingClientRect();
      const W = R.width, H = R.height;
      const img = $(".ov__img img", view); const pic = $(".ov__img", view);
      const nw = img.naturalWidth || 2400, nh = img.naturalHeight || 1355;
      const BW = 1600, BH = BW * nh / nw;
      const [x0, y0, x1, y1] = view.dataset.box.split(",").map(Number);
      const bw = x1 - x0, bh = y1 - y0, m = 32;
      const bottomPanel = P.width > W * 0.8;
      let fx0 = m, fx1 = W - m, fy0 = 96, fy1 = H - m;
      if (bottomPanel) fy1 = P.top - R.top - 16;
      else if (view.classList.contains("ov--left")) fx0 = P.right - R.left + m;
      else fx1 = P.left - R.left - m;
      const fw = fx1 - fx0, fh = fy1 - fy0;
      let s = Math.max(W / BW, H / BH);
      s = Math.min(s, fw / bw, bottomPanel ? fh / bh : Infinity);
      let dx = fx0 + (fw - bw * s) / 2 - x0 * s;
      let dy = bottomPanel ? fy0 + (fh - bh * s) / 2 - y0 * s : (H - BH * s) / 2;
      // ne otkrivati pozadinu bez potrebe
      const iw = BW * s, ih = BH * s;
      Object.assign(pic.style, { left: dx + "px", top: dy + "px", width: iw + "px", height: ih + "px" });
      const z = $(".ov__zones", view);
      if (z) Object.assign(z.style, { left: dx + "px", top: dy + "px", width: iw + "px", height: ih + "px" });
      const f = 120, L = dx > 0, Rr = dx + iw < W, T = dy > 0, B = dy + ih < H;
      if (L || Rr || T || B) {
        const h = `linear-gradient(90deg, ${L ? "transparent 0, #000 " + f + "px" : "#000 0"}, ${Rr ? "#000 calc(100% - " + f + "px), transparent 100%" : "#000 100%"})`;
        const v = `linear-gradient(180deg, ${T ? "transparent 0, #000 " + f + "px" : "#000 0"}, ${B ? "#000 calc(100% - " + f + "px), transparent 100%" : "#000 100%"})`;
        pic.style.setProperty("-webkit-mask-image", h + "," + v); pic.style.maskImage = h + "," + v;
        pic.style.setProperty("-webkit-mask-composite", "source-in"); pic.style.maskComposite = "intersect";
      } else { pic.style.maskImage = ""; pic.style.setProperty("-webkit-mask-image", ""); }
      const placed = [];
      $$(".tag", view).forEach((t) => {
        t.style.left = (+t.dataset.x * s + dx) + "px"; t.style.top = (+t.dataset.y * s + dy) + "px";
        t.classList.remove("tag--flip");
        const tr = t.getBoundingClientRect();
        if (tr.right > P.left && tr.left < P.right && tr.bottom > P.top && tr.top < P.bottom) {
          t.style.transform = "translate(calc(-100% + 16px), -18px)";
        } else t.style.transform = "";
        // natpisi se ne preklapaju: pomeri naniže dok ima sudara
        for (let k = 0; k < 4; k++) {
          const a = t.getBoundingClientRect();
          const hit = placed.find((b) => a.left < b.right + 4 && a.right > b.left - 4 && a.top < b.bottom + 4 && a.bottom > b.top - 4);
          if (!hit) break;
          t.style.top = parseFloat(t.style.top) + (hit.bottom - a.top) + 6 + "px";
        }
        placed.push(t.getBoundingClientRect());
      });
    }
    function openView(key, how, from) {
      const v = views[key]; if (!v) return;
      if (current && current !== v) current.hidden = true;
      current = v; v.hidden = false;
      if (from) returnTo = from;
      const img = $(".ov__img img", v);
      layout(v);
      if (!img.complete) img.addEventListener("load", () => layout(v), { once: true });
      history.replaceState(null, "", "#open-" + key);
      if (how === "key") { const h = $(".ov__h", v); h.tabIndex = -1; h.focus({ preventScroll: true }); }
    }
    function closeView() {
      if (!current) return;
      current.hidden = true; current = null;
      // ako je miš ostao tačno na natpisu, ne otvaraj ponovo dok ga ne napusti
      const under = document.elementFromPoint(lastPt[0], lastPt[1]);
      suppress = !!(under && under.closest(".hlabel"));
      history.replaceState(null, "", location.pathname + location.search);
      if (returnTo && returnTo.focus) returnTo.focus({ preventScroll: true });
    }
    const canOpen = () => !phone.matches;
    $$(".hlabel, [data-open-house]", home).forEach((a) => {
      const key = a.dataset.house || a.dataset.openHouse;
      a.addEventListener("click", (e) => {
        if (!canOpen()) return;
        e.preventDefault(); clearTimeout(hoverT);
        openView(key, e.detail === 0 ? "key" : "click", a);
      });
      if (a.classList.contains("hlabel")) {
        a.addEventListener("mouseenter", () => { if (!fine.matches || !canOpen() || suppress) return; hoverT = setTimeout(() => openView(key, "hover", a), 200); });
        a.addEventListener("mouseleave", () => { clearTimeout(hoverT); suppress = false; });
      }
    });
    home.addEventListener("click", (e) => {
      const g = e.target.closest("[data-goto]");
      if (g) { e.preventDefault(); openView(g.dataset.goto, e.detail === 0 ? "key" : "click"); return; }
      const fl = e.target.closest("[data-floor]");
      if (fl && current) { openView(fl.dataset.floor === "up" ? "luna-up" : "luna-ground", e.detail === 0 ? "key" : "click"); const b = $(`[data-floor="${fl.dataset.floor}"]`, current); b && b.focus({ preventScroll: true }); return; }
      if (e.target.closest("[data-close-view]")) { closeView(); return; }
      if (current && e.target.closest("[data-stage]") && !e.target.closest(".tag,.ov__zones a")) closeView();
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && current && !document.querySelector("dialog[open]")) closeView(); });
    addEventListener("resize", () => { if (current) { if (!canOpen()) closeView(); else layout(current); } });
    const m = location.hash.match(/^#open-(terra|luna|luna-up|luna-ground)$/);
    if (m && canOpen()) openView(m[1], "load");
  }

  /* ------------------------------------------------ stranica kuće */
  // plan na stranici: izbor sprata
  $$("[data-plan-floor]").forEach((b) => b.addEventListener("click", () => {
    const f = b.dataset.planFloor;
    $$("[data-plan-floor]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    $$("[data-plan-pane]").forEach((p) => (p.hidden = p.dataset.planPane !== f));
  }));
  // plan preko celog ekrana
  const pv = $("[data-plan-dialog]");
  if (pv) {
    const area = $("[data-pv-area]", pv), canvas = $("[data-pv-canvas]", pv);
    let z = 1;
    const activePane = () => $$("[data-pv-pane]", pv).find((p) => !p.hidden);
    function fitWidth() {
      const pane = activePane(); const draw = pane && $(".pl__draw", pane);
      const ar = draw ? draw.offsetWidth / Math.max(1, draw.offsetHeight) : 1.1;
      const aw = area.clientWidth - 48, ah = area.clientHeight - 48 - 90;
      return Math.max(280, Math.min(aw, ah * ar));
    }
    let base = 0;
    function apply(keepCenter = true) {
      const cx = (area.scrollLeft + area.clientWidth / 2) / Math.max(1, area.scrollWidth), cy = (area.scrollTop + area.clientHeight / 2) / Math.max(1, area.scrollHeight);
      canvas.style.setProperty("--zw", base * z + 48 + "px");
      if (keepCenter) { area.scrollLeft = cx * area.scrollWidth - area.clientWidth / 2; area.scrollTop = cy * area.scrollHeight - area.clientHeight / 2; }
    }
    function fit() { z = 1; canvas.style.setProperty("--zw", "100%"); base = fitWidth(); canvas.style.setProperty("--zw", base + 48 + "px"); area.scrollTo(0, 0); }
    // telefon: dodir na sličicu plana otvara plan preko celog ekrana
    $$(".split__plan .pl__draw").forEach((d) => d.addEventListener("click", () => { if (phone.matches) { const b = $("[data-open-plan]"); b && b.click(); } }));
    function setFloor(f) {
      $$("[data-pv-floor]", pv).forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.pvFloor === f)));
      $$("[data-pv-pane]", pv).forEach((p) => (p.hidden = p.dataset.pvPane !== f));
    }
    $$("[data-open-plan]").forEach((b) => b.addEventListener("click", () => {
      const cur = $("[data-plan-floor][aria-pressed=true]");
      setFloor(cur ? cur.dataset.planFloor : "ground");
      openDialog(pv, b);
      requestAnimationFrame(() => {
        fit();
        // na telefonu plan se otvara u pravoj veličini (nazivi čitljivi); "Uklopi" pokazuje ceo plan
        if (phone.matches) { const img = $(".pv__pane:not([hidden]) .pl__draw img", pv); const nat = img ? +img.getAttribute("width") : 0; if (nat > base) { z = nat / base; apply(false); } }
      });
    }));
    $$("[data-pv-floor]", pv).forEach((b) => b.addEventListener("click", () => { setFloor(b.dataset.pvFloor); fit(); }));
    $$("[data-zoom]", pv).forEach((b) => b.addEventListener("click", () => {
      const d = +b.dataset.zoom;
      if (!d) return fit();
      z = Math.min(4, Math.max(1, z * (d > 0 ? 1.25 : 0.8))); apply();
    }));
    pv.addEventListener("keydown", (e) => {
      if (e.target.closest("input,select,textarea")) return;
      if (e.key === "+" || e.key === "=") { z = Math.min(4, z * 1.25); apply(); e.preventDefault(); }
      else if (e.key === "-" || e.key === "_") { z = Math.max(1, z * 0.8); apply(); e.preventDefault(); }
      else if (e.key === "0") { fit(); e.preventDefault(); }
    });
    addEventListener("resize", () => { if (pv.open) { base = fitWidth(); apply(false); } });
  }
  // galerija
  const lb = $("[data-lightbox]");
  if (lb) {
    const data = JSON.parse($("[data-lb-data]", lb).textContent);
    const im = $("[data-lb-img]", lb), cap = $("[data-lb-cap]", lb), cnt = $("[data-lb-count]", lb);
    let i = 0;
    function show(n) {
      i = (n + data.length) % data.length;
      const d = data[i];
      im.src = d.src; im.srcset = d.srcset; im.sizes = "100vw"; im.alt = d.cap;
      cap.textContent = d.cap; cnt.textContent = `${i + 1} / ${data.length}`;
    }
    $$("[data-gal]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); show(+a.dataset.gal); openDialog(lb, a); }));
    $$("[data-lb]", lb).forEach((b) => b.addEventListener("click", () => show(i + +b.dataset.lb)));
    lb.addEventListener("keydown", (e) => { if (e.key === "ArrowRight") show(i + 1); if (e.key === "ArrowLeft") show(i - 1); });
    let sx = 0, sy = 0;
    lb.addEventListener("pointerdown", (e) => { sx = e.clientX; sy = e.clientY; });
    lb.addEventListener("pointerup", (e) => {
      const dx = e.clientX - sx, dy = e.clientY - sy;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) show(i + (dx < 0 ? 1 : -1));
      else if (dy > 80 && Math.abs(dy) > Math.abs(dx) && e.pointerType !== "mouse") lb.close();
    });
  }
  // pogled odozgo (telefon)
  const ab = $("[data-above-dialog]");
  if (ab) {
    $$("[data-open-above]").forEach((b) => b.addEventListener("click", () => openDialog(ab, b)));
    $$("[data-floor]", ab).forEach((b) => b.addEventListener("click", () => {
      const f = b.dataset.floor;
      $$("[data-floor]", ab).forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      $$("[data-above]", ab).forEach((p) => (p.hidden = p.dataset.above !== f));
      const tx = $("[data-above-text]", ab); if (tx) tx.textContent = f === "up" ? tx.dataset.up : tx.dataset.ground;
    }));
  }

  /* ------------------------------------------------ obilazak */
  const tour = $("[data-tour]");
  if (tour) {
    const rooms = $$(".troom", tour);
    const n = rooms.length;
    const navLinks = $$("[data-room-link]");
    const prog = $$(".thud__prog span");
    const hud = $("[data-hud]"); const live = $("[data-room-live]");
    let cur = -1, userMoved = false;
    const still = () => reduce.matches && !document.documentElement.classList.contains("motion-on");
    function setRoom(i) {
      if (i === cur) return; cur = i;
      navLinks.forEach((a) => { if (+a.dataset.roomLink === i) a.setAttribute("aria-current", "step"); else a.removeAttribute("aria-current"); });
      const more = $(".tnav__a--more"); if (more) more.removeAttribute("aria-current");
      // vodoravni spisak soba (statična verzija na telefonu) prati trenutnu sobu
      const tn = $(".tnav"); const ca = tn && $(`.tnav [data-room-link="${i}"]`);
      if (tn && ca && tn.scrollWidth > tn.clientWidth) tn.scrollTo({ left: ca.offsetLeft - 20, behavior: "auto" });
      prog.forEach((s, k) => s.classList.toggle("on", k <= i));
      if (userMoved && live && i >= 0) live.textContent = fmt(I.room_of, { i: i + 1, n }) + ": " + $(".troom__h", rooms[i]).textContent;
    }
    const io = new IntersectionObserver((ents) => {
      ents.forEach((en) => {
        if (!en.isIntersecting) return;
        if (en.target.classList.contains("tend")) { hud && hud.classList.add("is-end"); cur = n; navLinks.forEach((a) => a.removeAttribute("aria-current")); return; }
        hud && hud.classList.remove("is-end");
        setRoom(+en.target.dataset.room);
      });
    }, { rootMargin: "-45% 0px -45% 0px" });
    rooms.forEach((r) => io.observe(r));
    const end = $(".tend", tour); end && io.observe(end);
    const moreSec = $(".tmore", tour);
    if (moreSec) new IntersectionObserver((ents) => ents.forEach((en) => {
      if (!en.isIntersecting || !still()) return;
      navLinks.forEach((a) => a.removeAttribute("aria-current")); cur = n;
      const m = $(".tnav__a--more"); if (m) m.setAttribute("aria-current", "step");
    }), { threshold: 0.6 }).observe(moreSec);
    setRoom(0);
    ["wheel", "touchstart", "keydown"].forEach((ev) => addEventListener(ev, () => (userMoved = true), { passive: true, once: true }));
    function go(d) {
      userMoved = true;
      const i = Math.max(0, Math.min(n, cur + d));
      const t = i >= n ? end : rooms[i];
      t && t.scrollIntoView({ behavior: reduce.matches ? "auto" : "smooth", block: "start" });
      if (i >= n) hud && hud.classList.add("is-end");
    }
    document.addEventListener("keydown", (e) => {
      if (still() || document.querySelector("dialog[open]") || e.target.closest("input,select,textarea,button,a")) {
        if (!(e.target.closest && e.target.closest("a,button") && (e.key === "PageDown" || e.key === "PageUp"))) return;
      }
      if (still()) return;
      if (["ArrowDown", "PageDown", " "].includes(e.key) && !e.shiftKey) { if (cur >= n) return; e.preventDefault(); go(1); }
      else if (["ArrowUp", "PageUp"].includes(e.key) || (e.key === " " && e.shiftKey)) { e.preventDefault(); go(-1); }
    });
    $$("[data-step]").forEach((b) => b.addEventListener("click", () => go(+b.dataset.step)));
    // spisak soba
    const sheet = $("[data-sheet]");
    $$("[data-open-sheet]").forEach((b) => b.addEventListener("click", () => openDialog(sheet, b)));
    sheet && $$("a", sheet).forEach((a) => a.addEventListener("click", () => sheet.close()));
    // pomeranje pogleda u sobi (prevlačenje levo-desno; slika je šira od ekrana)
    const tip = $("[data-tip]");
    if (store.get("tip-done") && tip) tip.hidden = true;
    const hideTip = () => { if (tip && !tip.hidden) { tip.hidden = true; store.set("tip-done", "1"); } };
    $("[data-tip-close]") && $("[data-tip-close]").addEventListener("click", hideTip);
    const pan = {};
    rooms.forEach((r) => {
      r.style.touchAction = "pan-y";
      let sx = null, sy = 0, start = 50, active = false;
      r.addEventListener("pointerdown", (e) => {
        if (e.pointerType === "mouse" || still()) return;
        if (e.clientX < 24 || e.clientX > innerWidth - 24) return;
        sx = e.clientX; sy = e.clientY; start = parseFloat(r.style.getPropertyValue("--pan")) || 50; active = false;
      });
      r.addEventListener("pointermove", (e) => {
        if (sx === null) return;
        const dx = e.clientX - sx, dy = e.clientY - sy;
        if (!active && Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) active = true;
        if (active) { const v = Math.max(0, Math.min(100, start - dx / innerWidth * 120)); r.style.setProperty("--pan", v + "%"); hideTip(); }
      });
      ["pointerup", "pointercancel"].forEach((ev) => r.addEventListener(ev, () => { sx = null; }));
    });
    // naginjanje telefona (dodatak; pita se jednom)
    const tiltBtn = $("[data-tilt]"); const tiltStatus = $("[data-tilt-status]");
    let tiltOn = false;
    const onTilt = (e) => {
      if (cur < 0 || !rooms[cur] || e.gamma == null) return;
      const v = Math.max(0, Math.min(100, 50 + e.gamma * 1.6));
      rooms[cur].style.setProperty("--pan", v + "%");
    };
    if (tiltBtn) {
      if (!("DeviceOrientationEvent" in window) || store.get("tilt") === "denied") tiltBtn.hidden = true;
      tiltBtn.addEventListener("click", async () => {
        if (tiltOn) { removeEventListener("deviceorientation", onTilt); tiltOn = false; tiltBtn.setAttribute("aria-pressed", "false"); tiltBtn.textContent = I.tilt; return; }
        try {
          const ask = window.DeviceOrientationEvent && DeviceOrientationEvent.requestPermission;
          const res = ask ? await DeviceOrientationEvent.requestPermission() : "granted";
          if (res !== "granted") throw new Error("denied");
          addEventListener("deviceorientation", onTilt); tiltOn = true; hideTip();
          tiltBtn.setAttribute("aria-pressed", "true"); tiltBtn.textContent = I.tilt_off;
        } catch (err) {
          store.set("tilt", "denied"); tiltBtn.hidden = true;
          if (tiltStatus) tiltStatus.textContent = I.tilt_denied;
        }
      });
    }
  }
})();
