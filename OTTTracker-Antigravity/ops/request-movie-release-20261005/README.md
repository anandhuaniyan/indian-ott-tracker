# Request Movie production release

Latest scoped application release, superseding the Games/icon pins for API/frontend. Use release.ps1 -Phase Validate, -Phase Api or -Phase Frontend. RollbackFrontend then RollbackApi restores the immediate previous images. Never run an unrestricted dirty-worktree build or Compose up/down. Data/background/tunnel services are not deployment targets; no migration is required.

Exact image pins are in release.override.yml and rollback.override.yml. The helper uses the established canonical composition and preserves API credentials/settings in memory without printing them. It stops on unexpected image drift and checks all five data/background/tunnel identities. Production evidence and exact source scope: docs/request-movie-production-release-20261005.md. Preserved isolated source, image build contexts, validation and screenshots: tmp/request-movie-release-20261005/.
