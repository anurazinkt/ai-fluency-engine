// Adds a "Check citations" button to chat pages and shows the results in a side panel.
(() => {
  if (window.__hccheckLoaded) return;
  window.__hccheckLoaded = true;

  const LABELS = { verified: "Verified", found: "Case number found", party_mismatch: "Parties do not match",
                   not_found: "Not found: possibly invented", not_checkable: "Check by hand" };

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function show(payload) {
    document.getElementById("hccheck-panel")?.remove();
    const panel = el("div", "hccheck-panel");
    panel.id = "hccheck-panel";
    const head = el("div", "hccheck-head");
    head.append(el("strong", "", "Citation check"));
    const close = el("button", "hccheck-close", "×");
    close.onclick = () => panel.remove();
    head.append(close);
    panel.append(head);
    if (!payload.ok) {
      panel.append(el("div", "hccheck-card not_found",
        `Could not reach the checker: ${payload.error}. Is it running? (hccheck serve)`));
    } else {
      const { summary, results } = payload.data;
      panel.append(el("div", "hccheck-sum", `${summary.citations} citation(s), ${summary.flagged} flagged`));
      for (const r of results) {
        const card = el("div", `hccheck-card ${r.verdict}`);
        card.append(el("div", "hccheck-label", LABELS[r.verdict] || r.verdict));
        card.append(el("div", "hccheck-cite", r.citation));
        card.append(el("div", "", r.message));
        if (r.matched_title) card.append(el("div", "hccheck-rec", `${r.matched_title} · ${r.bench} · ${r.decision_date}`));
        panel.append(card);
      }
      if (!results.length) panel.append(el("div", "", "No High Court case citations found."));
    }
    document.body.append(panel);
  }

  chrome.runtime.onMessage.addListener(msg => {
    if (msg?.type === "hccheck-results") show(msg);
  });

  // Floating button: checks the selected text, or the whole conversation if nothing is selected.
  const btn = el("button", "hccheck-fab", "Check citations");
  btn.onclick = () => {
    const text = (window.getSelection()?.toString() || document.body.innerText || "").slice(0, 200000);
    btn.disabled = true;
    chrome.runtime.sendMessage({ type: "hccheck-check", text }, payload => {
      btn.disabled = false;
      show(payload || { ok: false, error: chrome.runtime.lastError?.message || "no response" });
    });
  };
  if (/chatgpt\.com|claude\.ai|gemini\.google\.com/.test(location.hostname)) document.body.append(btn);
})();
