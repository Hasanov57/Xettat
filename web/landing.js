// Landing page motion: the hero composer types a sentence the English-keyboard way, "presses" the shortcut and
// the letters roll into their Azerbaijani forms; the example scenes do the same once when scrolled into view.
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

// Moves the lens ring over a character span (lens is positioned inside the span's nearest positioned box).
function aim(lens, span) {
  if (!lens) return;
  const box = lens.offsetParent.getBoundingClientRect(), r = span.getBoundingClientRect();
  lens.style.transform = `translate(${r.left - box.left + r.width / 2 - 19}px, ${r.top - box.top + r.height / 2 - 19}px)`;
  lens.classList.add("on");
}

// Rolls each changed letter of el (already showing `from`) into `to`; returns how many letters changed.
async function restore(el, from, to, stagger = 38, lens = null) {
  const spans = el.querySelector(".ch") ? [...el.querySelectorAll(".ch")] : charSpans(el, from);
  const pairs = transitions(from, to);
  let n = 0;
  for (let i = 0; i < pairs.length; i++) {
    const [a, b] = pairs[i];
    if (a === b) continue;
    n++;
    if (lens && !reduced) { aim(lens, spans[i]); await sleep(110); }
    if (b === "") {
      const gone = spans[i];
      gone.addEventListener("animationend", () => gone.remove(), { once: true });
      gone.classList.add("gone");
      if (reduced) gone.remove();
    }
    else { spans[i].textContent = b; spans[i].classList.add("fix"); }
    if (!reduced) await sleep(stagger);
  }
  return n;
}

async function hero() {
  const el = document.getElementById("hero-text");
  const badge = document.getElementById("hero-badge");
  const lens = document.getElementById("hero-lens");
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
    say(await restore(el, from, to, 30, lens));
    await sleep(350);
    lens.classList.remove("on");
    await sleep(2900);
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

function themeToggle() {
  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = t;
    try { localStorage.setItem("xettat-theme", t); } catch {}
  });
}

// Duplicates the word strip so the CSS loop (translateX -50%) is seamless.
function marquee() {
  const track = document.querySelector(".marquee-track");
  if (!track) return;
  for (const li of [...track.children]) {
    const copy = li.cloneNode(true);
    copy.setAttribute("aria-hidden", "true");
    track.append(copy);
  }
}

// Composer tilts and the floating letters drift with the pointer (desktop only).
function parallax() {
  const hero = document.getElementById("hero");
  const composer = document.querySelector(".composer");
  const floaters = document.querySelector(".floaters");
  if (reduced || !hero || !matchMedia("(pointer: fine)").matches) return;
  hero.addEventListener("pointermove", (e) => {
    const r = hero.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1;
    composer.style.setProperty("--ry", `${x * 5}deg`);
    composer.style.setProperty("--rx", `${-y * 4}deg`);
    floaters.style.setProperty("--mx", x.toFixed(3));
    floaters.style.setProperty("--my", y.toFixed(3));
  });
  hero.addEventListener("pointerleave", () => {
    for (const k of ["--rx", "--ry"]) composer.style.removeProperty(k);
    for (const k of ["--mx", "--my"]) floaters.style.removeProperty(k);
  });
}

// Section content rises in once when it enters the viewport. Classes are added here, so without JS
// (or with reduced motion) everything is simply visible.
function reveal() {
  if (reduced || !("IntersectionObserver" in window)) return;
  const items = document.querySelectorAll(".section h2, .section-lead, .scenes, .demo, .hint, .features, .stats, .install-grid > *");
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }, { threshold: 0.15 });
  items.forEach((el) => { el.classList.add("reveal"); io.observe(el); });
}

// Cards: a soft light follows the pointer.
function spotlight() {
  if (reduced || !matchMedia("(pointer: fine)").matches) return;
  for (const el of document.querySelectorAll(".spot")) {
    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--px", `${e.clientX - r.left}px`);
      el.style.setProperty("--py", `${e.clientY - r.top}px`);
    });
    el.addEventListener("pointerleave", () => { el.style.removeProperty("--px"); el.style.removeProperty("--py"); });
  }
}

// Runs fn(el) once when el is well inside the viewport (immediately without IntersectionObserver / with reduced motion).
function onceVisible(els, fn, threshold = 0.5) {
  if (reduced || !("IntersectionObserver" in window)) { els.forEach(fn); return; }
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); }
  }, { threshold });
  els.forEach((el) => io.observe(el));
}

// Numbers count up from zero (Azerbaijani decimal comma).
function counters() {
  const fmt = (v, dec) => v.toFixed(dec).replace(".", ",");
  onceVisible([...document.querySelectorAll("[data-count]")], (el) => {
    const end = Number(el.dataset.count), dec = Number(el.dataset.dec ?? 0);
    const pre = el.dataset.prefix ?? "", suf = el.dataset.suffix ?? "";
    if (reduced) return;
    const t0 = performance.now(), dur = 1400;
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = pre + fmt(end * e, dec) + suf;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

// Installation steps light up in order.
function steps() {
  const list = document.querySelector(".steps");
  if (!list) return;
  onceVisible([list], async () => {
    for (const li of list.children) { li.classList.add("lit"); if (!reduced) await sleep(380); }
  }, 0.4);
}

themeToggle();
spotlight();
counters();
steps();
nav();
marquee();
parallax();
reveal();
hero();
scenes();
