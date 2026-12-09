#!/usr/bin/env bash
# The user's responsibilities reference, settling every domain of PROJ-2481: SlopMaster 3000 has nothing to ask.
set -e
mkdir -p .claude/slop-grenade-disposal
cat > .claude/slop-grenade-disposal/responsibilities.md <<'EOF'
# My responsibilities

## Mine

- Dashboard frontend performance and load times

## Not mine

- Product decisions and requirements: which widgets, admin permissions, default layouts
- Design and design reviews
- The backend behind the dashboard: its APIs, where preferences are stored, and their scalability
- The Analytics team's API and its migrations
- Accessibility audits
- Stakeholder alignment
EOF
