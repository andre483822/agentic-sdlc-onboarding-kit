import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INIT_SCRIPT = ROOT / "scripts/init_project.py"
CHECK_SCRIPT = ROOT / "scripts/check_project.py"
INSTR_SCRIPT = ROOT / "scripts/validate_instructions.py"
BUILD_SCRIPT = ROOT / "scripts/build.py"
RELEASE_CHECK_SCRIPT = ROOT / "scripts/release_check.py"
METRICS_SCRIPT = ROOT / "template/scripts/validate_metrics.py"


class ToolingTestCase(unittest.TestCase):
  def run_cmd(self, args):
    return subprocess.run(args, capture_output=True, text=True)

  def init_args(self, target_dir, tracker="jira", code_host="github"):
    return [
      sys.executable,
      str(INIT_SCRIPT),
      "--target-dir",
      str(target_dir),
      "--project-name",
      "Example Service",
      "--tracker",
      tracker,
      "--code-host",
      code_host,
      "--repository-url",
      "https://example.invalid/org/repo",
      "--protected-branch",
      "main",
      "--approved-tool-model",
      "copilot-gpt",
      "--data-classification",
      "official-sensitive",
      "--build-command",
      "python -m build",
      "--test-command",
      "python -m unittest -v",
      "--human-ready-approver",
      "Product Owner",
      "--human-reviewer",
      "Engineering Reviewer",
      "--security-contact",
      "Security Team",
      "--permitted-task-classes",
      "unit-tests,docs-updates",
      "--output",
      "json",
    ]


class ReleasePackagingTests(ToolingTestCase):
  def test_build_and_zip_content(self):
    result = self.run_cmd([sys.executable, str(BUILD_SCRIPT)])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    version = (ROOT / "VERSION").read_text().strip()
    archive = ROOT / "dist" / f"agentic-sdlc-starter-v{version}.zip"
    self.assertTrue(archive.is_file())

    with zipfile.ZipFile(archive) as zf:
      names = zf.namelist()
      self.assertIn("AGENTS.md", names)
      self.assertIn("docs/templates/implementation-plan.md", names)
      self.assertIn("scripts/init_project.py", names)
      self.assertIn("scripts/check_project.py", names)
      self.assertIn("scripts/validate_instructions.py", names)
      self.assertIn("template/docs/project-context.md", names)
      self.assertIn("VERSION", names)
      self.assertEqual(zf.read("VERSION").decode().strip(), version)
      self.assertNotIn("scripts/build.py", names)
      self.assertNotIn("01_Team_Leader_Quick_Start.docx", names)

    with tempfile.TemporaryDirectory() as tmp:
      kit = Path(tmp) / "kit"
      with zipfile.ZipFile(archive) as zf:
        zf.extractall(kit)
      target = Path(tmp) / "project"
      args = self.init_args(target) + ["--dry-run"]
      args[1] = str(kit / "scripts/init_project.py")
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertGreater(json.loads(result.stdout)["planned_changes"]["create"], 0)

  def test_maintainer_scripts_show_header_progress_and_result(self):
    result = self.run_cmd([sys.executable, str(BUILD_SCRIPT)])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    for expected in ("build.py", "[1/3]", "[2/3]", "[3/3]", "SHA-256:", "RESULT: PASS"):
      self.assertIn(expected, result.stdout)
    result = self.run_cmd([sys.executable, str(ROOT / "scripts/validate.py")])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    for expected in ("validate.py", "[1/4]", "[4/4]", "PASS: required files", "RESULT: PASS"):
      self.assertIn(expected, result.stdout)

  def test_zip_text_files_use_unix_line_endings(self):
    result = self.run_cmd([sys.executable, str(BUILD_SCRIPT)])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    version = (ROOT / "VERSION").read_text().strip()
    with zipfile.ZipFile(ROOT / "dist" / f"agentic-sdlc-starter-v{version}.zip") as zf:
      for name in zf.namelist():
        self.assertNotIn(b"\r\n", zf.read(name), name)

  def test_build_is_deterministic(self):
    first = self.run_cmd([sys.executable, str(BUILD_SCRIPT)])
    self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

    version = (ROOT / "VERSION").read_text().strip()
    archive = ROOT / "dist" / f"agentic-sdlc-starter-v{version}.zip"
    digest1 = hashlib.sha256(archive.read_bytes()).hexdigest()

    second = self.run_cmd([sys.executable, str(BUILD_SCRIPT)])
    self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
    digest2 = hashlib.sha256(archive.read_bytes()).hexdigest()

    self.assertEqual(digest1, digest2)


class WorkflowGuardrailTests(ToolingTestCase):
  def test_release_workflow_verifies_tag_matches_version(self):
    release_workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    self.assertIn('test "v$(cat VERSION)" = "$GITHUB_REF_NAME"', release_workflow)

  def test_workflows_run_instruction_validator(self):
    validate_workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    release_workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    command = "python scripts/validate_instructions.py --project-dir template"
    self.assertIn(command, validate_workflow)
    self.assertIn(command, release_workflow)


class ReleaseCheckTests(ToolingTestCase):
  def git(self, repo, *args):
    result = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                             *args], capture_output=True, text=True)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    return result.stdout.strip()

  def make_repo(self, tmp, version="1.2.3", changelog="## 1.2.3\n- change\n"):
    origin = Path(tmp) / "origin.git"
    repo = Path(tmp) / "repo"
    subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)], capture_output=True, check=True)
    subprocess.run(["git", "init", "-b", "main", str(repo)], capture_output=True, check=True)
    (repo / "VERSION").write_text(version + "\n", encoding="utf-8")
    (repo / "CHANGELOG.md").write_text("# Changelog\n\n" + changelog, encoding="utf-8")
    self.git(repo, "add", ".")
    self.git(repo, "commit", "-m", "release")
    self.git(repo, "remote", "add", "origin", str(origin))
    self.git(repo, "push", "origin", "main")
    return repo

  def run_check(self, repo):
    return self.run_cmd([sys.executable, str(RELEASE_CHECK_SCRIPT), "--repo-dir", str(repo)])

  def test_ready_prints_tag_and_push_commands(self):
    with tempfile.TemporaryDirectory() as tmp:
      result = self.run_check(self.make_repo(tmp))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertIn("git tag v1.2.3", result.stdout)
      self.assertIn("git push origin v1.2.3", result.stdout)
      self.assertIn("release_check.py", result.stdout)
      self.assertIn("RESULT: READY", result.stdout)

  def test_missing_changelog_entry_fails(self):
    with tempfile.TemporaryDirectory() as tmp:
      result = self.run_check(self.make_repo(tmp, changelog="## 1.2.2\n- old\n"))
      self.assertEqual(result.returncode, 1)
      self.assertIn("no '## 1.2.3' heading", result.stdout)
      self.assertIn("RESULT: NOT READY", result.stdout)

  def test_unpushed_head_fails(self):
    with tempfile.TemporaryDirectory() as tmp:
      repo = self.make_repo(tmp)
      (repo / "VERSION").write_text("1.2.3\n", encoding="utf-8")
      (repo / "extra.txt").write_text("x\n", encoding="utf-8")
      self.git(repo, "add", ".")
      self.git(repo, "commit", "-m", "local only")
      result = self.run_check(repo)
      self.assertEqual(result.returncode, 1)
      self.assertIn("is not 'origin/main'", result.stdout)

  def test_tag_on_wrong_commit_fails(self):
    with tempfile.TemporaryDirectory() as tmp:
      repo = self.make_repo(tmp)
      self.git(repo, "tag", "v1.2.3")
      (repo / "extra.txt").write_text("x\n", encoding="utf-8")
      self.git(repo, "add", ".")
      self.git(repo, "commit", "-m", "later")
      self.git(repo, "push", "origin", "main")
      result = self.run_check(repo)
      self.assertEqual(result.returncode, 1)
      self.assertIn("Local tag v1.2.3 points at", result.stdout)

  def test_already_published_tag_fails(self):
    with tempfile.TemporaryDirectory() as tmp:
      repo = self.make_repo(tmp)
      self.git(repo, "tag", "v1.2.3")
      self.git(repo, "push", "origin", "v1.2.3")
      result = self.run_check(repo)
      self.assertEqual(result.returncode, 1)
      self.assertIn("already exists on 'origin'", result.stdout)

  def test_wrong_branch_and_bad_version_fail(self):
    with tempfile.TemporaryDirectory() as tmp:
      repo = self.make_repo(tmp)
      self.git(repo, "switch", "-c", "feature")
      result = self.run_check(repo)
      self.assertEqual(result.returncode, 1)
      self.assertIn("expected 'main'", result.stdout)
      (repo / "VERSION").write_text("v1.2\n", encoding="utf-8")
      result = self.run_check(repo)
      self.assertEqual(result.returncode, 1)
      self.assertIn("X.Y.Z", result.stdout)


class InitProjectTests(ToolingTestCase):
  def test_help_describes_choices_and_free_text(self):
    result = self.run_cmd([sys.executable, str(INIT_SCRIPT), "--help"])
    self.assertEqual(result.returncode, 0)
    self.assertIn("{github,jira,tickets}", result.stdout)
    self.assertIn("{github,gitlab}", result.stdout)
    self.assertIn("organisation's approved tool/model", result.stdout)
    self.assertIn("comma-separated", result.stdout)

  def test_invalid_cli_choice_and_url_explain_valid_values(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      result = self.run_cmd(self.init_args(target, tracker="invalid"))
      self.assertEqual(result.returncode, 2)
      self.assertIn("invalid choice", result.stderr)
      self.assertIn("github", result.stderr)
      for url in ("git@host:", "https://:443/repo", "https://host:invalid/repo"):
        result = self.run_cmd(self.init_args(target) + ["--repository-url", url])
        self.assertEqual(result.returncode, 2)
        self.assertIn("git@host:path", result.stdout)
      self.assertFalse(target.exists())

  def test_config_modes_enforce_conditional_requirements(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      config = Path(tmp) / "config.json"
      config.write_text(json.dumps({"plan_review_mode": "pre_authorised_execution",
                                    "existing_repo_mode": "overwrite"}), encoding="utf-8")
      result = self.run_cmd(self.init_args(target) + ["--config", str(config), "--dry-run"])
      self.assertEqual(result.returncode, 2)
      self.assertIn("pre_authorised_execution requires plan_authoriser", result.stdout)
      self.assertIn("overwrite mode requires --confirm-overwrite-existing", result.stdout)
      result = self.run_cmd(self.init_args(target) + ["--config", str(config), "--dry-run",
                            "--plan-review-mode", "human_review_required", "--existing-repo-mode", "merge"])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertEqual(json.loads(result.stdout)["existing_repo_mode"], "merge")
      self.assertFalse(target.exists())

  def test_config_values_are_validated_and_cli_overrides_config(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      config = Path(tmp) / "config.json"
      config.write_text(json.dumps({
        "tracker": "invalid",
        "plan_review_mode": "invalid",
        "existing_repo_mode": "invalid",
        "lint_command": ["not", "a", "string"],
      }), encoding="utf-8")
      args = self.init_args(target)
      tracker_index = args.index("--tracker")
      del args[tracker_index:tracker_index + 2]
      result = self.run_cmd(args + ["--config", str(config), "--dry-run"])
      self.assertEqual(result.returncode, 2)
      for message in ("tracker must be one of", "plan_review_mode must be", "existing_repo_mode must be",
                      "lint_command must be a non-empty string"):
        self.assertIn(message, result.stdout)
      self.assertFalse(target.exists())

      config.write_text(json.dumps({"tracker": "jira", "lint_command": "ruff check .",
                                    "permitted_task_classes": ["unit-tests", "docs-updates"]}), encoding="utf-8")
      task_index = args.index("--permitted-task-classes")
      del args[task_index:task_index + 2]
      result = self.run_cmd(args + ["--tracker", "github", "--config", str(config)])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertEqual(json.loads(result.stdout)["tracker"], "github")
      self.assertEqual(json.loads(result.stdout)["permitted_task_classes"], ["unit-tests", "docs-updates"])
      self.assertIn("lint=ruff check .", (target / "docs/project-context.md").read_text(encoding="utf-8"))

  def test_invalid_config_keys_and_values_are_rejected(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      config = Path(tmp) / "config.json"
      for data, message in [
        ({"trackre": "jira"}, "unknown config key: trackre"),
        ({"tracker": None}, "cannot be null"),
        ({"plan_path": "one", "plan-path": "two"}, "duplicate config option: plan_path"),
        ({"pre_authorised_categories": ["docs", 42]}, "pre_authorised_categories must be"),
      ]:
        config.write_text(json.dumps(data), encoding="utf-8")
        result = self.run_cmd(self.init_args(target) + ["--config", str(config), "--dry-run"])
        self.assertEqual(result.returncode, 2)
        self.assertIn(message, result.stdout)
        self.assertFalse(target.exists())

  def test_missing_or_empty_template_reports_error(self):
    with tempfile.TemporaryDirectory() as tmp:
      kit = Path(tmp) / "kit"
      (kit / "scripts").mkdir(parents=True)
      shutil.copy(INIT_SCRIPT, kit / "scripts/init_project.py")
      target = Path(tmp) / "project"
      args = self.init_args(target) + ["--dry-run"]
      args[1] = str(kit / "scripts/init_project.py")
      for empty in (False, True):
        if empty:
          (kit / "template").mkdir()
        result = self.run_cmd(args)
        self.assertEqual(result.returncode, 1)
        self.assertIn("template", result.stdout)
        self.assertNotIn('"status"', result.stdout)
        self.assertFalse(target.exists())

  def test_init_dry_run_json(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      args = self.init_args(target) + ["--dry-run"]
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      data = json.loads(result.stdout)
      self.assertEqual(data["status"], "DRY_RUN")
      self.assertEqual(data["tracker"], "jira")
      self.assertEqual(data["code_host"], "github")

  def test_init_dry_run_on_existing_repo_reports_conflicts(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir(parents=True)
      (target / "ADOPTION_KIT_GUIDE.md").write_text("EXISTING\n", encoding="utf-8")
      args = self.init_args(target) + ["--dry-run"]
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      data = json.loads(result.stdout)
      self.assertEqual(data["existing_repo_mode"], "merge")
      self.assertGreater(data["conflict_count"], 0)

  def test_init_requires_pre_authorisation_evidence(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      args = self.init_args(target) + [
        "--plan-review-mode",
        "pre_authorised_execution",
      ]
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 2)
      self.assertIn("pre_authorised_execution requires", result.stdout)

  def test_init_overwrite_mode_requires_explicit_confirmation(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir(parents=True)
      (target / "ADOPTION_KIT_GUIDE.md").write_text("EXISTING\n", encoding="utf-8")
      args = self.init_args(target) + ["--existing-repo-mode", "overwrite"]
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 2)
      self.assertIn("overwrite mode requires --confirm-overwrite-existing", result.stdout)

  def test_init_supports_tracker_host_variants(self):
    variants = [
      ("jira", "github"),
      ("jira", "gitlab"),
      ("github", "github"),
      ("github", "gitlab"),
      ("tickets", "github"),
      ("tickets", "gitlab"),
    ]
    with tempfile.TemporaryDirectory() as tmp:
      for index, (tracker, host) in enumerate(variants):
        target = Path(tmp) / f"generated-{index}"
        args = self.init_args(target, tracker=tracker, code_host=host) + ["--dry-run"]
        result = self.run_cmd(args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["tracker"], tracker)
        self.assertEqual(data["code_host"], host)

  def test_init_tickets_tracker_creates_local_tickets_folder(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      args = self.init_args(target, tracker="tickets", code_host="github")
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

      self.assertTrue((target / "tickets").is_dir())
      readme = (target / "tickets/README.md").read_text(encoding="utf-8")
      self.assertIn("Local ticket tracker", readme)

      data = json.loads(result.stdout)
      self.assertEqual(data["local_ticket_path"], "tickets/")

  def test_init_writes_and_renders_project(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      result = self.run_cmd(self.init_args(target))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

      context = (target / "docs/project-context.md").read_text(encoding="utf-8")
      workflow = (target / "docs/agent-governance/workflow-map.yaml").read_text(encoding="utf-8")
      planning = (target / "docs/implementation-planning-policy.md").read_text(encoding="utf-8")

      self.assertIn("Service and purpose: Example Service", context)
      self.assertIn("source_of_truth: \"jira\"", workflow)
      self.assertIn("not pre-authorised; default human review required", planning)

  def test_init_merge_mode_preserves_existing_conflicting_files(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir(parents=True)
      (target / "ADOPTION_KIT_GUIDE.md").write_text("KEEP_ME\n", encoding="utf-8")

      result = self.run_cmd(self.init_args(target))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertEqual((target / "ADOPTION_KIT_GUIDE.md").read_text(encoding="utf-8"), "KEEP_ME\n")

      data = json.loads(result.stdout)
      self.assertGreater(data["planned_changes"]["skip_conflict"], 0)

  def test_init_overwrite_mode_replaces_existing_files_with_confirmation(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir(parents=True)
      (target / "ADOPTION_KIT_GUIDE.md").write_text("OLD\n", encoding="utf-8")

      args = self.init_args(target) + [
        "--existing-repo-mode",
        "overwrite",
        "--confirm-overwrite-existing",
        "OVERWRITE_EXISTING_FILES",
      ]
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

      guide = (target / "ADOPTION_KIT_GUIDE.md").read_text(encoding="utf-8")
      self.assertIn("Agentic SDLC", guide)

      data = json.loads(result.stdout)
      self.assertGreaterEqual(data["planned_changes"]["overwrite"], 1)


class InitProjectOutputTests(ToolingTestCase):
  def text_args(self, target, *extra):
    args = self.init_args(target)
    index = args.index("--output")
    del args[index:index + 2]
    return args + list(extra)

  def test_text_mode_shows_header_progress_and_result(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      result = self.run_cmd(self.text_args(target, "--dry-run"))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      for expected in ("Agentic SDLC Starter Kit", "init_project.py", "Mode: DRY RUN",
                       "[1/4]", "[2/4]", "[3/4]", "[4/4]", "RESULT: PASS", "without --dry-run"):
        self.assertIn(expected, result.stdout)
      self.assertFalse(target.exists())

      result = self.run_cmd(self.text_args(target))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertIn("Mode: APPLY", result.stdout)
      self.assertIn("RESULT: PASS", result.stdout)
      self.assertIn("check_project.py --project-dir", result.stdout)
      self.assertIn("validate_instructions.py --project-dir", result.stdout)

  def test_json_mode_stays_pure_json(self):
    with tempfile.TemporaryDirectory() as tmp:
      result = self.run_cmd(self.init_args(Path(tmp) / "project") + ["--dry-run"])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertTrue(result.stdout.lstrip().startswith("{"))
      json.loads(result.stdout)

  def test_text_mode_failure_shows_result_fail(self):
    with tempfile.TemporaryDirectory() as tmp:
      args = self.text_args(Path(tmp) / "project", "--repository-url", "not-a-url")
      result = self.run_cmd(args)
      self.assertEqual(result.returncode, 2)
      self.assertIn("ERROR: repository_url must be", result.stdout)
      self.assertIn("RESULT: FAIL", result.stdout)

  def test_target_was_nonempty_describes_state_before_writing(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      data = json.loads(self.run_cmd(self.init_args(target)).stdout)
      self.assertFalse(data["target_was_nonempty"])
      data = json.loads(self.run_cmd(self.init_args(target)).stdout)
      self.assertTrue(data["target_was_nonempty"])

  def test_overwrite_names_the_files_it_replaces(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir()
      (target / "AGENTS.md").write_text("OLD\n", encoding="utf-8")
      args = self.init_args(target) + ["--existing-repo-mode", "overwrite",
                                       "--confirm-overwrite-existing", "OVERWRITE_EXISTING_FILES", "--dry-run"]
      data = json.loads(self.run_cmd(args).stdout)
      self.assertEqual(data["overwritten"], ["AGENTS.md"])
      self.assertEqual((target / "AGENTS.md").read_text(encoding="utf-8"), "OLD\n")

  def test_merge_text_output_explains_conflicts(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "existing"
      target.mkdir()
      (target / "AGENTS.md").write_text("KEEP\n", encoding="utf-8")
      result = self.run_cmd(self.text_args(target, "--dry-run"))
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      self.assertIn("would be kept unchanged", result.stdout)
      self.assertIn("RESULT: PASS WITH ACTION NEEDED - dry run complete, no files were written; "
                    "1 conflicting file(s) would need a manual merge", result.stdout)
      self.assertIn("Merge the kit content into these files by hand", result.stdout)

  def test_config_with_bom_is_accepted(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      config = Path(tmp) / "config.json"
      config.write_text(json.dumps({"tracker": "github"}), encoding="utf-8-sig")
      result = self.run_cmd(self.init_args(target, tracker="jira") + ["--config", str(config), "--dry-run"])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

  def test_missing_config_file_and_bad_choice_are_short_and_clear(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "project"
      result = self.run_cmd(self.init_args(target) + ["--config", str(Path(tmp) / "nope.json")])
      self.assertEqual(result.returncode, 2)
      self.assertIn("config file not found", result.stdout)
      result = self.run_cmd(self.init_args(target, tracker="bitbucket"))
      self.assertEqual(result.returncode, 2)
      self.assertLessEqual(len(result.stderr.strip().splitlines()), 3)
      self.assertIn("invalid choice", result.stderr)
      self.assertIn("--help", result.stderr)


class ReadinessCheckerTests(ToolingTestCase):
  def test_readiness_pass_and_manual_distinction(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      init_result = self.run_cmd(self.init_args(target))
      self.assertEqual(init_result.returncode, 0, init_result.stdout + init_result.stderr)

      check_result = self.run_cmd(
        [sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target), "--output", "json"]
      )
      self.assertEqual(check_result.returncode, 0, check_result.stdout + check_result.stderr)
      payload = json.loads(check_result.stdout)
      self.assertEqual(payload["summary"]["overall_status"], "PASS")
      statuses = {entry["status"] for entry in payload["results"]}
      self.assertIn("MANUAL_VERIFICATION", statuses)

  def test_readiness_fail_for_unresolved_approval_fields(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      init_result = self.run_cmd(self.init_args(target))
      self.assertEqual(init_result.returncode, 0, init_result.stdout + init_result.stderr)

      policy = target / "docs/implementation-planning-policy.md"
      text = policy.read_text(encoding="utf-8")
      text = text.replace(
        "- Human authoriser, date and evidence: not pre-authorised; default human review required",
        "- Human authoriser, date and evidence: TODO",
      )
      policy.write_text(text, encoding="utf-8")

      check_result = self.run_cmd(
        [sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target), "--output", "json"]
      )
      self.assertEqual(check_result.returncode, 1)
      payload = json.loads(check_result.stdout)
      self.assertEqual(payload["summary"]["overall_status"], "FAIL")


class ReadinessCheckerOutputTests(ToolingTestCase):
  def install(self, tmp):
    target = Path(tmp) / "generated-project"
    result = self.run_cmd(self.init_args(target))
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    return target

  def test_text_report_has_header_progress_groups_and_result(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      result = self.run_cmd([sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target)])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      for expected in ("check_project.py", "Agentic SDLC Starter Kit", "[1/5]", "[5/5]",
                       "MANUAL VERIFICATION (5)", "PASSED CHECKS:", "RESULT: PASS",
                       "04-smoke-test.md"):
        self.assertIn(expected, result.stdout)
      self.assertNotIn("required_file:AGENTS.md", result.stdout)

      verbose = self.run_cmd([sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target), "--verbose"])
      self.assertIn("ok Required file: AGENTS.md", verbose.stdout)

  def test_gate_language_missing_makes_readiness_fail_like_the_validator(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      (target / "AGENTS.md").write_text("# Our own rules\n", encoding="utf-8")
      result = self.run_cmd([sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target)])
      self.assertEqual(result.returncode, 1, result.stdout)
      self.assertIn("FAILED CHECKS", result.stdout)
      self.assertIn("Governance rules: AGENTS.md gate rules", result.stdout)
      self.assertIn("fix:", result.stdout)
      self.assertIn("RESULT: FAIL", result.stdout)
      validator = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target)])
      self.assertEqual(validator.returncode, 1)

  def test_json_stays_pure_with_relative_paths(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      result = self.run_cmd([sys.executable, str(CHECK_SCRIPT), "--project-dir", str(target), "--output", "json"])
      payload = json.loads(result.stdout)
      ids = {entry["check_id"] for entry in payload["results"]}
      self.assertIn("governance:gate_language", ids)
      for entry in payload["results"]:
        self.assertFalse(Path(entry["path"] or "x").is_absolute(), entry)

  def test_missing_project_dir_reports_failure_clearly(self):
    with tempfile.TemporaryDirectory() as tmp:
      result = self.run_cmd([sys.executable, str(CHECK_SCRIPT), "--project-dir", str(Path(tmp) / "nope")])
      self.assertEqual(result.returncode, 2)
      self.assertIn("ERROR: project directory does not exist", result.stdout)
      self.assertIn("RESULT: FAIL", result.stdout)


class InstructionValidatorTests(ToolingTestCase):
  def test_instruction_validator_passes_initialized_project(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      init_result = self.run_cmd(self.init_args(target))
      self.assertEqual(init_result.returncode, 0, init_result.stdout + init_result.stderr)

      validate_result = self.run_cmd(
        [sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target), "--output", "json", "--strict-placeholders"]
      )
      self.assertEqual(validate_result.returncode, 0, validate_result.stdout + validate_result.stderr)
      payload = json.loads(validate_result.stdout)
      self.assertEqual(payload["summary"]["status"], "PASS")

  def test_instruction_validator_detects_transition_conflict(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      init_result = self.run_cmd(self.init_args(target))
      self.assertEqual(init_result.returncode, 0, init_result.stdout + init_result.stderr)

      workflow = target / "docs/agent-governance/workflow-map.yaml"
      content = workflow.read_text(encoding="utf-8")
      content = content.replace(
        '  - "In Progress -> In Review/Test"\n',
        '  - "In Progress -> In Review/Test"\n  - "In Review/Test -> Done"\n',
      )
      workflow.write_text(content, encoding="utf-8")

      validate_result = self.run_cmd(
        [sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target), "--output", "json", "--strict-placeholders"]
      )
      self.assertEqual(validate_result.returncode, 1)
      payload = json.loads(validate_result.stdout)
      rule_ids = {item["rule_id"] for item in payload["findings"]}
      self.assertIn("workflow.agent_scope_violation", rule_ids)

  def test_instruction_validator_detects_broken_reference(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "generated-project"
      init_result = self.run_cmd(self.init_args(target))
      self.assertEqual(init_result.returncode, 0, init_result.stdout + init_result.stderr)

      agents = target / "AGENTS.md"
      text = agents.read_text(encoding="utf-8")
      text += "\nBroken path: `docs/missing/does-not-exist.md`\n"
      agents.write_text(text, encoding="utf-8")

      validate_result = self.run_cmd(
        [sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target), "--output", "json", "--strict-placeholders"]
      )
      self.assertEqual(validate_result.returncode, 1)
      payload = json.loads(validate_result.stdout)
      rule_ids = {item["rule_id"] for item in payload["findings"]}
      self.assertIn("references.existing_path", rule_ids)


class InstructionValidatorOutputTests(ToolingTestCase):
  def install(self, tmp):
    target = Path(tmp) / "generated-project"
    result = self.run_cmd(self.init_args(target))
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    return target

  def test_text_pass_has_header_progress_result_and_next_steps(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      result = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target)])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
      for expected in ("validate_instructions.py", "Agentic SDLC Starter Kit", "[1/4]", "[4/4]",
                       "RESULT: PASS", "check_project.py --project-dir"):
        self.assertIn(expected, result.stdout)

  def test_text_fail_groups_errors_and_points_to_kit_copy(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      (target / "AGENTS.md").write_text("# Our own rules\n", encoding="utf-8")
      result = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target)])
      self.assertEqual(result.returncode, 1, result.stdout)
      for expected in ("ERRORS (1)", "AGENTS.md", "[gates.required_markers]",
                       "copy it from the kit's template/AGENTS.md", "RESULT: FAIL"):
        self.assertIn(expected, result.stdout)

  def test_template_baseline_shows_onboarding_notes_but_passes(self):
    result = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(ROOT / "template")])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    self.assertIn("ONBOARDING NOTES", result.stdout)
    self.assertIn("--strict-placeholders", result.stdout)
    self.assertIn("RESULT: PASS", result.stdout)

  def test_json_pure_and_missing_dir_fails_clearly(self):
    with tempfile.TemporaryDirectory() as tmp:
      target = self.install(tmp)
      result = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(target), "--output", "json"])
      self.assertEqual(json.loads(result.stdout)["summary"]["status"], "PASS")
      result = self.run_cmd([sys.executable, str(INSTR_SCRIPT), "--project-dir", str(Path(tmp) / "nope")])
      self.assertEqual(result.returncode, 2)
      self.assertIn("ERROR: project directory does not exist", result.stdout)
      self.assertIn("RESULT: FAIL", result.stdout)


class MetricsValidatorTests(ToolingTestCase):
  def test_metrics_validator_positive_example(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(sample)])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

  def test_metrics_validator_missing_approval_after_start_fails(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "record.json"
      data = json.loads(sample.read_text(encoding="utf-8"))
      data["status"] = "in_progress"
      data["human_ready_approval"] = None
      target.write_text(json.dumps(data), encoding="utf-8")

      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 1)
      self.assertIn("human readiness approval reference required", result.stdout)

  def test_metrics_validator_allows_null_token_counters(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "record.json"
      data = json.loads(sample.read_text(encoding="utf-8"))
      data["tokens_input"] = None
      data["tokens_output"] = None
      data["tokens_total"] = None
      target.write_text(json.dumps(data), encoding="utf-8")

      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

  def test_metrics_validator_design_question_mismatch_fails(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "record.json"
      data = json.loads(sample.read_text(encoding="utf-8"))
      data["design_question_count"] = 7
      target.write_text(json.dumps(data), encoding="utf-8")

      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 1)
      self.assertIn("design_question_count mismatch", result.stdout)

  def test_metrics_validator_shows_header_progress_and_result(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(sample)])
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    for expected in ("validate_metrics.py", "[3/3]", "RESULT: PASS"):
      self.assertIn(expected, result.stdout)

  def test_metrics_validator_fail_lists_errors_and_hint(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "record.json"
      data = json.loads(sample.read_text(encoding="utf-8"))
      data["design_question_count"] = 7
      target.write_text(json.dumps(data), encoding="utf-8")
      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 1)
      for expected in ("ERRORS (1)", "ERROR: design_question_count mismatch", "RESULT: FAIL", "SCHEMA.md"):
        self.assertIn(expected, result.stdout)

  def test_metrics_validator_friendly_input_errors(self):
    with tempfile.TemporaryDirectory() as tmp:
      cases = [
        ("docs/agent-metrics/<TICKET-ID>.json", "is a placeholder"),
        (str(Path(tmp) / "missing.json"), "file not found"),
        (tmp, "this is a folder"),
      ]
      bad = Path(tmp) / "bad.json"
      bad.write_text("{not json", encoding="utf-8")
      cases.append((str(bad), "not valid JSON"))
      listed = Path(tmp) / "list.json"
      listed.write_text("[]", encoding="utf-8")
      cases.append((str(listed), "must be a JSON object"))
      for arg, message in cases:
        result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), arg])
        self.assertEqual(result.returncode, 2, arg + result.stdout)
        self.assertIn(message, result.stdout)
        self.assertIn("RESULT: FAIL", result.stdout)
        self.assertNotIn("Errno", result.stdout)

  def test_metrics_validator_rejects_unresolved_placeholders(self):
    blank = ROOT / "template/docs/templates/task-metrics.json"
    result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(blank)])
    self.assertEqual(result.returncode, 1, result.stdout)
    self.assertIn("task_id still contains the REPLACE-ME placeholder", result.stdout)
    self.assertIn("issues still contains the REPLACE-ME placeholder", result.stdout)

  def test_metrics_validator_accepts_bom_and_shows_usage(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "bom.json"
      target.write_text(sample.read_text(encoding="utf-8"), encoding="utf-8-sig")
      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 0, result.stdout)
    result = self.run_cmd([sys.executable, str(METRICS_SCRIPT)])
    self.assertEqual(result.returncode, 2)
    self.assertIn("Usage: python scripts/validate_metrics.py <record.json>", result.stdout)

  def test_metrics_validator_timestamp_must_be_utc(self):
    sample = ROOT / "template/docs/examples/DEMO-123-metrics.json"
    with tempfile.TemporaryDirectory() as tmp:
      target = Path(tmp) / "record.json"
      data = json.loads(sample.read_text(encoding="utf-8"))
      data["agent_started_at_utc"] = "2026-01-01T10:00:00+01:00"
      target.write_text(json.dumps(data), encoding="utf-8")

      result = self.run_cmd([sys.executable, str(METRICS_SCRIPT), str(target)])
      self.assertEqual(result.returncode, 1)
      self.assertIn("agent_started_at_utc must be UTC", result.stdout)


if __name__ == "__main__":
  unittest.main()
