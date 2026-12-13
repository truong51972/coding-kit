import importlib.machinery
import importlib.util
import os
import subprocess
import shutil
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader("gha", str(Path(__file__).resolve().parents[1] / "scripts/gha"))
spec = importlib.util.spec_from_loader(loader.name, loader)
gha = importlib.util.module_from_spec(spec)
loader.exec_module(gha)

class GhaTests(unittest.TestCase):
    def test_setup_is_credentials_only(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"XDG_CONFIG_HOME": d}), patch.object(gha.Path, "home", return_value=Path(d)), patch.object(gha, "PROFILE", "soren"):
            root = Path(d)
            instructions = root / "AGENTS.md"
            instructions.write_bytes(b"# Existing\nKeep me\n")
            key = root / "source.pem"
            key.write_bytes(b"mock private key")
            key.chmod(0o600)
            with patch.object(gha, "app_jwt", return_value="mock-jwt"), patch.object(gha, "api", side_effect=[
                {"id": 123456, "slug": "soren-the-coder", "name": "Soren the Coder"},
                {"id": 42, "login": "soren-the-coder[bot]", "type": "Bot"},
            ]):
                gha.setup(123456, str(key), None)
            cfg = gha.config()
            self.assertEqual(cfg["login"], "soren-the-coder[bot]")
            self.assertEqual(Path(cfg["key_path"]).read_bytes(), key.read_bytes())
            self.assertEqual(instructions.read_bytes(), b"# Existing\nKeep me\n")
            self.assertFalse((root / ".codex/AGENTS.md").exists())

    def test_setup_cli_requires_no_instruction_file(self):
        with patch.object(gha, "setup") as setup:
            self.assertEqual(gha.main(["setup", "soren", "--app-id", "123456", "--key", "/secure/key.pem"]), 0)
            setup.assert_called_once_with(123456, "/secure/key.pem", None)

    def test_profile_validation(self):
        self.assertEqual(gha.profile_name("soren"), "soren")
        for name in ("../x", ".", "a/b", "install", ""):
            with self.assertRaises(ValueError):
                gha.profile_name(name)

    def test_profile_isolation(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"XDG_CONFIG_HOME": d}):
            with patch.object(gha, "PROFILE", "soren"):
                self.assertEqual(gha.root(), Path(d) / "github-identity/soren")
            with patch.object(gha, "PROFILE", "other"):
                self.assertEqual(gha.root(), Path(d) / "github-identity/other")

    def test_bot_environment(self):
        with patch.dict(os.environ, {"GH_TOKEN": "human", "GITHUB_TOKEN": "human"}), patch.object(gha, "PROFILE", "soren"):
            env = gha.base_environment({"login": "bot[bot]", "email": "bot@example.com"})
            self.assertNotIn("GH_TOKEN", env)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertEqual(env["GIT_AUTHOR_NAME"], "bot[bot]")
            self.assertEqual(env["GIT_COMMITTER_EMAIL"], "bot@example.com")
            self.assertEqual(env["GHA_PROFILE"], "soren")

    def test_install_copy_and_collision(self):
        with tempfile.TemporaryDirectory() as d, patch.object(gha.Path, "home", return_value=Path(d)):
            gha.install()
            dest = Path(d) / ".local/bin/gha"
            self.assertEqual(dest.read_bytes(), gha.SCRIPT.read_bytes())
            self.assertTrue(os.access(dest, os.X_OK))
            gha.install()
            dest.write_text("unrelated")
            with self.assertRaises(ValueError):
                gha.install()
            self.assertEqual(dest.read_text(), "unrelated")

    @unittest.skipUnless(shutil.which("git"), "Git required")
    def test_worktree_ssh_rewrite_and_author(self):
        with tempfile.TemporaryDirectory() as d, patch.object(gha, "PROFILE", "soren"), patch.dict(os.environ, {"XDG_CONFIG_HOME": d, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}):
            git = shutil.which("git")
            subprocess.run([git, "init", "-q", d], check=True)
            subprocess.run([git, "-C", d, "remote", "add", "origin", "git@github.com:Owner/Repo.git"], check=True)
            env = gha.git_environment({"login": "bot[bot]", "email": "bot@example.com"}, git, ["-C", d, "push"], ".")
            self.assertEqual(gha.git_output(git, ["-C", d, "remote", "get-url", "origin"], ".", env), ["https://github.com/Owner/Repo.git"])
            self.assertIn("bot[bot] <bot@example.com>", gha.git_output(git, ["-C", d, "var", "GIT_AUTHOR_IDENT"], ".", env)[0])
            self.assertEqual(gha.git_output(git, ["-C", d, "remote", "get-url", "origin"], "."), ["git@github.com:Owner/Repo.git"])

    def test_repository_scope(self):
        self.assertEqual(gha.remote_repo("git@github.com:Owner/Repo.git"), "owner/repo")
        with self.assertRaises(ValueError):
            gha.remote_repo("https://evil.example/Owner/Repo")
        with self.assertRaises(ValueError):
            gha.gh_repo(["pr", "create", "-R", "a/b", "--repo=c/d"], ".", {})

if __name__ == "__main__":
    unittest.main()
