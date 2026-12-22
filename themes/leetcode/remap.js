// Accretion for LeetCode: rewrites every color in LeetCode's stylesheets onto the Accretion palette.
// Rules are re-emitted with the same selectors, scoped to dark mode with zero added specificity,
// so the cascade order is preserved and light mode is untouched.
(() => {
  const DARK = "html.dark, html[data-theme='dark']";

  // Graphite scale: [max source lightness, target rgb]
  const GRAYS = [
    [20, [10, 10, 11]], [30, [15, 15, 16]], [42, [25, 25, 26]], [55, [34, 33, 34]],
    [70, [45, 44, 45]], [90, [58, 57, 59]], [110, [85, 83, 87]], [150, [134, 132, 138]],
    [185, [168, 165, 170]], [230, [219, 215, 210]], [256, [243, 238, 231]],
  ];
  const ACC = {
    red: [239, 121, 110], peach: [246, 191, 114], yellow: [243, 220, 138], green: [168, 222, 156],
    cyan: [144, 217, 205], blue: [156, 192, 240], purple: [187, 167, 242], pink: [243, 168, 192],
  };
  // LeetCode's known brand/difficulty colors, matched before the hue fallback.
  const KNOWN = {
    "255,161,22": ACC.peach, "255,184,0": ACC.yellow, "255,192,30": ACC.yellow, "255,192,31": ACC.yellow,
    "0,184,163": ACC.green, "0,175,155": ACC.green, "44,187,93": ACC.green, "45,181,93": ACC.green,
    "255,55,95": ACC.red, "255,45,85": ACC.red, "239,71,67": ACC.red, "248,97,92": ACC.red,
    "10,132,255": ACC.blue, "0,122,255": ACC.blue, "60,141,255": ACC.blue,
  };

  function hue(r, g, b) {
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    if (!d) return 0;
    let h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return (h * 60 + 360) % 360;
  }
  function accentFor(h) {
    if (h < 15 || h >= 345) return ACC.red;
    if (h < 40) return ACC.peach;
    if (h < 70) return ACC.yellow;
    if (h < 160) return ACC.green;
    if (h < 195) return ACC.cyan;
    if (h < 250) return ACC.blue;
    if (h < 290) return ACC.purple;
    return ACC.pink;
  }
  const mix = (a, b, t) => a.map((v, i) => Math.round(v * t + b[i] * (1 - t)));

  function mapRgb(r, g, b, a) {
    const known = KNOWN[`${r},${g},${b}`];
    if (known) return known;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), L = (r + g + b) / 3;
    if (mx - mn <= 16) {
      if (a < 1 && L >= 180) return [243, 238, 231]; // white overlay
      if (a < 1 && L <= 45) return [10, 10, 11];     // black overlay
      return GRAYS.find(([max]) => L < max)[1];
    }
    const acc = accentFor(hue(r, g, b));
    const light = mx / 255;
    // Dark tinted surfaces keep their darkness: blend the accent into graphite.
    return light < 0.55 ? mix(acc, [18, 18, 18], Math.max(0.12, light / 0.55 * 0.6)) : acc;
  }

  const out = (rgb, alpha) => (alpha == null ? `rgb(${rgb.join(", ")})` : `rgba(${rgb.join(", ")}, ${alpha})`);
  const HEX = /#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b/gi;
  const RGB = /rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*(?:[,/]\s*([^)]+))?\)/gi;

  function remapValue(v, prop = "--") {
    let changed = false;
    let s = v.replace(RGB, (_m, r, g, b, a) => {
      changed = true;
      const num = a == null ? 1 : parseFloat(a);
      const rgb = mapRgb(+r, +g, +b, isNaN(num) ? 1 : num);
      if (a == null) return out(rgb);
      return /^[\d.]+%?$/.test(a.trim()) ? out(rgb, a.trim()) : `rgb(${rgb.join(" ")} / ${a.trim()})`;
    });
    s = s.replace(HEX, (_m, h) => {
      changed = true;
      if (h.length <= 4) h = [...h].map((c) => c + c).join("");
      const n = [0, 2, 4, 6].map((i) => parseInt(h.slice(i, i + 2), 16));
      const a = h.length === 8 ? +(n[3] / 255).toFixed(3) : 1;
      return out(mapRgb(n[0], n[1], n[2], a), h.length === 8 ? a : undefined);
    });
    // Tailwind-style channel vars: "--x: 38 38 38"
    const ch = !changed && prop.startsWith("--") && /^\s*(\d+)\s+(\d+)\s+(\d+)\s*$/.exec(v);
    if (ch) return { s: mapRgb(+ch[1], +ch[2], +ch[3], 1).join(" "), changed: true };
    return { s, changed };
  }

  function scope(selectorText) {
    return selectorText.split(/,(?![^(]*\))/).map((p) => {
      p = p.trim();
      const m = /^(html|:root|\.dark|\[data-theme=["']?dark["']?\])/.exec(p);
      if (m) return m[0] + `:where(.dark, [data-theme="dark"])` + p.slice(m[0].length);
      return `:where(${DARK}) ${p}`;
    }).join(", ");
  }

  function convertRules(rules, acc) {
    for (const rule of rules) {
      if (rule instanceof CSSStyleRule) {
        const decls = [];
        for (const prop of rule.style) {
          const val = rule.style.getPropertyValue(prop);
          if (!val) continue;
          const { s, changed } = remapValue(val, prop);
          if (changed) decls.push(`${prop}: ${s}${rule.style.getPropertyPriority(prop) ? " !important" : ""};`);
        }
        if (decls.length) acc.push(`${scope(rule.selectorText)} { ${decls.join(" ")} }`);
        if (rule.cssRules?.length) { // native CSS nesting
          const inner = []; convertRules(rule.cssRules, inner);
          if (inner.length) acc.push(...inner);
        }
      } else if (rule instanceof CSSMediaRule || rule instanceof CSSSupportsRule || (self.CSSLayerBlockRule && rule instanceof CSSLayerBlockRule)) {
        const inner = []; convertRules(rule.cssRules, inner);
        if (inner.length) {
          const head = rule instanceof CSSMediaRule ? `@media ${rule.conditionText}`
            : rule instanceof CSSSupportsRule ? `@supports ${rule.conditionText}` : `@layer ${rule.name}`;
          acc.push(`${head} { ${inner.join("\n")} }`);
        }
      }
    }
  }

  const remoteCache = new Map(); // href -> converted css text
  const fetchCss = (url) => new Promise((res) => chrome.runtime.sendMessage({ type: "fetchCss", url }, (r) => res(r?.text || "")));

  let styleEl, busy = false, pending = false, lastSig = "";
  async function rebuild() {
    if (busy) { pending = true; return; }
    busy = true;
    try {
      const parts = [];
      let sig = "";
      for (const sheet of document.styleSheets) {
        if (sheet.ownerNode === styleEl) continue;
        let rules = null;
        try { rules = sheet.cssRules; } catch {}
        if (rules) {
          sig += rules.length + ";";
          convertRules(rules, parts);
        } else if (sheet.href) {
          sig += sheet.href + ";";
          if (!remoteCache.has(sheet.href)) {
            remoteCache.set(sheet.href, "");
            const text = await fetchCss(sheet.href);
            const tmp = new CSSStyleSheet();
            try { tmp.replaceSync(text); } catch {}
            const acc = []; convertRules(tmp.cssRules, acc);
            remoteCache.set(sheet.href, acc.join("\n"));
          }
          parts.push(remoteCache.get(sheet.href));
        }
      }
      if (sig !== lastSig) {
        lastSig = sig;
        if (!styleEl) { styleEl = document.createElement("style"); styleEl.id = "accretion-leetcode"; }
        styleEl.textContent = parts.join("\n");
      }
      if (styleEl && document.head && document.head.lastElementChild !== styleEl) document.head.appendChild(styleEl);
    } finally {
      busy = false;
      if (pending) { pending = false; schedule(); }
    }
  }

  let timer;
  const schedule = () => { clearTimeout(timer); timer = setTimeout(rebuild, 120); };
  new MutationObserver((muts) => {
    if (muts.some((m) => [...m.addedNodes, ...m.removedNodes].some((n) => n !== styleEl && (n.nodeName === "STYLE" || n.nodeName === "LINK")))) schedule();
  }).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener("DOMContentLoaded", schedule);
  window.addEventListener("load", schedule);
  setInterval(rebuild, 3000); // catches CSS-in-JS rules added through insertRule
  schedule();
})();
