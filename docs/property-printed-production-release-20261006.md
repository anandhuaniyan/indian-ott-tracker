# Printed Property Empire release — 6 October 2026

Deployed at 01:04:06 Singapore time. This freezes the preceding printed-board implementation before the new mobile task; mobile improvements are not part of this release.

- Frontend image: `sha256:b2f4fe9755840574964e956bebab8e426a9be7888af2e751c1b609349d137674`.
- Frontend container: `9d0ffcec184bac08b2a9d9271beb81df7a38974603076f61c24f07397226bd6f`, healthy.
- Entry: `index-DPu6EPtm.js`.
- Rollback: `sha256:49f22af874bc7a033d656af4d22e1bd963197387b5c82b0c2baaf60e0c8ab20d` retained.
- API remains `sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275`; API, database, Redis, worker, beat and tunnel identities unchanged.
- Reproduced the current classic source baseline: all 49 files byte-identical to the running image. Copied only `PropertyEmpire.jsx`, `PrintedBoard.jsx`, `PrintedBoard.test.jsx`, and `printed-board.css` into a new isolated release stage.
- Isolated release: 547 tests / 43 files pass; production build passes. All 50 generated/static release files match deployment; all 190 previous files other than `index.html` are preserved byte-for-byte.
- Candidate nginx syntax passes. Public HTTPS route returns 200 with the new entry. Existing production room Q9MK8N reconnected read-only and renders the printed board. No game action or score submitted, no notification, migration, database reset, authentication change, commit, or push.
- Proof: `tmp/property-printed-release-20261006/production.png`. Source/build retained under that release directory.

Use the scoped `ops/property-printed-release-20261006/release.ps1` for validation or an explicitly authorized frontend rollback, not the malformed general deploy script or historical release helpers. The known phone-width issue is intentionally left for the separately requested local mobile work.
