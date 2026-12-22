"""Render the README images from the real tools.

Installs the ports into a temporary home folder, runs each tool inside a private
tmux server, captures the screen with its colors and draws it with headless
Chrome, using the background and opacity from palette.json over the wallpaper.

Needs macOS with Google Chrome, tmux, bat, btop, eza, micro, a JetBrainsMono
Nerd Font, and Catppuccin for tmux in ~/.config/tmux/plugins.

Run: python3 scripts/render_previews.py [name ...]
"""

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PALETTE = json.loads((ROOT / "palette.json").read_text())
ANSI = [*PALETTE["ansi"]["normal"].values(), *PALETTE["ansi"]["bright"].values()]
GRAPHITE = {name: c["hex"] for name, c in PALETTE["graphite"].items()}
ACCENTS = {name: c["hex"] for name, c in PALETTE["accents"].items()}
FONT = "'JetBrainsMono Nerd Font', 'JetBrains Mono', monospace"
FONT_SIZE, CELL_W, CELL_H = 15, 9, 20  # px; JetBrains Mono is 0.6 em wide
SGR = re.compile(r"\x1b\[([0-9;:]*)m")
ESCAPES = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][0-9A-B]|[\x0e\x0f]")

# name: (columns, rows, command, seconds to wait, keys to press)
SHOTS = {
    "terminal": (
        92,
        18,
        "clear; eza -l --icons=always --group-directories-first --no-user"
        " --time-style=long-iso; echo; ./examples/ansi.sh; sleep 30",
        1.5,
        [],
    ),
    "python": (
        88,
        29,
        "clear; bat --italic-text=always --style=numbers --paging=never examples/orbit.py; sleep 30",
        1.5,
        [],
    ),
    "rust": (
        88,
        33,
        "clear; bat --italic-text=always --style=numbers --paging=never examples/disk.rs; sleep 30",
        1.5,
        [],
    ),
    "typescript": (
        88,
        19,
        "clear; bat --italic-text=always --style=numbers --paging=never examples/palette.ts; sleep 30",
        1.5,
        [],
    ),
    "diff": (
        88,
        10,
        "clear; bat --italic-text=always --style=numbers --paging=never examples/changes.diff; sleep 30",
        1.5,
        [],
    ),
    "btop": (110, 32, "clear; btop --force-utf", 16, []),
    "micro": (92, 26, "clear; micro examples/orbit.py", 2, ["Down"] * 9),
    "tmux": (
        128,
        28,
        "clear; env -u TMUX tmux -L accretion-inner -f ~/.config/tmux/tmux.conf"
        " new-session -s accretion -n code 'bat --italic-text=always --style=numbers --paging=never"
        " --line-range=:24 examples/disk.rs; sleep 60' \\; new-window -d -n shell 'sleep 60'"
        " \\; new-window -d -n logs 'sleep 60' \\; split-window -h -l 46"
        " './examples/ansi.sh; echo; python3 examples/orbit.py; sleep 60'",
        3,
        [],
    ),
}


def xterm(index: int) -> str:
    """Hex value of a color in the xterm 256-color table."""
    if index < 16:
        return ANSI[index]
    if index >= 232:
        return "#" + f"{8 + (index - 232) * 10:02x}" * 3
    index -= 16
    levels = [0, 95, 135, 175, 215, 255]
    return "#" + "".join(f"{levels[i]:02x}" for i in (index // 36, index // 6 % 6, index % 6))


def apply_sgr(params: str, style: dict) -> None:
    codes = [int(c or 0) for c in re.split("[;:]", params)]
    while codes:
        code = codes.pop(0)
        if code == 0:
            style.clear()
        elif code in (38, 48):
            key = "fg" if code == 38 else "bg"
            if codes.pop(0) == 2:
                style[key] = "#" + "".join(f"{codes.pop(0):02x}" for _ in range(3))
            else:
                style[key] = xterm(codes.pop(0))
        elif 30 <= code <= 37:
            style["fg"] = ANSI[code - 30]
        elif 90 <= code <= 97:
            style["fg"] = ANSI[code - 82]
        elif 40 <= code <= 47:
            style["bg"] = ANSI[code - 40]
        elif 100 <= code <= 107:
            style["bg"] = ANSI[code - 92]
        elif code in (39, 49):
            style.pop("fg" if code == 39 else "bg", None)
        elif code == 22:
            style.pop("bold", None)
            style.pop("dim", None)
        elif code in (1, 2, 3, 4, 7):
            style[{1: "bold", 2: "dim", 3: "italic", 4: "underline", 7: "reverse"}[code]] = True
        elif code in (23, 24, 27):
            style.pop({23: "italic", 24: "underline", 27: "reverse"}[code], None)


def span(text: str, style: dict) -> str:
    fg, bg = style.get("fg", GRAPHITE["foreground"]), style.get("bg")
    if style.get("reverse"):
        fg, bg = bg or GRAPHITE["background"], fg
    css = f"color:{fg};"
    # Ghostty applies its opacity to the default background only.
    if bg and bg.lower() != GRAPHITE["background"].lower():
        css += f"background:{bg};"
    css += "font-weight:700;" if style.get("bold") else ""
    css += "opacity:.6;" if style.get("dim") else ""
    css += "font-style:italic;" if style.get("italic") else ""
    css += "text-decoration:underline;" if style.get("underline") else ""
    # One box per symbol keeps glyphs from fallback fonts on the grid.
    parts = re.findall(r"[ -~]+|[^ -~]", text)
    return "".join(
        f'<span style="{css}{"" if part.isascii() else f"width:{CELL_W}px;"}">{html.escape(part)}</span>'
        for part in parts
    )


def to_html(screen: str) -> str:
    style: dict = {}
    out = []
    for line in ESCAPES.sub("", screen).split("\n"):
        cells = ""
        for i, part in enumerate(SGR.split(line)):
            if i % 2:
                apply_sgr(part, style)
            elif part:
                cells += span(part, style)
        out.append(f"<div>{cells}</div>")
    return "".join(out)


def screenshot(page: str, target: Path, width: int, height: int, scale: int = 2) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source = Path(tmp) / "page.html"
        source.write_text(page)
        subprocess.run(
            [
                CHROME,
                "--headless",
                f"--user-data-dir={tmp}/profile",
                "--no-first-run",
                "--hide-scrollbars",
                "--allow-file-access-from-files",
                f"--force-device-scale-factor={scale}",
                f"--window-size={width},{height}",
                f"--screenshot={target}",
                source.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=90,
        )
    print(target.relative_to(ROOT))


def window(content: str, cols: int, rows: int, target: Path) -> None:
    """Draw captured cells as a borderless window over the wallpaper."""
    pad, margin = 18, 170 if target.stem == "terminal" else 56
    width = cols * CELL_W + 2 * (pad + margin)
    height = rows * CELL_H + 2 * (pad + margin)
    r, g, b = (int(GRAPHITE["background"][i : i + 2], 16) for i in (1, 3, 5))
    page = f"""<!doctype html><meta charset="utf-8"><style>
    body {{ margin:0; width:{width}px; height:{height}px;
      background:url("{(ASSETS / "wallpaper.png").as_uri()}") center/cover; }}
    main {{ position:absolute; inset:{margin}px; padding:{pad}px; overflow:hidden;
      border-radius:12px; font:{FONT_SIZE}px/{CELL_H}px {FONT}; font-variant-ligatures:none;
      background:rgba({r},{g},{b},{PALETTE["backgroundOpacity"]});
      box-shadow:0 0 0 1px {GRAPHITE["selection"]}, 0 18px 50px #000a; }}
    div {{ height:{CELL_H}px; white-space:pre; }}
    span {{ display:inline-block; height:{CELL_H}px; vertical-align:top; white-space:pre; }}
    </style><main>{content}</main>"""
    screenshot(page, target, width, height)


def capture(name: str, home: Path) -> None:
    cols, rows, command, wait, keys = SHOTS[name]
    env = {
        "HOME": str(home),
        "PATH": os.environ["PATH"],
        "LANG": "en_US.UTF-8",
        "TERM": "xterm-256color",
        "COLORTERM": "truecolor",
        "BAT_THEME": "Accretion",
        "EZA_CONFIG_DIR": str(home / ".config/eza"),
        "PS1": "",
    }

    def tmux(*args: str) -> str:
        return subprocess.run(
            ["tmux", "-L", "accretion-preview", *args],
            env=env,
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    tmux("-f", "/dev/null", "new-session", "-d", "-x", str(cols), "-y", str(rows), "bash --norc --noprofile")
    try:
        tmux("set", "-g", "status", "off")
        tmux("set", "-ga", "terminal-overrides", ",*:Tc")
        time.sleep(0.4)
        tmux("send-keys", command, "Enter")
        time.sleep(wait)
        for key in keys:
            tmux("send-keys", key)
        time.sleep(0.5)
        screen = tmux("capture-pane", "-e", "-p", "-N")
    finally:
        tmux("kill-server")
        subprocess.run(
            ["tmux", "-L", "accretion-inner", "kill-server"], env=env, check=False, capture_output=True
        )
    lines = "\n".join(screen.split("\n")[:rows])
    window(to_html(lines), cols, rows, ASSETS / f"{name}.png")


def prepare_home(home: Path) -> None:
    env = {"HOME": str(home), "PATH": os.environ["PATH"]}
    subprocess.run([ROOT / "install.sh", "all"], env=env, check=True, capture_output=True)
    config = home / ".config"
    (config / "btop/btop.conf").write_text(
        f'color_theme = "{config}/btop/themes/accretion.theme"\n'
        'theme_background = false\nshown_boxes = "cpu mem net"\nupdate_ms = 200\n'
        "show_battery = false\nshow_uptime = false\n"
    )
    (config / "micro/settings.json").write_text('{"colorscheme": "accretion"}')
    shutil.copy(ROOT / "themes/tmux/tmux.conf.example", config / "tmux/tmux.conf")
    (config / "tmux/plugins").symlink_to(Path.home() / ".config/tmux/plugins")


def palette_image() -> None:
    def row(title: str, colors: dict, height: int) -> str:
        cells = ""
        for name, value in colors.items():
            light = sum(int(value[i : i + 2], 16) for i in (1, 3, 5)) > 330
            ink = GRAPHITE["editor"] if light else GRAPHITE["foreground"]
            cells += (
                f'<div style="background:{value};color:{ink};height:{height}px">'
                f"<b>{name}</b><i>{value}</i></div>"
            )
        return f"<h2>{title}</h2><section>{cells}</section>"

    page = f"""<!doctype html><meta charset="utf-8"><style>
    body {{ margin:0; padding:36px 44px; background:{GRAPHITE["void"]}; font:13px {FONT}; }}
    h2 {{ margin:0 0 12px; font-size:13px; font-weight:500; color:{GRAPHITE["muted"]}; }}
    section {{ display:flex; margin-bottom:30px; border-radius:12px; overflow:hidden;
      box-shadow:0 0 0 1px {GRAPHITE["border"]}; }}
    div {{ flex:1; box-sizing:border-box; padding:12px; display:flex; flex-direction:column;
      justify-content:flex-end; gap:3px; }}
    b {{ font-weight:600; }} i {{ font-style:normal; font-size:11px; opacity:.75; }}
    </style>{row("Accents", ACCENTS, 150)}{row("Graphite", GRAPHITE, 110)}"""
    screenshot(page, ASSETS / "palette.png", 1240, 432)


def hero_image() -> None:
    dots = "".join(f'<i style="background:{c}"></i>' for c in ACCENTS.values())
    page = f"""<!doctype html><meta charset="utf-8"><style>
    body {{ margin:0; width:1200px; height:500px; display:flex; flex-direction:column;
      justify-content:center; padding-left:84px; box-sizing:border-box;
      background:url("{(ASSETS / "hero-base.png").as_uri()}") center/cover; font-family:{FONT}; }}
    h1 {{ margin:0; font-size:76px; font-weight:700; letter-spacing:-3px; color:{GRAPHITE["bright"]}; }}
    p {{ margin:14px 0 32px; font-size:18px; line-height:1.6; color:{GRAPHITE["dim"]}; }}
    i {{ display:inline-block; width:20px; height:20px; border-radius:50%; margin-right:12px; }}
    </style><h1>Accretion</h1><p>Graphite blacks, warm whites,<br>one peach accent.</p>
    <div>{dots}</div>"""
    screenshot(page, ASSETS / "hero.png", 1200, 500)


def main() -> None:
    names = sys.argv[1:] or ["hero", "palette", *SHOTS]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        home = Path(tmp)
        prepare_home(home)
        for name in names:
            if name == "hero":
                hero_image()
            elif name == "palette":
                palette_image()
            else:
                capture(name, home)


if __name__ == "__main__":
    main()
