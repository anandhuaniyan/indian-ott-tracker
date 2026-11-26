# Icon-only production frontend release

This is the latest frontend composition, following the four-game release. Use `release.ps1 -Phase Validate`, `-Phase Deploy` or `-Phase Rollback` from this directory. The helper targets only frontend and checks the six non-frontend container IDs remain unchanged. It keeps existing API environment values in memory, never prints credentials, and does not run migrations, builds, pulls or dependency recreation.

Release image: `31ac9a73564b…`; immediate rollback: `a65889a3b228…`. Exact immutable hashes are in the overrides. Candidate inherits nginx, security headers and previous hashed assets from that live baseline. Do not replace this with an unrestricted dirty-worktree build or Compose up/down.

Evidence and complete deployment record: `docs/multiplayer-game-icons-20261005.md`. No production API/data/background changes were needed. Previous `ops/games-release-20261005` remains historical and its frontend phase would revert this icon update.
