// Accretion for LeetCode: Monaco editor theme (runs in the page's world to reach window.monaco).
(() => {
  const THEME = {
    base: "vs-dark",
    inherit: true,
    rules: [
      { token: "", foreground: "dbd7d2" },
      { token: "comment", foreground: "86848a", fontStyle: "italic" },
      { token: "keyword", foreground: "f3a8c0" },
      { token: "keyword.flow", foreground: "f3a8c0" },
      { token: "storage", foreground: "f3a8c0" },
      { token: "string", foreground: "a8de9c" },
      { token: "string.escape", foreground: "90d9cd" },
      { token: "regexp", foreground: "90d9cd" },
      { token: "number", foreground: "bba7f2" },
      { token: "constant", foreground: "bba7f2" },
      { token: "type", foreground: "f3dc8a" },
      { token: "type.identifier", foreground: "f3dc8a" },
      { token: "identifier", foreground: "dbd7d2" },
      { token: "function", foreground: "9cc0f0" },
      { token: "delimiter", foreground: "a8a5aa" },
      { token: "delimiter.bracket", foreground: "a8a5aa" },
      { token: "operator", foreground: "90d9cd" },
      { token: "annotation", foreground: "f6bf72" },
      { token: "metatag", foreground: "f6bf72" },
      { token: "tag", foreground: "f3a8c0" },
      { token: "attribute.name", foreground: "f6bf72" },
      { token: "attribute.value", foreground: "a8de9c" },
      { token: "variable.predefined", foreground: "ef796e", fontStyle: "italic" },
    ],
    colors: {
      "editor.background": "#121212",
      "editor.foreground": "#dbd7d2",
      "editorCursor.foreground": "#f6bf72",
      "editor.lineHighlightBackground": "#f3eee708",
      "editor.lineHighlightBorder": "#00000000",
      "editor.selectionBackground": "#f3eee726",
      "editor.inactiveSelectionBackground": "#f3eee714",
      "editor.selectionHighlightBackground": "#9cc0f01f",
      "editor.wordHighlightBackground": "#9cc0f01f",
      "editor.wordHighlightStrongBackground": "#9cc0f033",
      "editor.findMatchBackground": "#f6bf7266",
      "editor.findMatchHighlightBackground": "#f6bf7240",
      "editorLineNumber.foreground": "#555357",
      "editorLineNumber.activeForeground": "#f6bf72",
      "editorIndentGuide.background": "#222122",
      "editorIndentGuide.activeBackground": "#555357",
      "editorWhitespace.foreground": "#2d2c2d",
      "editorBracketMatch.background": "#f6bf7226",
      "editorBracketMatch.border": "#f6bf7280",
      "editorGutter.background": "#121212",
      "editorWidget.background": "#222122",
      "editorWidget.border": "#2d2c2d",
      "editorSuggestWidget.background": "#222122",
      "editorSuggestWidget.border": "#2d2c2d",
      "editorSuggestWidget.selectedBackground": "#f3eee714",
      "editorSuggestWidget.highlightForeground": "#f6bf72",
      "editorHoverWidget.background": "#222122",
      "editorHoverWidget.border": "#2d2c2d",
      "editorError.foreground": "#ef796e",
      "editorWarning.foreground": "#f3dc8a",
      "editorInfo.foreground": "#9cc0f0",
      "scrollbarSlider.background": "#f3eee71f",
      "scrollbarSlider.hoverBackground": "#f3eee733",
      "scrollbarSlider.activeBackground": "#f3eee740",
      "minimap.background": "#121212",
      "focusBorder": "#f6bf7280",
      "input.background": "#19191a",
      "dropdown.background": "#222122",
      "list.hoverBackground": "#f3eee70d",
      "list.activeSelectionBackground": "#f3eee714",
    },
  };

  const isDark = () => {
    const h = document.documentElement;
    return h.classList.contains("dark") || h.dataset.theme === "dark";
  };

  let hooked = null;
  function hook(monaco) {
    if (hooked === monaco) return;
    hooked = monaco;
    monaco.editor.defineTheme("accretion", THEME);
    const original = monaco.editor.setTheme.bind(monaco.editor);
    let lastRequested = "vs-dark";
    monaco.editor.setTheme = (name) => {
      lastRequested = name;
      original(isDark() ? "accretion" : name);
    };
    const apply = () => original(isDark() ? "accretion" : lastRequested === "accretion" ? "vs" : lastRequested);
    apply();
    // Re-apply whenever LeetCode toggles light/dark or creates a new editor.
    new MutationObserver(apply).observe(document.documentElement, { attributes: true, attributeFilter: ["class", "data-theme"] });
    monaco.editor.onDidCreateEditor?.(() => setTimeout(apply, 0));
  }

  const poll = setInterval(() => {
    if (window.monaco?.editor?.defineTheme) hook(window.monaco);
  }, 300);
  // Stop the fast poll after a while; keep a slow one for SPA navigations that load a fresh Monaco.
  setTimeout(() => { clearInterval(poll); setInterval(() => window.monaco?.editor && hook(window.monaco), 2000); }, 60000);
})();
