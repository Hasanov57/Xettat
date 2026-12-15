// Landing page motion: the hero composer types a sentence the English-keyboard way, "presses" the shortcut and
// the letters roll into their Azerbaijani forms (with sparks); the example scenes do the same once when scrolled into
// view. Around that: headline word reveal, pointer spotlight and composer tilt, scroll reveals, count-up stats,
// magnetic buttons with click ripples, a cursor ring and the dark/light toggle. All of it is skipped when the
// visitor's system asks for reduced motion.
// Every pair below is the model's real output (checked with the demo on this page).
import { transitions } from "./app-diff.js";

const HERO = [
  ["uzumun suyu uzume sicradi", "üzümün suyu üzümə sıçradı"],
  ["seher yemeyinden sonra gorusek", "səhər yeməyindən sonra görüşək"],
  ["bu gun shirin bir xeber eshitdim", "bu gün şirin bir xəbər eşitdim"],
  ["meeting-den sonra sene yazaram", "meeting-dən sonra sənə yazaram"],
  ["cay icek?", "çay içək?"],
];
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// One span per character (so each can roll on its own), grouped into word spans that never break mid-word.
function addChar(el, c) {
  const ch = Object.assign(document.createElement("span"), { className: "ch", textContent: c });
  if (c === " ") { el.append(ch); return; }
  let w = el.lastElementChild;
  if (!w || !w.classList.contains("w")) el.append((w = Object.assign(document.createElement("span"), { className: "w" })));
  w.append(ch);
}

function charSpans(el, text) {
  el.replaceChildren();
  for (const c of text) addChar(el, c);
  return [...el.querySelectorAll(".ch")];
}

// A few dots fly out of a freshly restored letter and fade.
function sparks(el) {
  if (reduced) return;
  for (let k = 0; k < 6; k++) {
    const s = Object.assign(document.createElement("span"), { className: "spark" });
    const a = (Math.PI * 2 * k) / 6 + Math.random() * 0.6;
    const r = 14 + Math.random() * 12;
    s.style.setProperty("--dx", `${Math.cos(a) * r}px`);
    s.style.setProperty("--dy", `${Math.sin(a) * r}px`);
    s.addEventListener("animationend", () => s.remove(), { once: true });
    el.append(s);
  }
}

// Rolls each changed letter of el (already showing `from`) into `to`; returns how many letters changed.
async function restore(el, from, to, stagger = 38) {
  const spans = el.querySelector(".ch") ? [...el.querySelectorAll(".ch")] : charSpans(el, from);
  const pairs = transitions(from, to);
  let n = 0;
  for (let i = 0; i < pairs.length; i++) {
    const [a, b] = pairs[i];
    if (a === b) continue;
    n++;
    if (b === "") {
      const gone = spans[i];
      gone.addEventListener("animationend", () => gone.remove(), { once: true });
      gone.classList.add("gone");
      if (reduced) gone.remove();
    }
    else { spans[i].textContent = b; spans[i].classList.add("fix"); sparks(spans[i]); }
    if (!reduced) await sleep(stagger);
  }
  return n;
}

async function hero() {
  const el = document.getElementById("hero-text");
  const badge = document.getElementById("hero-badge");
  const keys = document.querySelector(".kbd-row");
  if (!el) return;
  const say = (n) => { badge.textContent = `${n} hərf düzəldildi`; badge.hidden = false; };
  if (reduced) { say(await restore(el, ...HERO[0])); return; }
  for (let k = 0; ; k = (k + 1) % HERO.length) {
    const [from, to] = HERO[k];
    badge.hidden = true;
    el.replaceChildren();
    for (const c of from) { // type
      addChar(el, c);
      await sleep(c === " " ? 70 : 38 + Math.random() * 45);
    }
    await sleep(550);
    keys.classList.add("pressed");
    await sleep(260);
    keys.classList.remove("pressed");
    say(await restore(el, from, to));
    await sleep(3200);
  }
}

function scenes() {
  const items = [...document.querySelectorAll("[data-from]")];
  const run = (el, delay) => setTimeout(() => restore(el, el.dataset.from, el.dataset.to, 45), delay);
  if (reduced || !("IntersectionObserver" in window)) { items.forEach((el) => run(el, 0)); return; }
  const seen = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      seen.unobserve(e.target);
      run(e.target, 350 + items.indexOf(e.target) * 120);
    }
  }, { threshold: 0.9 });
  items.forEach((el) => seen.observe(el));
}

function nav() {
  const bar = document.querySelector(".nav");
  const onScroll = () => bar.classList.toggle("scrolled", scrollY > 8);
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();
}

// Headline: each word slides up out of its own mask, one after another.
function headline() {
  const h = document.getElementById("hero-title");
  if (!h || reduced) return;
  const parts = [];
  for (const n of [...h.childNodes]) {
    const cls = n.nodeType === 1 ? n.className : "";
    for (const w of n.textContent.split(/\s+/).filter(Boolean)) parts.push([w, cls]);
  }
  h.setAttribute("aria-label", h.textContent.replace(/\s+/g, " ").trim());
  h.replaceChildren();
  parts.forEach(([w, cls], i) => {
    const outer = Object.assign(document.createElement("span"), { className: "word" });
    outer.setAttribute("aria-hidden", "true");
    const inner = Object.assign(document.createElement("span"), { textContent: w });
    if (cls) inner.className = cls;
    inner.style.setProperty("--i", i);
    outer.append(inner);
    h.append(outer, " ");
  });
}

// Hero: a soft light follows the pointer, the composer tilts toward it and the floating letters drift the other way.
function pointerScene() {
  const hero = document.getElementById("hero");
  const card = document.querySelector(".composer");
  const floaters = document.querySelector(".floaters");
  if (!hero || reduced || !matchMedia("(pointer: fine)").matches) return;
  hero.addEventListener("pointermove", (e) => {
    const r = hero.getBoundingClientRect();
    hero.style.setProperty("--mx", `${e.clientX - r.left}px`);
    hero.style.setProperty("--my", `${e.clientY - r.top}px`);
    const c = card.getBoundingClientRect();
    const x = (e.clientX - (c.left + c.width / 2)) / c.width;
    const y = (e.clientY - (c.top + c.height / 2)) / c.height;
    const clamp = (v) => Math.max(-1, Math.min(1, v));
    card.style.setProperty("--ry", `${clamp(x) * 9}deg`);
    card.style.setProperty("--rx", `${clamp(-y) * 7}deg`);
    card.style.setProperty("--gx", `${e.clientX - c.left}px`);
    card.style.setProperty("--gy", `${e.clientY - c.top}px`);
    floaters.style.setProperty("--px", `${clamp(x) * -18}px`);
    floaters.style.setProperty("--py", `${clamp(y) * -14}px`);
  });
  hero.addEventListener("pointerleave", () => {
    for (const v of ["--rx", "--ry"]) card.style.setProperty(v, "0deg");
    for (const v of ["--px", "--py"]) floaters.style.setProperty(v, "0px");
  });
  // per-card spotlight on the example scenes and features
  for (const el of document.querySelectorAll(".scene, .feature")) {
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`);
      el.style.setProperty("--my", `${e.clientY - r.top}px`);
    });
  }
}

// Sections fade, rise and unblur as they scroll in; siblings are staggered. Stats count up from zero.
function reveals() {
  if (reduced || !("IntersectionObserver" in window)) return;
  const groups = [
    "section:not(#hero) h2", "section:not(#hero) .section-lead", ".scene", ".demo", ".hint", ".feature",
    ".stats > div", ".install-grid > div:first-child > a, .file-note", ".steps-card", ".footer-grid > *",
  ];
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      io.unobserve(e.target);
      e.target.classList.add("in");
      const n = e.target.querySelector?.(".stats strong, strong");
      if (e.target.parentElement?.classList.contains("stats") && n) countUp(n);
    }
  }, { threshold: 0.15, rootMargin: "0px 0px -40px 0px" });
  for (const sel of groups) {
    document.querySelectorAll(sel).forEach((el, i) => {
      el.classList.add("reveal");
      el.style.setProperty("--d", `${(i % 4) * 0.09}s`);
      io.observe(el);
    });
  }
}

function countUp(el) {
  const text = el.textContent;
  const m = text.match(/\d+(?:,\d+)?/);
  if (!m) return;
  const target = parseFloat(m[0].replace(",", "."));
  const decimals = (m[0].split(",")[1] ?? "").length;
  const t0 = performance.now(), dur = 1400;
  const frame = (t) => {
    const p = Math.min(1, (t - t0) / dur);
    const v = (target * (1 - Math.pow(1 - p, 3))).toFixed(decimals).replace(".", ",");
    el.textContent = text.replace(m[0], v);
    if (p < 1) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

// Buttons lean toward the pointer and leave a ripple where they were clicked.
function buttons() {
  if (reduced) return;
  const fine = matchMedia("(pointer: fine)").matches;
  for (const b of document.querySelectorAll(".btn")) {
    b.addEventListener("pointerdown", (e) => {
      const r = b.getBoundingClientRect();
      const s = Object.assign(document.createElement("span"), { className: "ripple" });
      s.style.left = `${e.clientX - r.left}px`;
      s.style.top = `${e.clientY - r.top}px`;
      s.addEventListener("animationend", () => s.remove(), { once: true });
      b.append(s);
    });
    if (!fine || b.closest(".demo")) continue;
    b.addEventListener("pointermove", (e) => {
      const r = b.getBoundingClientRect();
      b.style.setProperty("--tx", `${(e.clientX - r.left - r.width / 2) * 0.22}px`);
      b.style.setProperty("--ty", `${(e.clientY - r.top - r.height / 2) * 0.3}px`);
    });
    b.addEventListener("pointerleave", () => { b.style.setProperty("--tx", "0px"); b.style.setProperty("--ty", "0px"); });
  }
}

// A ring trails the pointer, swells over anything clickable and pulses on click.
function cursor() {
  const ring = document.querySelector(".cursor");
  if (!ring || reduced || !matchMedia("(pointer: fine)").matches) return;
  let x = -100, y = -100, cx = x, cy = y;
  addEventListener("pointermove", (e) => {
    x = e.clientX; y = e.clientY;
    ring.classList.add("on");
    ring.classList.toggle("hover", !!e.target.closest?.("a, button, textarea, .scene"));
  }, { passive: true });
  document.addEventListener("pointerleave", () => ring.classList.remove("on"));
  addEventListener("pointerdown", () => {
    ring.classList.remove("click");
    void ring.offsetWidth; // restart the animation
    ring.classList.add("click");
  });
  const tick = () => {
    cx += (x - cx) * 0.2; cy += (y - cy) * 0.2;
    ring.style.setProperty("--cx", `${cx}px`);
    ring.style.setProperty("--cy", `${cy}px`);
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// Dark/light toggle. Where the browser supports view transitions the new theme grows out of the button as a circle.
function themeToggle() {
  const btn = document.getElementById("theme-toggle");
  if (!btn) return;
  const root = document.documentElement;
  const meta = document.querySelector('meta[name="theme-color"]');
  const apply = (t) => {
    root.dataset.theme = t;
    if (meta) meta.content = t === "dark" ? "#09090b" : "#ffffff";
    btn.setAttribute("aria-pressed", String(t === "dark"));
    try { localStorage.setItem("xettat-theme", t); } catch {}
  };
  apply(root.dataset.theme === "light" ? "light" : "dark");
  btn.addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    if (reduced || !document.startViewTransition) { apply(next); return; }
    const r = btn.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    const end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.startViewTransition(() => apply(next)).ready.then(() => {
      root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${end}px at ${x}px ${y}px)`] },
        { duration: 650, easing: "cubic-bezier(.2, .8, .2, 1)", pseudoElement: "::view-transition-new(root)" });
    });
  });
}

themeToggle();
headline();
nav();
hero();
scenes();
pointerScene();
reveals();
buttons();
cursor();
