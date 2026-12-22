// Fetches cross-origin stylesheets (e.g. assets.leetcode.com) whose rules the page can't read.
chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg?.type !== "fetchCss") return;
  fetch(msg.url, { credentials: "omit" })
    .then((r) => (r.ok ? r.text() : ""))
    .then((text) => reply({ text }))
    .catch(() => reply({ text: "" }));
  return true;
});
