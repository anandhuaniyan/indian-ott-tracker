# Backup restore verification: read-only forensic findings

Archive: `ops/instagram-oauth-controlled-release-20261013/backups/20261013T054955359Z-1dc601ff/current-c12.dump`.

## Requested findings

ROOT_CAUSE: **The exact triggering failure cannot be recovered from the retained evidence.** A confirmed verifier defect discarded the assertion identity, expected/actual values and successful check results before deleting the disposable database. This prevents distinguishing a schema mismatch from a count/revision/ACL/isolation assertion after the fact. Independent local inspection found no archive checksum, compression, truncation, TOC or critical-count defect. A schema-format false positive remains possible, not confirmed.

FAILED_ASSERTION: **Not recorded; exact assertion unresolved.** The stop record places the failure in the verification block of `verify-authorized-backup.cjs`, after the full restore command. Candidate checks are the revision/count comparisons on line 40, schema/archive hash comparisons on line 41, or subsequent ACL/isolation checks. No evidence permits selecting one as the exact failure. In particular, the assertion `assert.equal(schema, original.schemaHash, 'Restored schema differs from preserved source')` is a candidate, not a proven trigger.

EXPECTED: For that schema assertion, `2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420`, from `production-before.json.schemaHash`. Revision expectation is `c12a2026merge`; table-count expectations are the 83 counts decoded from the archive. Eight critical source counts were additionally compared to the original source baseline. The source schema hash and those eight counts were unchanged in the original, pre-verification and post-verification records.

ACTUAL: The restored schema hash, restored revision result and restored-count map were **not persisted**. They are unavailable now that the disposable environment was removed. The archive itself contains revision `c12a2026merge`, and the source schema hash after the attempt still equals the expected value. These are separate observations, not substitutes for the missing restored values.

BACKUP_SHA256_MATCH: **YES.** Independently recomputed hash equals the recorded checksum and requested hash: `a6abd06f1e8af385cd53eccd7e58043e99005df27a870ae0c66ab403f9e1fbff`. Archive size is 152,735,341 bytes.

ARCHIVE_INTEGRITY: **PASS for independent format, TOC and payload checks; full restore certification remains UNVERIFIED.** All 958 TOC entries parsed, dependency references resolve, all 83 table-data block IDs match, every compressed stream decodes with valid zlib checksums/termination, every COPY payload terminates correctly, and all archive bytes are accounted for. The archive's eight critical counts exactly match the recorded source baseline. No corruption or truncation was found. This does not certify the missing restored database results.

RESTORE_COMMAND_ERRORS: **No detected fatal restore error; command exit was zero.** The verifier invoked `pg_restore --exit-on-error --no-owner --no-acl` and advanced into verification only after the synchronous command returned successfully. The failure record reports no timeout, no OOM, and a clean container exit. Successful-command stderr was discarded, so warnings cannot be reconstructed or claimed absent. The earlier first attempt stopped during its broader restore stage, also without sufficient diagnostics; its precise subprocess failure cannot be recovered either.

VERIFIER_DEFECT_CONFIRMED: **YES for failure-evidence loss and incomplete snapshot-count provenance. NO confirmation that the schema/count expectation caused this particular stop.** A raw schema-text hash can be sensitive to dump formatting/order/version headers. The present normalizer removes restrict markers and converts CRLF only. Version metadata is not normalized, but both the archive/server and the exact restore image report PostgreSQL 16.14; a version mismatch is not evidenced here. Removing or replacing expected hashes would be unjustified.

MINIMAL_CORRECTION: Add a named check ID and persist sanitized expected/actual hashes, revision and numeric count maps before each assertion. Record successful checks too, and preserve sanitized exit/warning classifications. Retain the current fail-closed comparisons initially. If a later authorized run proves that schema differences are solely nonsemantic formatting, review an object-level schema comparison or narrowly specified normalization supported by the saved diff; do not broadly strip SQL or ignore a mismatch to force PASS. Save the same-snapshot count metadata before any future export. No existing verifier, release guard or manifest was changed in this investigation.

NEW_EXPORT_REQUIRED: **NO evidence currently requires a new export.** The existing readable archive is suitable for another independently instrumented isolated validation. A new export should not be used to conceal missing failure diagnostics.

SAFE_TO_RETRY_ISOLATED_VERIFICATION: **Conditionally YES**, after reviewing the diagnostic-only correction and separately authorizing a new disposable restore. The retry must use the immutable checksum-matching archive, verified ACLs, no network/ports/production mounts, temporary storage and the unchanged revision/data/schema/isolation guards. **No retry is authorized or performed by this investigation.**

PRODUCTION_UNCHANGED: **YES for all 22 original containers and OTTTracker production.** Current read-only inspection matches their IDs, images, start times, restart counts, environment/configuration and host/mount/network fingerprints; production remains c12a2026merge. Four unrelated Sequence Finder QA containers are additionally present on separate QA networks; they were not created, modified or removed by this investigation. Existing release guard/manifest artifact hashes remain unchanged. No new export, restore, container, migration, environment edit, deployment, OAuth or publishing occurred.

## Independent archive inspection

The local Python inspector reads the custom archive directly, following PostgreSQL 16's archive structure. It starts no container and makes no database connection. It validates format 1.15.0, four-byte integers, eight-byte offsets and zlib compression. The archive was streamed during export, so unset TOC data offsets are valid; data blocks were checked sequentially rather than incorrectly requiring seek offsets.

Archive inventory: 83 tables/data entries, 69 sequences, 69 sequence-ownership entries, 69 defaults, 69 sequence-set entries, 118 constraints, 311 indexes, 80 foreign-key constraints and the remaining encoding/search-path/database/extension/comment/type metadata. These total 958 TOC entries. All 83 payloads and 152,192,458 compressed payload bytes were decoded locally. Row contents, object owners and SQL bodies were not printed or copied to the report.

The source baseline counts are movies 47,447; users 10; game scores 9; multiplayer matches 21; support contributions 5; movie requests 34; OAuth tokens 0; Instagram posts 3. They match archive-derived counts and all retained before/after source snapshots. The verifier did **not** compare all 83 restored counts to later production counts: it compared them to archive-derived counts. Its eight critical baseline comparisons use a pre-export source capture, not same-snapshot metadata; concurrent writes could make that check overly strict generally, but no count drift occurred in this attempt. The original snapshot's complete count map was lost, which must be disclosed rather than reconstructed from later production data.

## PostgreSQL behavior review

`--exit-on-error` stops on SQL restore errors, and `--no-owner` assigns created objects to the restoring connection user. Both are documented in the [PostgreSQL 16 pg_restore manual](https://www.postgresql.org/docs/16/app-pgrestore.html). This deliberate owner remapping should not be confused with corruption.

Ownership-comment differences were investigated as a hypothesis and are **not a confirmed explanation**: PostgreSQL 16 masks the owner field in generated TOC comments when no-owner mode is selected. Its generated SQL also includes server/client version comments. These behaviors are visible in the [PostgreSQL archive writer source](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/bin/pg_dump/pg_backup_archiver.c). Three synthetic normalizer tests confirmed restrict-marker removal, sensitivity to version comments, and matching masked owner comments. No real restored-schema text remains to compare object definitions or formatting.

## Evidence and limits

- Existing sanitized stop report and `verification-stopped-20261013T055854530Z.json`: failure stage only; actual assertion results were omitted.
- Existing original/pre/post production snapshots: expected schema hash, revision and eight source counts.
- New ignored private `archive-investigation-20261013.json`: all 83 archive-derived counts, structural/payload checks and sanitized metadata. It explicitly keeps `archiveVerifiedForRelease: false`.
- Local `inspect-backup-archive.py`: independent read-only inspection implementation; archive not altered.

The final backup remains **UNVERIFIED**. Its 30-day retention clock has not started; archive/checksum/evidence remain preserved with no deletion scheduled. Further certainty about the failed restored value requires the separately authorized instrumented validation described above. The report does not invent an actual schema hash or mark a hypothesized cause confirmed.
