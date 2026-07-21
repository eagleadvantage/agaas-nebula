#!/usr/bin/env python3
"""
Smoke tests for agbenchmark-ci/scripts/benchmark.py
Tests harness logic, evaluation, CLI structure, and echo agent (no LLM required).
Live LLM tests are skipped without OPENAI_API_KEY.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "benchmark.py"


def run_cmd(args, env=None, timeout=30):
    full_env = {**os.environ, **(env or {})}
    result = subprocess.run(
        [sys.executable, str(SCRIPT)] + args,
        capture_output=True, text=True, timeout=timeout, env=full_env
    )
    return result


class TestBenchmarkCLI(unittest.TestCase):

    def test_help(self):
        result = run_cmd(["--help"])
        self.assertEqual(result.returncode, 0)
        for cmd in ["run", "compare", "baseline", "list-suites"]:
            self.assertIn(cmd, result.stdout)

    def test_list_suites(self):
        result = run_cmd(["list-suites"])
        self.assertEqual(result.returncode, 0)
        for suite in ["routing", "math", "echo_sanity"]:
            self.assertIn(suite, result.stdout)

    def test_run_help(self):
        result = run_cmd(["run", "--help"])
        self.assertEqual(result.returncode, 0)
        for flag in ["--suite", "--task", "--agent", "--model", "--baseline", "--output", "--threshold"]:
            self.assertIn(flag, result.stdout)

    def test_compare_help(self):
        result = run_cmd(["compare", "--help"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("--baseline", result.stdout)
        self.assertIn("--current", result.stdout)


class TestEchoSanity(unittest.TestCase):
    """Tests using the echo agent — no LLM or API key required."""

    def test_echo_inline_task(self):
        """Echo agent should pass an inline task that expects its own content."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            out = f.name
        try:
            result = run_cmd([
                "run",
                "--task", "hello benchmark",
                "--expected", "hello",
                "--agent", "echo",
                "--output", out
            ])
            self.assertEqual(result.returncode, 0)
            data = json.loads(Path(out).read_text())
            self.assertEqual(data["passed"], 1)
            self.assertEqual(data["failed"], 0)
            self.assertAlmostEqual(data["pass_rate"], 1.0)
        finally:
            Path(out).unlink(missing_ok=True)

    def test_echo_builtin_suite(self):
        """Echo agent should pass all tasks in the echo_sanity built-in suite."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            out = f.name
        try:
            result = run_cmd([
                "run",
                "--suite", "echo_sanity",
                "--agent", "echo",
                "--output", out
            ])
            self.assertEqual(result.returncode, 0)
            data = json.loads(Path(out).read_text())
            self.assertEqual(data["suite_name"], "echo_sanity")
            self.assertEqual(data["total_tasks"], 3)
            self.assertEqual(data["passed"], 3)
            self.assertAlmostEqual(data["pass_rate"], 1.0)
        finally:
            Path(out).unlink(missing_ok=True)

    def test_echo_fails_wrong_expected(self):
        """Echo agent should fail a task with wrong expected content."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            out = f.name
        try:
            result = run_cmd([
                "run",
                "--task", "hello world",
                "--expected", "XYZNOTPRESENT",
                "--agent", "echo",
                "--output", out
            ])
            # Should exit 0 (no threshold set) but report a failure
            data = json.loads(Path(out).read_text())
            self.assertEqual(data["failed"], 1)
            self.assertAlmostEqual(data["pass_rate"], 0.0)
        finally:
            Path(out).unlink(missing_ok=True)

    def test_threshold_causes_nonzero_exit(self):
        """Failing to meet threshold should cause non-zero exit code."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            out = f.name
        try:
            result = run_cmd([
                "run",
                "--task", "hello world",
                "--expected", "XYZNOTPRESENT",
                "--agent", "echo",
                "--output", out,
                "--threshold", "1.0"
            ])
            self.assertNotEqual(result.returncode, 0)
        finally:
            Path(out).unlink(missing_ok=True)


class TestCompareCommand(unittest.TestCase):
    """Test the compare command with synthetic baseline/current files."""

    def _write_report(self, path, suite_name, results, pass_rate):
        data = {
            "suite_name": suite_name,
            "pass_rate": pass_rate,
            "results": results
        }
        Path(path).write_text(json.dumps(data))

    def test_compare_detects_regression(self):
        """Compare should detect when a previously passing task now fails."""
        with tempfile.TemporaryDirectory() as tmpdir:
            baseline = os.path.join(tmpdir, "baseline.json")
            current = os.path.join(tmpdir, "current.json")
            self._write_report(baseline, "test", [
                {"task_id": "task_1", "passed": True},
                {"task_id": "task_2", "passed": True},
            ], 1.0)
            self._write_report(current, "test", [
                {"task_id": "task_1", "passed": True},
                {"task_id": "task_2", "passed": False},
            ], 0.5)
            result = run_cmd(["compare", "--baseline", baseline, "--current", current])
            self.assertEqual(result.returncode, 0)
            self.assertIn("REGRESSION", result.stdout.upper())
            self.assertIn("task_2", result.stdout)

    def test_compare_detects_improvement(self):
        """Compare should detect when a previously failing task now passes."""
        with tempfile.TemporaryDirectory() as tmpdir:
            baseline = os.path.join(tmpdir, "baseline.json")
            current = os.path.join(tmpdir, "current.json")
            self._write_report(baseline, "test", [
                {"task_id": "task_1", "passed": False},
            ], 0.0)
            self._write_report(current, "test", [
                {"task_id": "task_1", "passed": True},
            ], 1.0)
            result = run_cmd(["compare", "--baseline", baseline, "--current", current])
            self.assertEqual(result.returncode, 0)
            self.assertIn("improvement", result.stdout.lower())

    def test_baseline_command(self):
        """Baseline command should copy results to a new baseline file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            results = os.path.join(tmpdir, "results.json")
            baseline_out = os.path.join(tmpdir, "baseline.json")
            Path(results).write_text(json.dumps({"suite_name": "test", "pass_rate": 0.9}))
            result = run_cmd(["baseline", "--results", results, "--output", baseline_out])
            self.assertEqual(result.returncode, 0)
            self.assertTrue(Path(baseline_out).exists())
            data = json.loads(Path(baseline_out).read_text())
            self.assertEqual(data["suite_name"], "test")


class TestCustomSuiteFile(unittest.TestCase):
    """Test running a custom suite from a JSON file."""

    def test_custom_suite_echo(self):
        """Custom suite file should work with echo agent."""
        suite = {
            "name": "custom_test",
            "tasks": [
                {"id": "t1", "task": "apple banana", "expected_contains": ["apple"], "tags": []},
                {"id": "t2", "task": "cat dog", "expected_contains": ["cat"], "tags": []},
            ]
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            suite_file = os.path.join(tmpdir, "suite.json")
            out_file = os.path.join(tmpdir, "results.json")
            Path(suite_file).write_text(json.dumps(suite))
            result = run_cmd([
                "run", "--suite", suite_file,
                "--agent", "echo",
                "--output", out_file
            ])
            self.assertEqual(result.returncode, 0)
            data = json.loads(Path(out_file).read_text())
            self.assertEqual(data["suite_name"], "custom_test")
            self.assertEqual(data["total_tasks"], 2)
            self.assertEqual(data["passed"], 2)


@unittest.skipUnless(os.environ.get("OPENAI_API_KEY"), "Requires OPENAI_API_KEY")
class TestLiveLLMBenchmark(unittest.TestCase):
    """Live LLM benchmark tests — only run when OPENAI_API_KEY is set."""

    def test_math_suite_llm(self):
        """LLM should pass the math sanity suite."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            out = f.name
        try:
            result = run_cmd([
                "run", "--suite", "math",
                "--agent", "llm",
                "--output", out
            ], timeout=120)
            self.assertEqual(result.returncode, 0)
            data = json.loads(Path(out).read_text())
            self.assertGreaterEqual(data["pass_rate"], 0.8)
        finally:
            Path(out).unlink(missing_ok=True)


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestBenchmarkCLI))
    suite.addTests(loader.loadTestsFromTestCase(TestEchoSanity))
    suite.addTests(loader.loadTestsFromTestCase(TestCompareCommand))
    suite.addTests(loader.loadTestsFromTestCase(TestCustomSuiteFile))
    suite.addTests(loader.loadTestsFromTestCase(TestLiveLLMBenchmark))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
