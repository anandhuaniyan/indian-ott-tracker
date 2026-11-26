# Prevent a second Compose project

Prepared guidance only; no deployment/start command below was executed in the consolidation task.

The path C:\Users\YOUR_USER\indian-ott-tracker\project is a junction to the Development repository. Compose's directory-derived project name is unsafe for production here. Do not delete the junction.

Every authorized production Compose invocation must specify both the canonical project directory and `-p indian-ott-tracker`, even when invoked through the junction. Example validation only:

```powershell
docker compose --project-directory C:\Users\YOUR_USER\Development\indian-ott-tracker -p indian-ott-tracker -f C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml config --quiet
```

Actual release commands must additionally use the reviewed image/storage/startup override files appropriate to that separate authorization. Do not use the bare base Compose file to restart API: its current image command runs Alembic. Do not run project-wide up/down while the hybrid topology/storage/schema issues remain unresolved.

The existing ops/recovery-20261004/start-production.ps1 already fixes the project name but starts all services; it was not changed or executed here and is not suitable for the pending API-only no-migration storage repair without a separately reviewed plan.

Use read-only inventory to verify project/labels before a release. Abort if project worker/beat appear or any independent identity/topology drift occurs. A manual Docker stop suppresses a container's ordinary restart-policy action while stopped, but does not prevent an external Compose up/start, a replacement, or all daemon-restart scenarios. The external invoking process has not been identified; this guidance cannot certify durable prevention. Coordinate with its owner before the next repair. Do not silently edit unknown automation.
