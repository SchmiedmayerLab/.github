# This source file is part of the Schmiedmayer Lab open-source organization
# SPDX-FileCopyrightText: 2026 Schmiedmayer Lab and the project authors (see CONTRIBUTORS.md)
# SPDX-License-Identifier: MIT

import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/npm-publish.yml"

# Answers the two tag requests from the local repository and applies the --jq filter of the workflow.
FAKE_GH = """#!/usr/bin/env bash
set -euo pipefail
case "$2" in
  */git/ref/heads/*) jq -n --arg sha "$(git rev-parse origin/main)" '{object: {sha: $sha}}' ;;
  */git/ref/tags/*)
    REF="refs/tags/${2##*/git/ref/tags/}"
    jq -n --arg sha "$(git rev-parse --verify "$REF")" --arg type "$(git cat-file -t "$REF")" \\
      '{object: {sha: $sha, type: $type}}' ;;
  */git/tags/*)
    OBJECT="${2##*/}"
    jq -n --argjson verified "$TAG_VERIFIED" \\
      --arg tag "$(git cat-file tag "$OBJECT" | sed -n 's/^tag //p')" \\
      --arg type "$(git cat-file tag "$OBJECT" | sed -n 's/^type //p')" \\
      --arg sha "$(git rev-parse "$OBJECT^{}")" \\
      '{tag: $tag, object: {sha: $sha, type: $type}, verification: {verified: $verified}}' ;;
  *) exit 1 ;;
esac | jq -r "$4"
"""


def validation_script():
    """Exercise the inline workflow implementation, without copying it."""
    step = WORKFLOW.read_text().split("      - name: Validate release source\n", 1)[1]
    return textwrap.dedent(step.split("        run: |\n", 1)[1].split("\n      - name: ", 1)[0])


class ReleaseSourceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        gh = self.root / "bin/gh"
        gh.parent.mkdir()
        gh.write_text(FAKE_GH)
        gh.chmod(0o755)
        self.repository = self.root / "repository"
        self.repository.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        self.older = self.commit("older")
        self.main = self.commit("main")
        self.git("update-ref", "refs/remotes/origin/main", self.main)
        self.branch = self.commit("branch")

    def git(self, *arguments):
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
        return subprocess.run(["git", *identity, *arguments], cwd=self.repository, check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git("commit", "--quiet", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def validate(self, tag, sha, prerelease, *, annotated=True, verified=True, **overrides):
        self.git("tag", *(["-a", "-m", tag] if annotated else []), tag, sha)
        return self.run_script(**{
            "RELEASE_PRERELEASE": str(prerelease).lower(), "RELEASE_REF": f"refs/tags/{tag}", "RELEASE_SHA": sha,
            "RELEASE_TAG": tag, "PACKAGE_VERSION": tag, "TAG_VERIFIED": str(verified).lower(), **overrides})

    def run_script(self, **overrides):
        environment = {
            "PATH": f"{self.root / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "ALLOW_BRANCH_PRERELEASES": "true",
            "BOOTSTRAP_PACKAGES": "",
            "DEFAULT_BRANCH": "main",
            "EVENT_NAME": "release",
            "GITHUB_REPOSITORY": "example/example",
            "RELEASE_PRERELEASE": "",
            "RELEASE_TAG": "",
            **overrides,
        }
        return subprocess.run(["bash", "-c", validation_script()], cwd=self.repository, env=environment,
                              capture_output=True, text=True)

    def assertAccepted(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assertRefused(self, result, reason):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(reason, result.stdout)

    def test_stable_release_on_the_default_branch(self):
        self.assertAccepted(self.validate("0.2.0", self.older, False, annotated=False))

    def test_stable_release_off_the_default_branch(self):
        self.assertRefused(self.validate("0.2.0", self.branch, False), "is not part of main")

    def test_build_metadata_with_a_hyphen_is_stable(self):
        self.assertRefused(self.validate("0.2.0+build-1", self.branch, True), "does not match")
        self.assertRefused(self.validate("0.2.0+build-2", self.branch, False), "is not part of main")

    def test_signed_prerelease_off_the_default_branch(self):
        self.assertAccepted(self.validate("0.2.0-alpha.1", self.branch, True))

    def test_prerelease_on_the_default_branch_needs_no_signed_tag(self):
        self.assertAccepted(self.validate("0.2.0-alpha.1", self.main, True, annotated=False))

    def test_flag_and_version_must_agree(self):
        for name, sha in (("main", self.main), ("branch", self.branch)):
            for tag, prerelease in ((f"0.2.0-{name}.1", False), (f"0.{len(name)}.0", True)):
                with self.subTest(tag=tag, commit=name):
                    self.assertRefused(self.validate(tag, sha, prerelease), "does not match")

    def test_lightweight_and_unverified_tags(self):
        self.assertRefused(self.validate("0.2.0-alpha.1", self.branch, True, annotated=False), "must be annotated")
        self.assertRefused(self.validate("0.2.0-alpha.2", self.branch, True, verified=False), "verified signature")

    def test_tag_moved_after_the_release(self):
        self.git("tag", "-a", "-m", "moved", "0.2.0-alpha.1", self.main)
        self.assertRefused(self.run_script(
            RELEASE_PRERELEASE="true", RELEASE_REF="refs/tags/0.2.0-alpha.1", RELEASE_SHA=self.branch,
            RELEASE_TAG="0.2.0-alpha.1", PACKAGE_VERSION="0.2.0-alpha.1", TAG_VERIFIED="true"), "must point to")

    def test_version_must_be_the_tag(self):
        self.assertRefused(self.validate("0.2.0-alpha.1", self.branch, True, PACKAGE_VERSION="0.2.0-alpha.2"),
                           "tag of the same name")
        self.assertRefused(self.validate("0.2.0-alpha.3", self.branch, True, RELEASE_REF="refs/heads/branch"),
                           "tag of the same name")

    def test_bootstrap_stays_on_the_default_branch(self):
        self.assertRefused(self.validate("0.2.0-alpha.1", self.branch, True, BOOTSTRAP_PACKAGES="*"),
                           "only be bootstrapped from main")

    def test_callers_without_the_input_keep_the_ancestor_check(self):
        off = {"ALLOW_BRANCH_PRERELEASES": "false"}
        self.assertRefused(self.validate("0.2.0-alpha.1", self.branch, True, **off), "is not part of main")
        self.assertAccepted(self.validate("0.2.0-alpha.2", self.main, False, annotated=False, **off))

    def test_manual_releases_run_from_the_default_branch_head(self):
        manual = {"EVENT_NAME": "workflow_dispatch", "PACKAGE_VERSION": "0.2.0-alpha.1"}
        self.assertAccepted(self.run_script(RELEASE_REF="refs/heads/main", RELEASE_SHA=self.main, **manual))
        self.assertRefused(self.run_script(RELEASE_REF="refs/heads/main", RELEASE_SHA=self.older, **manual),
                           "is not the current main commit")
        self.assertRefused(self.run_script(RELEASE_REF="refs/heads/branch", RELEASE_SHA=self.branch, **manual),
                           "must run from the default branch")


if __name__ == "__main__":
    unittest.main()
