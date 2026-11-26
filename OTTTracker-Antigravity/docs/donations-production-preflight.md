# Donation/PayNow production release — stopped during preflight

3 October 2026, Asia/Singapore. Deployment was authorized, but the owner instructed stopping on unexpected conditions. **DEPLOYED BY THIS TASK: NO.** No commit, push, image build/tag, service recreation, migration, database mutation or Cloudflare/DNS change was performed. A remote fetch and read-only inspection were performed; unrelated source changes were preserved.

## Unexpected conditions

The current branch is `codex/otttracker-production-domain`, local HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. Remote branch HEAD is `8490053b204e0ba032681bb5486429cab17640c7`; remote default HEAD is `7995c9e2d894054646877526ce6179f0dcad9bb7`. Local and remote branch histories diverge by 49 local-only and 45 remote-only commits. Their merge base is `84475835509291c959ea1d52583ebbba2d093e60`. The remote branch lacks substantial account/Support implementation present locally. No attempt was made to merge, reset, force-push or reconcile these histories.

Production also includes prior Games/CineGuess releases whose complete sources are not represented by local HEAD alone. Their documented procedure used isolated source archives and explicit allowlists; a whole-checkout build would risk including unrelated dirty work. The inspected procedure updates only API/frontend with Compose `--no-deps --no-build --wait`, preserving database, Redis, worker, scheduler and tunnel. It must not be replaced with an unreviewed broad `compose up --build` on this dirty checkout.

Read-only live browser checks unexpectedly show Donate already present in primary navigation and `/donate` rendering its heading, but no PayNow QR appears. `/donations/paynow-qr.png` returns 404. This is a partial existing donation deployment, not a deployment performed by this task. Its provenance was not inferred or repaired speculatively.

The expected `/api/v1/support/config`, `/api/v1/support/donations/me` and `/api/v1/admin/support/contributions` endpoints also return HTTP 404. These are missing routes, not successful authorization/privacy checks.

## Requested release report

- **Deployed:** NO; stopped before production mutation.
- **Production commit SHA:** no new production commit. Local HEAD above is a historical source anchor and is not proof of the complete currently deployed source. Exact running images are recorded below.
- **Files included in release:** none. Only this local preflight report was added. The verified donation candidate and QR remain in the existing dirty working tree.
- **Service health:** API, frontend, PostgreSQL, Redis, worker and Beat running/healthy; cloudflared running without a healthcheck. All inspected restart counts are zero. API's internal `/health` returned `{"status":"healthy"}`.
- **Live homepage:** HTTP 200, rendered without observed JavaScript page errors.
- **Live `/donate`:** HTTP 200 and actual donation-page heading present, rather than merely an SPA fallback. No QR displayed.
- **Donate navigation:** present in inspected desktop primary navigation. Mobile release verification was not completed after the stop.
- **PayNow asset:** HTTP 404 at the expected production path; verified local PNG was not altered or re-encoded.
- **Logged-out verification:** homepage and donation-page shell rendered; working PayNow functionality is not verified.
- **Logged-in verification:** not performed after the preflight stop; no real account credentials were requested or changed.
- **Admin Donations verification:** not performed while authenticated; no records were created/edited/deleted.
- **Authorization/privacy:** prior local tests remain the candidate's evidence. Production authenticated isolation/normal-user denial were not claimed as verified by this task. No decoded payment payload was exposed.
- **Mobile verification:** pending; earlier candidate-local seven-width checks remain valid local evidence.
- **Unrelated feature smoke tests:** not repeated after the preflight stop. Their production services were not modified. No assertion of a complete post-deployment smoke pass is made.
- **Warnings/errors:** diverged Git histories and unexpected partial live Donation UI with missing QR asset. Existing homepage and donation-shell browser checks produced no JavaScript page errors.
- **Rollback:** none required because nothing was deployed. The running image IDs below are the exact application rollback baseline for any later separately reviewed release; no database restore/downgrade is appropriate for this no-migration change.
- **FINAL PRODUCTION STATUS:** **NEEDS ATTENTION for Donation/PayNow readiness; current infrastructure is HEALTHY.**

## Exact running application images at inspection

- API: `sha256:632a658e34e1c41526a90fad92779d429c236f73f65e4046a7adfd217375e611`, container `ebcd9c1aeeb4349190f8dcacb8c1b95651136484552e34fafe1ac83fcfb54b15`.
- Frontend: `sha256:52e80c49c60c601df54fa5aa3c0214de0d3d2def71d51ac250a3ea55dc219b70`, container `17ea4c997edb3afb7aefb079785b904bb72fa4f8d175e942498b07e38703fa7b`.

A retry needs a confirmed source baseline matching these running application releases, followed by a reviewed donation-only snapshot/diff. Do not resolve the remote divergence by folding unrelated changes into this release or overwriting existing work. The owner's banking-app recipient confirmation is accepted; the QR needs no further modification.
