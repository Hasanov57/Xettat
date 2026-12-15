// Runs before first paint (plain script in <head>): dark by default, the visitor's choice is remembered.
(() => {
  let t = "dark";
  try { t = localStorage.getItem("xettat-theme") || t; } catch {}
  document.documentElement.dataset.theme = t;
})();
