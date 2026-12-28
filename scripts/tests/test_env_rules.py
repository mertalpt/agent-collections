"""Tests for the env-rules skill's shell code.

The `env-rules` instruction reads the file and the `env-rules` skill writes
it, each with its own copy of the snippet that locates it.
"""

import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
READER = os.path.join(ROOT, ".apm", "instructions", "env-rules.instructions.md")
WRITER = os.path.join(ROOT, ".apm", "skills", "env-rules", "SKILL.md")
PROBE = os.path.join(ROOT, ".apm", "skills", "env-rules", "scripts", "probe.sh")
SHELLS = [sh for sh in ("sh", "bash", "zsh") if shutil.which(sh)]


def location_snippet(path: str) -> str:
    with open(path) as f:
        blocks = re.findall(r"^```sh\n(.*?)^```$", f.read(), re.DOTALL | re.MULTILINE)
    matches = [b for b in blocks if ".agent-artifacts/env-rules/" in b]
    if len(matches) != 1:
        raise AssertionError(f"{path}: expected one location snippet, found {len(matches)}")
    return matches[0]


def git_env(home: str) -> dict[str, str]:
    return {
        **os.environ,
        "HOME": home,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
    }


class EnvRulesLocationTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        home = os.path.join(self.tmp, "home")
        os.mkdir(home)
        self.env = git_env(home)
        self.project = self.repo("a", "project")
        os.makedirs(os.path.join(self.project, "sub", "dir"))
        self.git(self.project, "worktree", "add", "-q", os.path.join(self.tmp, "worktree"))
        library = self.repo("library")
        self.git(self.project, "-c", "protocol.file.allow=always", "submodule", "add", "-q", library, "mod")
        self.snippet = location_snippet(READER)

    def git(self, cwd: str, *args: str) -> None:
        subprocess.run(["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True)

    def repo(self, *parts: str) -> str:
        path = os.path.join(self.tmp, *parts)
        os.makedirs(path)
        self.git(path, "init", "-q")
        self.git(path, "commit", "-q", "--allow-empty", "-m", "init")
        return path

    def run_snippet(self, shell: str, cwd: str) -> tuple[str, str]:
        result = subprocess.run(
            [shell, "-c", self.snippet], cwd=cwd, env=self.env, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        first, _, rest = result.stdout.partition("\n")
        self.assertTrue(first.startswith("env-rules file: "), result.stdout)
        return first[len("env-rules file: ") :], rest

    def write_rules(self, shell: str) -> str:
        path, _ = self.run_snippet(shell, self.project)
        self.assertFalse(path.startswith(self.project + os.sep))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("# Environment rules: project\n")
        return path

    def test_reader_and_writer_use_the_same_snippet(self):
        self.assertEqual(location_snippet(READER), location_snippet(WRITER))

    def test_every_directory_of_the_project_reads_the_same_file(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                path = self.write_rules(shell)
                for cwd in (
                    self.project,
                    os.path.join(self.project, "sub", "dir"),
                    os.path.join(self.tmp, "worktree"),
                ):
                    self.assertEqual(
                        self.run_snippet(shell, cwd), (path, "# Environment rules: project\n"), cwd
                    )

    def test_other_projects_do_not_read_the_file(self):
        namesake = self.repo("b", "project")
        plain = os.path.join(self.tmp, "plain")
        os.mkdir(plain)
        for shell in SHELLS:
            with self.subTest(shell=shell):
                path = self.write_rules(shell)
                for cwd in (namesake, os.path.join(self.project, "mod"), plain):
                    other, rest = self.run_snippet(shell, cwd)
                    self.assertNotEqual(other, path, cwd)
                    self.assertEqual(rest, "It does not exist.\n", cwd)


class EnvRulesProbeTest(unittest.TestCase):
    def test_credentials_in_git_configuration_are_not_printed(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = git_env(tmp)
            token = "s3cret-token"
            for args in (
                ("init", "-q"),
                ("remote", "add", "origin", f"https://agent:{token}@example.com/r.git"),
                ("config", "credential.https://example.com.helper", f"!f() {{ echo password={token}; }}; f"),
            ):
                subprocess.run(["git", *args], cwd=tmp, env=env, check=True, capture_output=True)
            result = subprocess.run(
                ["sh", PROBE], cwd=tmp, env=env, capture_output=True, text=True
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(token, result.stdout + result.stderr)
        self.assertIn("https://***@example.com/r.git", result.stdout)
        self.assertIn("credential.https://example.com.helper !f()", result.stdout)


if __name__ == "__main__":
    unittest.main()
