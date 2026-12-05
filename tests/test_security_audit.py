"""Tests for repository secret scanning without real credentials."""

from __future__ import annotations

import unittest
from pathlib import Path

from scripts.security_audit import _is_sensitive_path, scan_text

ROOT = Path(__file__).resolve().parents[1]


class SecurityAuditTests(unittest.TestCase):
    """Test secret patterns using synthetic, non-functional values."""

    def test_synthetic_github_token_is_detected(self) -> None:
        synthetic_token = "gh" + "p_" + ("X" * 24)
        self.assertIn("github-token", scan_text(synthetic_token))

    def test_synthetic_aws_access_key_is_detected(self) -> None:
        synthetic_key = "AKIA" + ("A" * 16)
        self.assertIn("aws-access-key", scan_text(synthetic_key))

    def test_private_key_marker_is_detected(self) -> None:
        marker = "-" * 5 + "BEGIN " + "PRIVATE KEY" + "-" * 5
        self.assertIn("private-key", scan_text(marker))

    def test_known_api_key_assignment_is_detected(self) -> None:
        assignment = "OPENAI_API_KEY=" + ("X" * 32)
        self.assertIn("known-api-key-assignment", scan_text(assignment))

    def test_generic_credential_assignment_is_detected(self) -> None:
        assignment = "password=" + '"' + ("S" * 24) + '"'
        self.assertIn("generic-credential-assignment", scan_text(assignment))

    def test_bearer_token_is_detected(self) -> None:
        header = "Bearer " + ("T" * 32)
        self.assertIn("bearer-token", scan_text(header))

    def test_credentialed_database_url_is_detected(self) -> None:
        database_url = "postgresql://user:" + ("P" * 20) + "@localhost/db"
        self.assertIn("credentialed-database-url", scan_text(database_url))

    def test_ordinary_resume_contact_is_not_a_secret(self) -> None:
        self.assertEqual(scan_text("Contact: public@example.com"), [])

    def test_secret_file_paths_are_rejected(self) -> None:
        self.assertTrue(_is_sensitive_path(Path(".env")))
        self.assertTrue(_is_sensitive_path(Path("backups/archive.sql")))
        self.assertTrue(_is_sensitive_path(Path("keys/signing.pem")))
        self.assertTrue(_is_sensitive_path(Path("chatgpt-export.zip")))
        self.assertTrue(_is_sensitive_path(Path("conversation-export.txt")))
        self.assertTrue(_is_sensitive_path(Path(".ssh/id_ed25519")))
        self.assertTrue(_is_sensitive_path(Path(".aws/credentials")))
        self.assertTrue(_is_sensitive_path(Path(".docker/config.json")))
        self.assertTrue(_is_sensitive_path(Path(".netrc")))
        self.assertTrue(_is_sensitive_path(Path(".pypirc")))

    def test_env_example_template_is_allowed(self) -> None:
        self.assertFalse(_is_sensitive_path(Path(".env.example")))

    def test_conversation_export_filename_is_rejected(self) -> None:
        self.assertTrue(_is_sensitive_path(Path("chatgpt-export.json")))
        self.assertFalse(_is_sensitive_path(Path("site-config.json")))

    def test_github_fine_grained_token_is_detected(self) -> None:
        token = "github" + "_pat_" + ("X" * 24)
        self.assertIn("github-fine-grained-token", scan_text(token))

    def test_gitlab_token_is_detected(self) -> None:
        token = "glpat" + "-" + ("X" * 24)
        self.assertIn("gitlab-token", scan_text(token))

    def test_npm_token_is_detected(self) -> None:
        token = "npm" + "_" + ("X" * 36)
        self.assertIn("npm-token", scan_text(token))

    def test_stripe_secret_key_is_detected(self) -> None:
        token = "sk" + "_live_" + ("X" * 24)
        self.assertIn("stripe-secret-key", scan_text(token))

    def test_unquoted_credential_assignment_is_detected(self) -> None:
        assignment = "password=" + ("P" * 24)
        self.assertIn("generic-credential-assignment", scan_text(assignment))

    def test_encrypted_private_key_marker_is_detected(self) -> None:
        marker = "-" * 5 + "BEGIN " + "ENCRYPTED " + "PRIVATE KEY" + "-" * 5
        self.assertIn("private-key", scan_text(marker))


if __name__ == "__main__":
    unittest.main()
