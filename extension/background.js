// Calls the checker API and sends the results back to the page.
const DEFAULTS = { apiUrl: "http://127.0.0.1:8000", mode: "lite" };

async function settings() {
  return { ...DEFAULTS, ...(await chrome.storage.sync.get(["apiUrl", "mode"])) };
}

async function check(text) {
  const { apiUrl, mode } = await settings();
  const res = await fetch(`${apiUrl.replace(/\/$/, "")}/v1/check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, mode })
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || res.statusText);
  return data;
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({ id: "hccheck", title: "Check High Court citations", contexts: ["selection"] });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== "hccheck" || !tab?.id) return;
  await chrome.scripting.insertCSS({ target: { tabId: tab.id }, files: ["panel.css"] }).catch(() => {});
  await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ["content.js"] }).catch(() => {});
  let payload;
  try { payload = { ok: true, data: await check(info.selectionText || "") }; }
  catch (e) { payload = { ok: false, error: String(e.message || e) }; }
  chrome.tabs.sendMessage(tab.id, { type: "hccheck-results", ...payload });
});

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg?.type !== "hccheck-check") return;
  check(msg.text)
    .then(data => reply({ ok: true, data }))
    .catch(e => reply({ ok: false, error: String(e.message || e) }));
  return true; // keep the channel open for the async reply
});
