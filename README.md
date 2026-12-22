<div align="center">

<img src="assets/hero.png" alt="Accretion: a black hole with a peach and coral accretion disk, next to the theme name" width="100%">

**A dark theme for terminals, editors and the browser.**<br>
Blacks that melt into the void, warm whites like the core of the disk, and one peach accent.

[Install](#install) · [Ghostty](#ghostty) · [Ports](#ports) · [Previews](#previews) · [Palette](#palette)

</div>

<img src="assets/terminal.png" alt="A file listing and the 16 terminal colors in a slightly transparent window over a black hole wallpaper" width="100%">

## The idea

- **Peach means "you are here".** The cursor, the focused pane and the active tab use it, and little else does.
- **Pastels are for content.** Syntax, file types, tags and meters.
- **Neutral graphite surfaces.** Twelve steps from `#0A0A0B` to `#F3EEE7`, so panels separate without heavy borders.
- **Slightly see-through.** The terminal background is `#0F0F10` at 95% opacity.

## Install

```sh
git clone https://github.com/FabiMur/accretion.git
cd accretion
./install.sh ghostty bat tmux   # only the ones you want
./install.sh all                # or every terminal and editor port
```

The script copies theme files into `~/.config` and prints the line that turns each one on. It never edits your own config, and it backs up any different file it would replace.

## Ghostty

The theme file sets the palette, the background color **and** the transparency, so one line is enough:

```ini
# ~/.config/ghostty/config.ghostty
theme = accretion
```

These are the two settings behind the look:

```ini
background = #0F0F10
background-opacity = 0.95
```

Your own config wins over the theme. For a solid window, add `background-opacity = 1`. On macOS, quit and reopen Ghostty after changing the opacity; Ghostty also turns transparency off in native fullscreen.

[`config.example`](themes/ghostty/config.example) has the rest of the setup: font, hidden titlebar and bar cursor. There is also an optional [shader](themes/ghostty/shaders/rounded-corners.glsl) that rounds the corners of the quick terminal.

## Ports

| App | File | Turn it on |
|---|---|---|
| [Ghostty](https://ghostty.org) | [`accretion`](themes/ghostty/accretion) | `theme = accretion` |
| [kitty](https://sw.kovidgoyal.net/kitty/) | [`accretion.conf`](themes/kitty/accretion.conf) | `include accretion.conf` (also sets 95% opacity) |
| [tmux](https://github.com/tmux/tmux) | [`accretion.conf`](themes/tmux/accretion.conf) | Source it before [Catppuccin for tmux](https://github.com/catppuccin/tmux); see the [example](themes/tmux/tmux.conf.example) |
| zsh and [fzf](https://github.com/junegunn/fzf) | [`accretion.zsh`](themes/zsh/accretion.zsh) | Source it at the end of `~/.zshrc` |
| [bat](https://github.com/sharkdp/bat) | [`Accretion.tmTheme`](themes/bat/Accretion.tmTheme) | `--theme=Accretion` |
| [btop](https://github.com/aristocratos/btop) | [`accretion.theme`](themes/btop/accretion.theme) | Options menu; turn off "theme background" to keep the transparency |
| [eza](https://github.com/eza-community/eza) | [`theme.yml`](themes/eza/theme.yml) | `export EZA_CONFIG_DIR="$HOME/.config/eza"` |
| [micro](https://micro-editor.github.io) | [`accretion.micro`](themes/micro/accretion.micro) | `set colorscheme accretion` |
| [Zed](https://zed.dev) | [`accretion.json`](themes/zed/accretion.json) | Theme selector |
| [Obsidian](https://obsidian.md) | [`theme.css`](themes/obsidian/theme.css) | `./install.sh obsidian <vault>`, then Settings > Appearance |
| Chrome | [`chrome/`](themes/chrome) | `chrome://extensions` > Developer mode > Load unpacked |
| LeetCode (Chrome extension) | [`leetcode/`](themes/leetcode) | Same as Chrome; works in LeetCode's dark mode |

## Previews

### Code

| Python | Rust |
|---|---|
| <img src="assets/python.png" alt="Python code in Accretion"> | <img src="assets/rust.png" alt="Rust code in Accretion"> |
| **TypeScript** | **Diff** |
| <img src="assets/typescript.png" alt="TypeScript code in Accretion"> | <img src="assets/diff.png" alt="A diff in Accretion"> |

The files shown are in [`examples/`](examples). To see the colors of your own terminal:

```sh
./examples/ansi.sh          # the 16 ANSI colors
node examples/palette.ts    # the accents and their roles (Node 24 or later)
```

### tmux

<img src="assets/tmux.png" alt="tmux with two panes and a transparent status bar with rounded tabs" width="100%">

### btop

<img src="assets/btop.png" alt="btop with pastel gradients" width="100%">

### micro

<img src="assets/micro.png" alt="Python code in the micro editor" width="100%">

## Palette

<img src="assets/palette.png" alt="The accent and graphite colors with their hex values" width="100%">

| Accent | Hex | Used for |
|---|---|---|
| peach | `#F6BF72` | UI accent: cursor, focus, active item |
| coral | `#EF796E` | Errors, deletions |
| yellow | `#F3DC8A` | Types, warnings, changes |
| green | `#A8DE9C` | Strings, additions |
| teal | `#90D9CD` | Operators, escapes, links to files |
| blue | `#9CC0F0` | Functions, directories |
| lavender | `#BBA7F2` | Numbers, constants |
| pink | `#F3A8C0` | Keywords, tags |

| Graphite | Hex | Used for |
|---|---|---|
| void | `#0A0A0B` | Window chrome, status bars |
| background | `#0F0F10` | Terminal background |
| editor | `#121212` | Editor background, text on accents |
| panel | `#19191A` | Sidebars, active line |
| surface | `#222122` | Cards, inputs, popups |
| border | `#2D2C2D` | Borders, ANSI black |
| selection | `#3A393B` | Selection, strong borders |
| faint | `#555357` | Line numbers, disabled text |
| muted | `#86848A` | Comments |
| dim | `#A8A5AA` | Punctuation, secondary text |
| foreground | `#DBD7D2` | Text |
| bright | `#F3EEE7` | Headings, active text |

<details>
<summary>The 16 ANSI colors</summary>

| Color | Normal | Bright |
|---|---|---|
| black | `#2D2C2D` | `#5E5C62` |
| red | `#EF796E` | `#F59D94` |
| green | `#A8DE9C` | `#C7EFBD` |
| yellow | `#F3DC8A` | `#F9EAB4` |
| blue | `#9CC0F0` | `#C0D9F8` |
| magenta | `#F3A8C0` | `#F8C8D7` |
| cyan | `#90D9CD` | `#B8EBE2` |
| white | `#DBD7D2` | `#F3EEE7` |

</details>

Everything is also in [`palette.json`](palette.json), ready for new ports.

## Wallpaper

[`assets/wallpaper.png`](assets/wallpaper.png) is a 3840×2160 black hole in the theme's colors. [`render_blackhole.py`](scripts/render_blackhole.py) draws it by tracing light around a Schwarzschild black hole, which is why the far side of the disk bends over the top.

## Development

```sh
python3 scripts/check_palette.py     # every color in the ports must be in palette.json
python3 scripts/render_previews.py   # redraw the images above from the real tools
uv run scripts/render_blackhole.py   # redraw the wallpaper and the banner art
```

The previews are real output from each tool, captured through tmux and drawn with headless Chrome. They are not Ghostty screenshots, so small details such as font rendering can differ.

## License

[MIT](LICENSE)
