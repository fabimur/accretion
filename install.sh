#!/usr/bin/env bash
# Copy Accretion into the config folders of the apps you name.
#
#   ./install.sh ghostty bat tmux    install some ports
#   ./install.sh all                 install every port listed below
#   ./install.sh obsidian <vault>    install into an Obsidian vault
#
# A different file already at the destination is kept as <file>.bak-<timestamp>.
# Your own config files are never edited: each port prints the line to add.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
themes="$repo/themes"
config="${XDG_CONFIG_HOME:-$HOME/.config}"
stamp="$(date +%Y%m%d-%H%M%S)"
all=(ghostty kitty tmux zsh bat btop eza micro zed)

usage() {
  sed -n '2,9s/^# \{0,1\}//p' "${BASH_SOURCE[0]}"
  echo "Ports: ${all[*]} obsidian"
}

put() { # put <source> <destination>
  if [[ "$1" -ef "$2" ]]; then
    echo "  linked  $2"
    return
  fi
  mkdir -p "$(dirname "$2")"
  if [[ -e "$2" ]] && ! cmp -s "$1" "$2"; then
    cp -p "$2" "$2.bak-$stamp"
    echo "  backup  $2.bak-$stamp"
  fi
  cp "$1" "$2"
  echo "  copied  $2"
}

next() { echo "  next    $1"; }

install_port() {
  echo "$1"
  case "$1" in
    ghostty)
      put "$themes/ghostty/accretion" "$config/ghostty/themes/accretion"
      next "add 'theme = accretion' to your Ghostty config"
      ;;
    kitty)
      put "$themes/kitty/accretion.conf" "$config/kitty/accretion.conf"
      next "add 'include accretion.conf' to kitty.conf"
      ;;
    tmux)
      put "$themes/tmux/accretion.conf" "$config/tmux/accretion.conf"
      next "add 'source-file $config/tmux/accretion.conf' before Catppuccin loads"
      ;;
    zsh)
      put "$themes/zsh/accretion.zsh" "$config/zsh/accretion.zsh"
      next "add 'source $config/zsh/accretion.zsh' at the end of ~/.zshrc"
      ;;
    bat)
      put "$themes/bat/Accretion.tmTheme" "$config/bat/themes/Accretion.tmTheme"
      if command -v bat >/dev/null; then bat cache --build >/dev/null; fi
      next "add '--theme=Accretion' to $config/bat/config"
      ;;
    btop)
      put "$themes/btop/accretion.theme" "$config/btop/themes/accretion.theme"
      next "pick 'accretion' in the btop options menu"
      ;;
    eza)
      put "$themes/eza/theme.yml" "$config/eza/theme.yml"
      next "add 'export EZA_CONFIG_DIR=\"$config/eza\"' to ~/.zshrc"
      ;;
    micro)
      put "$themes/micro/accretion.micro" "$config/micro/colorschemes/accretion.micro"
      next "in micro, press Ctrl-E and run 'set colorscheme accretion'"
      ;;
    zed)
      put "$themes/zed/accretion.json" "$config/zed/themes/accretion.json"
      next "pick 'Accretion' in Zed's theme selector"
      ;;
    *)
      echo "  unknown port" >&2
      usage >&2
      exit 1
      ;;
  esac
}

case "${1:-}" in
  "" | -h | --help)
    usage
    ;;
  all)
    for port in "${all[@]}"; do install_port "$port"; done
    ;;
  obsidian)
    vault="${2:?usage: ./install.sh obsidian <vault>}"
    [[ -d "$vault/.obsidian" ]] || {
      echo "not an Obsidian vault: $vault" >&2; exit 1
    }
    echo obsidian
    put "$themes/obsidian/manifest.json" "$vault/.obsidian/themes/Accretion/manifest.json"
    put "$themes/obsidian/theme.css" "$vault/.obsidian/themes/Accretion/theme.css"
    next "pick 'Accretion' in Settings > Appearance > Themes"
    ;;
  *)
    for port in "$@"; do install_port "$port"; done
    ;;
esac
