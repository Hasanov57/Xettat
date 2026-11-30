// Xəttat service worker: routes restore requests to the local model (offscreen doc) or the API.
const MENU_ID = "xettat-restore";

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({ id: MENU_ID, title: "Xəttat ilə düzəlt", contexts: ["editable", "selection"] });
});

let creating = null;
async function ensureOffscreen() {
  if (await chrome.offscreen.hasDocument()) return;
  creating ??= chrome.offscreen.createDocument({
    url: "offscreen.html",
    reasons: ["WORKERS"],
    justification: "Xəttat modelini (WebAssembly) lokal işlətmək üçün",
  });
  try { await creating; } finally { creating = null; }
}

// The model always runs locally (offscreen document, WebAssembly): text never leaves the computer.
async function restore(text) {
  await ensureOffscreen();
  const res = await chrome.runtime.sendMessage({ target: "offscreen", type: "restore", text });
  if (!res?.ok) throw new Error(res?.error ?? "Düzəltmək alınmadı");
  return res.text;
}

async function status() {
  await ensureOffscreen();
  return (await chrome.runtime.sendMessage({ target: "offscreen", type: "status" })) ?? { ok: false };
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg?.target === "offscreen") return false; // not for us
  if (msg?.type === "restore") {
    restore(msg.text).then((text) => sendResponse({ ok: true, text }), (e) => sendResponse({ ok: false, error: String(e.message ?? e) }));
    return true;
  }
  if (msg?.type === "status") {
    status().then(sendResponse, (e) => sendResponse({ ok: false, detail: String(e.message ?? e) }));
    return true;
  }
  if (msg?.type === "open-shortcuts") {
    chrome.tabs.create({ url: "chrome://extensions/shortcuts" });
    return false;
  }
  return false;
});

// Opens the popup with the text already restored — used when the page can't be edited in place
// (cross-origin editor iframes, chrome:// pages, the Web Store, ...).
async function fallbackToPopup(text, note) {
  await chrome.storage.session.set({ pendingText: text ?? "", pendingNote: note });
  try {
    await chrome.action.openPopup();
  } catch {
    await chrome.action.setBadgeText({ text: "!" });
    await chrome.action.setBadgeBackgroundColor({ color: "#b42318" });
  }
}

async function runInTab(tab, { frameId = null, selectionText = "" } = {}) {
  if (!tab?.id) return;
  const fromMenu = frameId != null;
  const target = fromMenu ? { tabId: tab.id, frameIds: [frameId] } : { tabId: tab.id, allFrames: true };
  try {
    if (fromMenu) {
      // the right-clicked frame acts even if the native context menu took focus away from it
      await chrome.scripting.executeScript({ target, func: () => { window.__xettatForce = true; } });
    }
    const results = await chrome.scripting.executeScript({ target, files: ["content.js"] });
    if (results.some((r) => r.result === "handled")) return;
    await fallbackToPopup(selectionText, "Mətn sahəsi tapılmadı. Mətni bura yapışdırın və ya seçib yenidən sınayın.");
  } catch (e) {
    console.warn("Xəttat: bu səhifəyə daxil olmaq mümkün olmadı", e);
    await fallbackToPopup(selectionText,
      "Bu saytda mətni yerində dəyişmək mümkün olmadı. Düzəldilmiş mətni buradan kopyalayın.");
  }
}

chrome.commands.onCommand.addListener(async (command, tab) => {
  if (command !== "restore-text") return;
  tab ??= (await chrome.tabs.query({ active: true, currentWindow: true }))[0];
  runInTab(tab);
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === MENU_ID) runInTab(tab, { frameId: info.frameId ?? 0, selectionText: info.selectionText });
});
