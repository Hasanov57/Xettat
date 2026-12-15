// Runs before first paint (plain blocking script, CSP allows only 'self') so the page never flashes the wrong theme.
// Dark is the default; a visitor's choice from the toggle in the header is remembered.
(function () {
  var t = "dark";
  try { t = localStorage.getItem("xettat-theme") || "dark"; } catch (e) {}
  document.documentElement.dataset.theme = t;
})();
