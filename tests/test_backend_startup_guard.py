"""Offline launch contract tests; no application fixture or external provider."""
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("backend_entrypoint", ROOT / "scripts/backend_entrypoint.py")
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)


class StartupGuardTests(unittest.TestCase):
    def test_actual_graph_has_expected_head(self):
        self.assertEqual(entry.expected_heads(), ("s01a2026series",))

    def test_matching_schema_admitted_to_application_only(self):
        with patch.object(entry, "installed_heads", return_value=("s01a2026series",)):
            self.assertEqual(entry.verify_schema("unused"), ("s01a2026series",))

    def test_c13_c14_c15_empty_unknown_and_multiple_refused(self):
        for heads in [(), ("c13a2026dream",), ("c14a2026auth",), ("c15a2026auth",),
                      ("unknown",), ("s01a2026series", "extra")]:
            with self.subTest(heads=heads), patch.object(entry, "installed_heads", return_value=heads):
                with self.assertRaisesRegex(entry.StartupBlocked, "schema_revision_mismatch"):
                    entry.verify_schema("unused")

    def test_no_database_url_or_non_postgresql_fails_without_connecting(self):
        for value in [None, "", "sqlite://"]:
            with self.subTest(value=value), self.assertRaises(entry.StartupBlocked):
                entry.installed_heads(value)

    def test_preflight_failure_never_executes_server_and_redacts_error(self):
        output = io.StringIO()
        with patch.object(entry, "verify_schema", side_effect=RuntimeError("SECRET_CONNECTION_VALUE")), \
             patch.object(entry.os, "execv") as execute, contextlib.redirect_stderr(output):
            self.assertEqual(entry.main(), 78)
        execute.assert_not_called()
        self.assertNotIn("SECRET_CONNECTION_VALUE", output.getvalue())
        self.assertIn("schema_preflight_unavailable", output.getvalue())

    def test_schema_mismatch_has_safe_reason_and_no_retry(self):
        output = io.StringIO()
        with patch.object(entry, "verify_schema", side_effect=entry.StartupBlocked("schema_revision_mismatch")) as verify, \
             patch.object(entry.os, "execv") as execute, contextlib.redirect_stderr(output):
            self.assertEqual(entry.main(), 78)
        verify.assert_called_once()
        execute.assert_not_called()
        self.assertIn("schema_revision_mismatch", output.getvalue())

    def test_success_executes_same_uvicorn_contract_without_shell_or_migration(self):
        with patch.object(entry, "verify_schema"), patch.object(entry.os, "execv") as execute:
            self.assertEqual(entry.main(), 0)
        executable, args = execute.call_args.args
        self.assertEqual(executable, entry.sys.executable)
        self.assertEqual(args[1:4], ["-m", "uvicorn", "app.main:app"])
        self.assertNotIn("alembic", args)
        self.assertNotIn("sh", args)

    def test_default_image_cmd_uses_guard(self):
        source = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn('CMD ["python", "scripts/backend_entrypoint.py"]', source)
        self.assertNotIn("alembic upgrade head", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
