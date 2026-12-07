(() => {
  const root = document.documentElement;
  const button = document.getElementById("themeToggle");
  const icon = document.getElementById("themeIcon");
  const saved = localStorage.getItem("vc-theme");
  if (saved) root.dataset.theme = saved;
  const updateIcon = () => { if (icon) icon.textContent = root.dataset.theme === "dark" ? "☀" : "☾"; };
  updateIcon();
  button?.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("vc-theme", root.dataset.theme);
    updateIcon();
  });
  const liveUrl = window.LIVE_STATUS_URL;
  async function refreshLive() {
    if (!liveUrl) return;
    try {
      const response = await fetch(liveUrl, {headers: {"X-Requested-With": "XMLHttpRequest"}});
      if (!response.ok) return;
      const data = await response.json();
      const label = document.getElementById("lastUpdated");
      if (label) label.textContent = "Last checked " + new Date(data.updated_at).toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"});
      document.querySelectorAll("[data-shift-id]").forEach(node => {
        const shift = data.shifts.find(s => String(s.id) === node.dataset.shiftId);
        if (shift) node.textContent = `${shift.filled}/${shift.capacity} filled`;
      });
    } catch (_) { /* Keep the last successful status visible when offline. */ }
  }
  refreshLive();
  if (liveUrl) window.setInterval(refreshLive, 15000);
})();
