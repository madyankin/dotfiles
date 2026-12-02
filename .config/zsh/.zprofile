# Login-shell init.
#
# Setting ZDOTDIR relocates every zsh startup file, so zsh stops reading
# ~/.zprofile. Tools write there without asking (OrbStack does), so source it
# rather than move its contents here and have them silently overwritten.

[[ -f "$HOME/.zprofile" ]] && source "$HOME/.zprofile"

# /etc/zprofile runs path_helper between ~/.zshenv and this file, and
# path_helper moves /usr/bin and /bin ahead of everything ~/.zshenv put first.
# `#!/usr/bin/env bash` then finds macOS bash 3.2 instead of Homebrew bash 5
# (mise tasks fail with `mapfile: command not found`). Rebuild PATH once more;
# `typeset -U path` in ~/.zshenv keeps the leftmost copy of each entry.
source "$HOME/.zshenv"
