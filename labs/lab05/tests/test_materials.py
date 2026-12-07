"""TODO-safe preflight: run in the provided course Docker container."""

import json
from pathlib import Path
import shutil
import stat
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from labs.lab05.common import (LEGACY_KEY_PREFERENCES, ROOT, configure_home,
                              load_workspace, run_gpg, status_records)
from labs.lab05.student import load_implementation


class MaterialsTests(unittest.TestCase):
    def test_required_tools(self):
        for command in ("gpg", "gpgconf", "gpg-agent", "openssl", "make"):
            self.assertIsNotNone(shutil.which(command), command)

    def test_gnupg_has_rsa_and_aes(self):
        # --version does not use a keyring or perform an experiment.
        result = subprocess.run(["gpg", "--version"], capture_output=True, check=True)
        self.assertIn(b"RSA", result.stdout)
        self.assertIn(b"AES256", result.stdout)

    def test_public_files_and_entrypoints(self):
        for relative in ("README.md", "REPORT_TEMPLATE.md", "setup.py", "check.py", "actor.py",
                         "student.py", "tests/support.py", "data/message.txt", "data/notice.txt"):
            self.assertTrue((ROOT / relative).is_file(), relative)
        exercises = load_implementation()
        for name in ("create_identity", "export_public_key", "import_key", "primary_fingerprints",
                     "encrypt_file", "decrypt_file", "extract_session_key", "decrypt_with_session_key",
                     "sign_detached", "verified_signer", "verify_pinned", "sign_encrypt",
                     "decrypt_verify", "certify_key", "set_ownertrust", "key_validity",
                     "apply_revocation", "export_secret_key", "recipient_matches"):
            self.assertTrue(callable(getattr(exercises, name)))

    def test_eight_part_directories_and_local_checkers(self):
        files = {
            1: "keys.py", 2: "encryption.py", 3: "recipients.py", 4: "signatures.py",
            5: "messages.py", 6: "substitution.py", 7: "trust.py", 8: "revocation.py",
        }
        self.assertEqual(sorted(path.name for path in ROOT.glob("part[0-9][0-9]")
                                if path.is_dir()), [f"part{number:02d}" for number in files])
        for number, filename in files.items():
            part = ROOT / f"part{number:02d}"
            for relative in ("README.md", f"starter/{filename}", "tests/check.py"):
                self.assertTrue((part / relative).is_file(), str(part / relative))
            english = ROOT.parents[1] / "en/labs/lab05" / part.name / "README.md"
            self.assertTrue(english.is_file(), str(english))

    def test_status_transport_ignores_diagnostics(self):
        recorded = status_records(b"gpg: diagnostic\n[GNUPG:] NEWSIG\n"
                                  b"[GNUPG:] EXAMPLE one two\n")
        self.assertEqual(recorded, [("NEWSIG", []), ("EXAMPLE", ["one", "two"])])

    def test_private_passphrase_transport_keeps_stdin_available(self):
        with TemporaryDirectory(prefix="lab05-home-") as directory:
            home = configure_home(Path(directory) / "actor", "runtime-test-value")
            secret = home / ".lab05-passphrase"
            self.assertEqual(stat.S_IMODE(home.stat().st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(secret.stat().st_mode), 0o600)
            process = subprocess.CompletedProcess(["gpg"], 0, b"", b"")
            with patch("labs.lab05.common.subprocess.run", return_value=process) as execute:
                run_gpg(home, ["--import-ownertrust"], input_data=b"test-input\n")
            command = execute.call_args.args[0]
            self.assertNotIn("runtime-test-value", command)
            self.assertEqual(command[command.index("--passphrase-file") + 1], str(secret))
            self.assertEqual(command[command.index("--trust-model") + 1], "pgp")
            for option, expected in (("--completes-needed", "1"),
                                     ("--marginals-needed", "3"),
                                     ("--max-cert-depth", "5")):
                self.assertEqual(command[command.index(option) + 1], expected)
            self.assertIn("--rfc4880", command)
            self.assertEqual(command[command.index("--default-preference-list") + 1],
                             LEGACY_KEY_PREFERENCES)
            self.assertEqual(execute.call_args.kwargs["input"], b"test-input\n")

    def test_stale_manifest_cannot_silently_create_replacement_keyrings(self):
        with TemporaryDirectory(prefix="lab05-stale-") as directory:
            workspace = Path(directory)
            manifest = {"schema_version": 2, "actors": {
                "alice": {"home": str(workspace / "missing-private-home")},
            }}
            (workspace / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaisesRegex(RuntimeError, "new --output"):
                load_workspace(workspace)
            self.assertFalse((workspace / "missing-private-home").exists())


if __name__ == "__main__":
    unittest.main()
