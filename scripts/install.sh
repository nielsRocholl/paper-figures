#!/usr/bin/env bash
# Make the paper-figures skill available in every project of a machine.
#   install.sh                  this machine: link this copy into ~/.claude/skills
#   install.sh host [host...]   SSH hosts: copy it (fonts included) into ~/.claude/skills; rerun to update
set -euo pipefail
skill="$(cd "$(dirname "$0")/.." && pwd -P)"
rel=".claude/skills/paper-figures"

if [ $# -eq 0 ]; then
  dest="$HOME/$rel"
  if [ -e "$dest" ]; then
    [ "$(cd "$dest" && pwd -P)" = "$skill" ] && { echo "already installed: $dest"; exit 0; }
    echo "error: $dest exists and is a different copy. Fix: move it away, then rerun." >&2; exit 1
  fi
  mkdir -p "$(dirname "$dest")" && ln -sfn "$skill" "$dest"
  echo "linked $dest -> $skill"
  exit 0
fi

failed=0
for host in "$@"; do
  # Files are overwritten, never deleted. A symlinked install (a git clone) is left alone.
  if COPYFILE_DISABLE=1 tar --no-xattrs -C "$skill" --exclude=__pycache__ --exclude='*_proof.png' -czf - . | ssh "$host" "
      set -e
      d=\"\$HOME/$rel\"
      if [ -L \"\$d\" ]; then echo \"\$d is a link to a clone; update it with git pull\" >&2; exit 1; fi
      mkdir -p \"\$d\" && tar -C \"\$d\" -xzf -
      python3 -c 'import matplotlib, numpy' 2>/dev/null || echo 'note: no matplotlib/numpy for python3; use: uv run --no-project --with matplotlib --with numpy python' >&2
      echo \"installed in \$d\""; then
    echo "$host: ok"
  else
    echo "$host: FAILED. Fix: check that 'ssh $host' works (machine or container running, VPN on), then rerun." >&2
    failed=1
  fi
done
exit $failed
