const $ = (id) => document.getElementById(id);
const text = $("text"), fix = $("fix"), copy = $("copy"), note = $("note");

function showNote(msg, isError = false) {
  note.textContent = msg;
  note.classList.toggle("error", isError);
  note.hidden = !msg;
}

function sync() {
  const has = text.value.trim().length > 0;
  fix.disabled = !has;
  copy.disabled = !has;
}

async function run() {
  if (!text.value.trim()) return;
  fix.disabled = true;
  const res = await chrome.runtime.sendMessage({ type: "restore", text: text.value })
    .catch((e) => ({ ok: false, error: String(e) }));
  fix.disabled = false;
  if (res?.ok) {
    text.value = res.text;
    showNote("");
    fix.textContent = "Düzəldildi";
    setTimeout(() => (fix.textContent = "Düzəlt"), 1200);
  } else {
    showNote(res?.error ?? "Düzəltmək alınmadı", true);
  }
}

fix.addEventListener("click", run);
text.addEventListener("input", sync);
text.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) run();
});
copy.addEventListener("click", async () => {
  await navigator.clipboard.writeText(text.value);
  copy.textContent = "Kopyalandı";
  setTimeout(() => (copy.textContent = "Kopyala"), 1200);
});
$("shortcuts").addEventListener("click", () => chrome.runtime.sendMessage({ type: "open-shortcuts" }));

// Only surface the model state when something is wrong (e.g. files missing).
chrome.runtime.sendMessage({ type: "status" }).then((s) => {
  if (!s?.ok) showNote(s?.detail ?? "Xəttat hazır deyil", true);
}).catch(() => {});

// Text handed over by the page shortcut when it could not edit the page itself.
chrome.storage.session.get(["pendingText", "pendingNote"]).then(async ({ pendingText, pendingNote }) => {
  if (pendingText === undefined && !pendingNote) return;
  await chrome.storage.session.remove(["pendingText", "pendingNote"]);
  await chrome.action.setBadgeText({ text: "" });
  if (pendingNote) showNote(pendingNote);
  if (pendingText) {
    text.value = pendingText;
    sync();
    run();
  }
});
