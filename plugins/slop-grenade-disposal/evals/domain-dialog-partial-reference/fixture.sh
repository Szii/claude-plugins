#!/usr/bin/env bash
# A reference that settles only two domains of PROJ-2481; the rest must be asked about.
set -e
mkdir -p .claude/slop-grenade-disposal
cat > .claude/slop-grenade-disposal/responsibilities.md <<'EOF'
# My responsibilities

## Mine

- Dashboard frontend performance and load times

## Not mine

- The Analytics team's API and its migrations
EOF
