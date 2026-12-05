const DEFAULTS = { apiUrl: "http://127.0.0.1:8000", mode: "lite" };
const $ = id => document.getElementById(id);

chrome.storage.sync.get(["apiUrl", "mode"]).then(s => {
  $("apiUrl").value = s.apiUrl || DEFAULTS.apiUrl;
  $("mode").value = s.mode || DEFAULTS.mode;
});

$("save").onclick = async () => {
  const apiUrl = $("apiUrl").value.trim() || DEFAULTS.apiUrl;
  // A hosted checker (https) needs the user's permission to be contacted.
  if (apiUrl.startsWith("https://")) {
    const origin = new URL(apiUrl).origin + "/*";
    const granted = await chrome.permissions.request({ origins: [origin] });
    if (!granted) { $("status").textContent = "Permission needed to reach that address."; return; }
  }
  await chrome.storage.sync.set({ apiUrl, mode: $("mode").value });
  try {
    const h = await (await fetch(apiUrl.replace(/\/$/, "") + "/v1/health")).json();
    $("status").textContent = `Saved. Connected: ${h.courts}, ${h.decision_years.join("–")}.`;
  } catch {
    $("status").textContent = "Saved, but the checker is not reachable. Is it running?";
  }
};
