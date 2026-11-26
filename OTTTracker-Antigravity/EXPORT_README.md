# Portable source export

Includes local uncommitted work. No Git history or production runtime data.

Use the project README and dependency manifests for setup. Copy .env.example to .env and supply new local credentials. Review Docker port bindings and use isolated development databases. No migrations or services were run during export.

The personal PayNow QR is replaced with a neutral placeholder: set PAYNOW_QR_URL= in your local environment until you supply your own QR. Sanitized files are listed in EXPORT_REPORT.json. Production diagnostics, databases, uploads, environments, caches and backups are excluded.
