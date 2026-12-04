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

    // okvir slike pokriva scenu (isto kao object-fit: cover), da slojevi i natpisi stoje na kućama
    const frame = $(".home__frame", home);
    function fitFrame() {
      const r = stage.getBoundingClientRect(); const W = r.width, H = r.height, AR = 1920 / 1440;
      const fw = Math.max(W, H * AR), fh = Math.max(H, W / AR);
      const cs = getComputedStyle(frame); const ox = parseFloat(cs.getPropertyValue("--ox")) || 0.5, oy = parseFloat(cs.getPropertyValue("--oy")) || 0.5;
      const up = parseFloat(cs.getPropertyValue("--up")) || 0; // pomeranje slike naviše (deo visine), da kuće budu bliže sredini ekrana
      let top = (H - fh) * oy - fh * up;
      // računar: kraj bazena ispred Lune (80% visine slike) stoji malo iznad donje ivice ekrana
      if (up > 0) top = Math.min(0, Math.max(H - fh, H - 24 - fh * 0.8));
      Object.assign(frame.style, { width: fw + "px", height: fh + "px", left: (W - fw) * ox + "px", top: top + "px" });
      stage.style.setProperty("--fh", fh / 100 + "px");
    }
    fitFrame();
    if ("ResizeObserver" in window) new ResizeObserver(fitFrame).observe(stage); else addEventListener("resize", fitFrame);
    // kuća se podiže i skida krov: miš (prelaz), tastatura (fokus na natpis), dodir (prvi dodir podiže, drugi otvara)
    let lifted = null;
    const lift = (h) => { if (lifted === h) return; lifted = h; ["terra", "luna", "ground"].forEach((k) => home.classList.toggle("is-" + k, h === k)); };
    const targets = $$(".hlabel, [data-hit]", home);
    targets.forEach((el) => {
      const h = el.dataset.house || el.dataset.hit;
      el.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") lift(h); });
      el.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" && lifted !== h) lift(h); });
      el.addEventListener("pointerleave", (e) => {
        if (e.pointerType !== "mouse") return;
        const to = e.relatedTarget;
        if (to && to.closest && (to.closest(`[data-hit="${h}"]`) || to.closest(`.hlabel[data-house="${h}"]`))) return;
        lift(null);
      });
      el.addEventListener("focus", () => { if (el.matches(":focus-visible")) lift(h); });
      el.addEventListener("blur", () => lift(null));
      el.addEventListener("click", (e) => {
        // dodir: prvi dodir samo podiže kuću
        if (e.pointerType && e.pointerType !== "mouse" && lifted !== h) { e.preventDefault(); lift(h); }
      });
    });
    let lastPointer = "mouse";
    addEventListener("pointerdown", (e) => { lastPointer = e.pointerType; }, { passive: true, capture: true });
    // stari pregledači bez e.pointerType na click: koristi poslednji pointerdown
    targets.forEach((el) => el.addEventListener("click", (e) => {
      if (e.pointerType === undefined && lastPointer !== "mouse" && lifted !== (el.dataset.house || el.dataset.hit)) { e.preventDefault(); lift(el.dataset.house || el.dataset.hit); }
    }));
    // dodir van kuće spušta kuću
    document.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse" && !e.target.closest(".hlabel, [data-hit]")) lift(null); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") lift(null); });

    // klik na kuću: kamera "doleti" do kuće (kratak video), pa se otvara stranica kuće u istom kadru
    const fly = $("[data-fly]");
    if (fly && matchMedia("(min-width: 700px)").matches && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const vid = $("video", fly);
      const houseOf = (a) => { const m = (a.getAttribute("href") || "").match(/\/(terra|luna)\/$/); return m ? m[1] : null; };
      let ready = null, going = false;
      const prep = (h) => {
        if (!fly.dataset["v" + h] || ready === h) return;
        ready = h; vid.src = fly.dataset["v" + h]; vid.preload = "auto"; vid.load();
        const im = new Image(); im.sizes = "100vw"; im.srcset = fly.dataset["i" + h]; // slika kuće u keš, da stranica kuće odmah ima kadar
      };
      const links = $$("a", home).filter(houseOf);
      links.forEach((a) => {
        a.addEventListener("pointerenter", () => prep(houseOf(a)));
        a.addEventListener("focus", () => prep(houseOf(a)));
      });
      home.addEventListener("click", (e) => {
        const a = e.target.closest && e.target.closest("a");
        if (!a || e.defaultPrevented || going || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        const h = houseOf(a); if (!h || !fly.dataset["v" + h]) return;
        e.preventDefault(); going = true; prep(h);
        const href = new URL(a.getAttribute("href"), location.href).href; let left = false;
        const go = () => { if (left) return; left = true; location.href = href; };
        fly.hidden = false; requestAnimationFrame(() => fly.classList.add("is-on"));
        vid.currentTime = 0; vid.playbackRate = 1.25; // klip traje ~3,4 s umesto 4,2 s
        const p = vid.play(); if (p && p.catch) p.catch(go);
        const slow = setTimeout(() => { if (vid.paused || vid.currentTime < 0.05) go(); }, 2500); // video nije krenuo: idi odmah
        vid.addEventListener("playing", () => clearTimeout(slow), { once: true });
        vid.addEventListener("ended", () => { fly.classList.add("is-end"); setTimeout(go, 560); }, { once: true });
        vid.addEventListener("error", go, { once: true });
        fly.addEventListener("click", go, { once: true });
        addEventListener("keydown", (k) => { if (k.key === "Escape") go(); }, { once: true });
      });
      // povratak dugmetom "nazad" (stranica iz keša): skloni prelet
      addEventListener("pageshow", (e) => { if (e.persisted) { going = false; fly.classList.remove("is-on", "is-end"); fly.hidden = true; vid.pause(); } });
    }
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
