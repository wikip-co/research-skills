"""Regression tests for research-skills documentation accuracy and policy compliance."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
SKILL_DIR = SKILLS_ROOT / "research-pipeline"
SKILL_MD = SKILL_DIR / "SKILL.md"
REFS_DIR = SKILL_DIR / "references"
AUDIT_SKILL_DIR = SKILLS_ROOT / "wikip-content-audit"
AUDIT_SKILL_MD = AUDIT_SKILL_DIR / "SKILL.md"


class SkillDocsContractTests(unittest.TestCase):
    def _all_skill_markdown(self) -> list[Path]:
        return sorted(SKILLS_ROOT.rglob("*.md"))

    def test_no_captcha_solving_instructions(self) -> None:
        forbidden = [
            re.compile(r"attempt\s+to\s+solve\s+(?:the\s+)?captcha", re.IGNORECASE),
            re.compile(r"solve\s+the\s+captcha", re.IGNORECASE),
            re.compile(r"bypass\s+the\s+captcha", re.IGNORECASE),
        ]
        for path in [*self._all_skill_markdown(), *(REPO_ROOT / "docs").glob("*.md")]:
            text = path.read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden CAPTCHA-solving instruction matched {pattern.pattern!r} in {path}",
                )

        # Ensure sanctioned fallbacks are explicitly documented
        skill_text = SKILL_MD.read_text(encoding="utf-8")
        scraping_text = (REFS_DIR / "scraping.md").read_text(encoding="utf-8")
        for text in (skill_text, scraping_text):
            self.assertIn("--oa-pdf-fallback", text)
            self.assertIn("registry-abstract", text)

    def test_no_hardcoded_world_visible_tmp_paths(self) -> None:
        for path in self._all_skill_markdown():
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(
                text,
                r"(?<![A-Za-z0-9_])/tmp/[A-Za-z0-9._-]+",
                f"Hardcoded /tmp/... path found in {path}; use mktemp -d instead",
            )

    def test_skill_md_documents_required_plan_packet_and_production_workflow(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")

        # DraftPlan / ClaimBullet required & key fields
        for field in (
            "`action`",
            "`target_path`",
            "`target_entity`",
            "`study_type`",
            "`tags`",
            "`opening_definition`",
            "`skip_reason`",
            "`text`",
            "`source_quote`",
            "`heading`",
            "`subsection`",
            "`claim_kind`",
            "`evidence_scope`",
            "`certainty_quote`",
        ):
            self.assertIn(field, text, f"Missing plan.json field documentation: {field}")

        # Flat SourcePacket guidance
        self.assertIn("SourcePacket", text)
        self.assertIn("`body_markdown`", text)
        self.assertIn("`subject_scope`", text)
        self.assertIn("`archive_sha256`", text)

        # Production workflow & safety guards
        for token in (
            "research-dashboard",
            "section_batch",
            "scholar-scraper registry-abstract",
            "--check-open-pr",
            "--expected-diff-sha256",
        ):
            self.assertIn(token, text, f"Missing production workflow reference: {token}")

    def test_archival_no_broken_batch_check_exists_example(self) -> None:
        text = (REFS_DIR / "archival.md").read_text(encoding="utf-8")
        # Extract each cloudinary-uploader command block (joined by trailing backslash)
        commands: list[str] = []
        current: list[str] = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not current:
                if line.startswith("cloudinary-uploader "):
                    current.append(line.rstrip("\\").strip())
                    if not line.endswith("\\"):
                        commands.append(" ".join(current))
                        current = []
            else:
                current.append(line.rstrip("\\").strip())
                if not line.endswith("\\"):
                    commands.append(" ".join(current))
                    current = []
        if current:
            commands.append(" ".join(current))

        self.assertTrue(commands, "Expected cloudinary-uploader examples in archival.md")
        for cmd in commands:
            if "--check-exists" in cmd:
                self.assertNotIn("./exports/", cmd, "Batch directory upload must not pass --check-exists")
                self.assertNotIn("--recursive", cmd, "Recursive batch upload must not pass --check-exists")
                self.assertIn("--public-id", cmd, "--check-exists example must include --public-id")

    def test_documented_cli_subcommands_and_flags_match_contract(self) -> None:
        # Expected CLI subcommands and key flags documented in SKILL.md and references/
        expected_contract: dict[str, dict[str, list[str]]] = {
            "scholar-alerts": {
                "sync": [],
                "articles": ["--status", "--unprocessed", "--limit"],
                "mark-processed": ["--article-key"],
            },
            "scholar-scraper": {
                "backends": [],
                "canonicalize": [],
                "scrape": ["--backends", "--oa-pdf-fallback", "--markdown-out", "--html-file", "--no-enrich"],
                "registry-abstract": ["--doi", "--title", "--url"],
            },
            "study-type-classifier": {
                "classify": ["--title", "--abstract", "--body-file"],
                "classify-batch": [],
            },
            "source-archiver": {
                "capture": ["--output-dir", "--doi", "--title", "--upload-proton"],
                "verify": ["--text-out"],
                "discover-pdf": [],
                "screenshot": ["--output-dir", "--full-page"],
                "upload": ["--proton-subdir"],
            },
            "markdown-wiki-tools": {
                "check-ref": [],
                "match": ["--title", "--text-file", "--limit"],
                "search": ["--limit"],
                "lint": ["--fail-on-issues"],
                "tags": [],
                "audit-tags": [],
            },
            "wiki-research-publisher": {
                "validate-plan": ["--packet", "--plan"],
                "draft": ["--packet", "--plan", "--repo", "--check-open-pr"],
                "publish": ["--packet", "--plan", "--repo", "--expected-diff-sha256"],
                "revise-pr": [],
                "distill-pr": [],
            },
            "cloudinary-uploader": {
                "upload": ["--folder", "--public-id", "--check-exists", "--recursive", "--ext", "--validate-url"],
                "exists": [],
                "info": [],
                "list": ["--prefix"],
                "download": ["--output"],
            },
        }

        all_text = "\n".join(p.read_text(encoding="utf-8") for p in self._all_skill_markdown())
        for cli, subcommands in expected_contract.items():
            self.assertIn(cli, all_text)
            binary = shutil.which(cli)
            for subcmd, flags in subcommands.items():
                self.assertIn(subcmd, all_text, f"Subcommand {cli} {subcmd} not documented")
                if binary:
                    proc = subprocess.run(
                        [binary, subcmd, "--help"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        f"Installed CLI {cli} {subcmd} --help failed: {proc.stderr}",
                    )
                    help_text = proc.stdout + proc.stderr
                    for flag in flags:
                        self.assertIn(
                            flag,
                            help_text,
                            f"Flag {flag} documented for {cli} {subcmd} missing from --help",
                        )


    def test_wikip_content_audit_guardrails(self) -> None:
        self.assertTrue(AUDIT_SKILL_MD.is_file(), "wikip-content-audit/SKILL.md missing")
        audit_text = AUDIT_SKILL_MD.read_text(encoding="utf-8")
        for token in (
            "Never auto-merge",
            "git worktree",
            "markdown-wiki-tools",
            "registry-abstract",
            "mktemp -d",
            "umask 077",
        ):
            self.assertIn(token, audit_text, f"Missing audit guardrail in wikip-content-audit: {token}")


if __name__ == "__main__":
    unittest.main()
