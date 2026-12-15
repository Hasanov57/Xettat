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
    else { spans[i].textContent = b; spans[i].classList.add("fix"); }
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

nav();
hero();
scenes();
