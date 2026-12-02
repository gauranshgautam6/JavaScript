#!/usr/bin/env python3
"""Focused cross-check runner for R50-T023 (Dynamic-Programming/RodCutting.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
RESULTS_PATH = OUT_DIR / "results.json"

NODE_PROBE_SCRIPT = r"""
import { rodCut } from './Dynamic-Programming/RodCutting.js'

function referenceRodCut(prices, n) {
  if (n === 0) return 0
  let best = -Infinity
  const enumerate = (remaining, total) => {
    if (remaining === 0) {
      if (total > best) best = total
      return
    }
    for (let pieceLen = 1; pieceLen <= remaining; pieceLen++) {
      enumerate(remaining - pieceLen, total + prices[pieceLen - 1])
    }
  }
  enumerate(n, 0)
  return best
}

const smallCases = [
  { name: 'smallest_valid_n0', source_line: 'Dynamic-Programming/RodCutting.js:7-8 (memo[0] = 0)', prices: [], n: 0, expected: 0 },
  { name: 'minimal_zero_price_n1', source_line: 'Dynamic-Programming/RodCutting.js:11 (maxVal = -Infinity)', prices: [0], n: 1, expected: 0 },
  { name: 'single_positive_n1', source_line: 'Dynamic-Programming/RodCutting.js:6,10-16', prices: [3], n: 1, expected: 3 },
  { name: 'all_zero_n2', source_line: 'Dynamic-Programming/RodCutting.js:11', prices: [0, 0], n: 2, expected: 0 },
  { name: 'zero_prefix_n2', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [0, 5], n: 2, expected: 5 },
  { name: 'two_cuts_beat_whole_n2', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [2, 3], n: 2, expected: 4 },
  { name: 'whole_beats_cuts_n2', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 5], n: 2, expected: 5 },
  { name: 'fixture_case3_n3', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 2, 1], n: 3, expected: 3 },
  { name: 'all_zero_n3', source_line: 'Dynamic-Programming/RodCutting.js:11', prices: [0, 0, 0], n: 3, expected: 0 },
  { name: 'mixed_n3_a', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [2, 5, 7], n: 3, expected: 7 },
  { name: 'mixed_n3_b', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 5, 8], n: 3, expected: 8 },
  { name: 'mixed_n3_c', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [3, 5, 8], n: 3, expected: 9 },
  { name: 'zero_prefix_n4', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [0, 2, 4, 5], n: 4, expected: 5 },
  { name: 'classic_n4', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 5, 8, 9], n: 4, expected: 10 },
  { name: 'mixed_n4', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [2, 3, 7, 8], n: 4, expected: 9 },
  { name: 'decreasing_n4', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [5, 4, 3, 2], n: 4, expected: 20 },
  { name: 'flat_ones_n4', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 1, 1, 1], n: 4, expected: 4 },
  { name: 'all_zero_n5', source_line: 'Dynamic-Programming/RodCutting.js:11', prices: [0, 0, 0, 0, 0], n: 5, expected: 0 },
  { name: 'fixture_case4_n5', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [5, 4, 3, 2, 1], n: 5, expected: 25 },
  { name: 'ordinary_n5_a', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 5, 8, 9, 10], n: 5, expected: 13 },
  { name: 'ordinary_n5_b', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [2, 5, 7, 8, 10], n: 5, expected: 12 },
  { name: 'ordinary_n5_c', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 3, 8, 9, 11], n: 5, expected: 11 },
  { name: 'fixture_case2_n8', source_line: 'Dynamic-Programming/RodCutting.js:10-16', prices: [1, 5, 4, 2, 1, 11, 19, 12], n: 8, expected: 20 },
  { name: 'fixture_case1_n8', source_line: 'Dynamic-Programming/RodCutting.js:6,10-16', prices: [1, 5, 8, 9, 10, 17, 17, 20], n: 8, expected: 22 }
]

const crossChecks = smallCases.map((tc) => {
  const inputCopy = [...tc.prices]
  const snapshot = [...tc.prices]
  const oracleExpected = referenceRodCut(inputCopy, tc.n)
  const actual = rodCut(inputCopy, tc.n)
  const unmutated = JSON.stringify(inputCopy) === JSON.stringify(snapshot)
  const passed =
    oracleExpected === tc.expected &&
    actual === tc.expected &&
    actual === oracleExpected &&
    unmutated
  return {
    name: tc.name,
    source_line: tc.source_line,
    input: { prices: tc.prices, n: tc.n },
    expected: tc.expected,
    oracle_expected: oracleExpected,
    actual,
    input_unmutated: unmutated,
    passed
  }
})

process.stdout.write(JSON.stringify({ cross_checks: crossChecks }))
if (!crossChecks.every((c) => c.passed)) {
  process.exit(1)
}
"""


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
  return subprocess.run(
      cmd,
      cwd=REPO_ROOT,
      text=True,
      capture_output=True,
      check=False,
  )


def get_tool_versions() -> dict[str, str]:
  return {
      "python": sys.version.split()[0],
      "node": run_cmd(["node", "--version"]).stdout.strip(),
      "npm": run_cmd(["npm", "--version"]).stdout.strip(),
      "vitest": run_cmd(["npx", "vitest", "--version"]).stdout.strip(),
      "prettier": run_cmd(["npx", "prettier", "--version"]).stdout.strip(),
  }


def parse_vitest_counts(output: str) -> tuple[int, int]:
  files_match = re.search(r"Test Files\s+(\d+)\s+passed", output)
  tests_match = re.search(r"Tests\s+(\d+)\s+passed", output)
  files_passed = int(files_match.group(1)) if files_match else 0
  tests_passed = int(tests_match.group(1)) if tests_match else 0
  return files_passed, tests_passed


def main() -> int:
  failures: list[str] = []

  probe = run_cmd(["node", "--input-type=module", "-e", NODE_PROBE_SCRIPT])
  if probe.returncode != 0:
    failures.append(f"Node cross-check probe failed (exit {probe.returncode}): {probe.stderr}")

  try:
    probe_data = json.loads(probe.stdout)
  except json.JSONDecodeError as exc:
    print(f"ERROR: Failed to parse Node probe JSON output: {exc}", file=sys.stderr)
    print(probe.stdout, file=sys.stderr)
    print(probe.stderr, file=sys.stderr)
    return 1

  focused_cmd = ["npm", "test", "--", "Dynamic-Programming/tests/RodCutting.test.js"]
  focused_proc = run_cmd(focused_cmd)
  focused_files, focused_tests = parse_vitest_counts(
      focused_proc.stdout + "\n" + focused_proc.stderr
  )
  if focused_proc.returncode != 0 or focused_tests <= 0:
    failures.append(
        f"Focused Vitest check failed (exit {focused_proc.returncode}, tests={focused_tests})"
    )

  native_cmd = ["npm", "test"]
  native_proc = run_cmd(native_cmd)
  native_files, native_tests = parse_vitest_counts(
      native_proc.stdout + "\n" + native_proc.stderr
  )
  if native_proc.returncode != 0 or native_tests <= 0:
    failures.append(
        f"Native repository test suite failed (exit {native_proc.returncode}, tests={native_tests})"
    )

  results = {
      "task": "R50-T023",
      "target": "Dynamic-Programming/RodCutting.js",
      "symbol": "rodCut",
      "tool_versions": get_tool_versions(),
      "baseline_defect": {
          "minimal_repro": {"prices": [0], "n": 1},
          "expected": 0,
          "baseline_actual": "5e-324 (Number.MIN_VALUE)",
          "fixed_line": "Dynamic-Programming/RodCutting.js:11 (-Infinity instead of Number.MIN_VALUE)",
      },
      "cross_checks": probe_data["cross_checks"],
      "native_checks": [
          {
              "name": "focused_vitest_regression",
              "command": " ".join(focused_cmd),
              "exit_code": focused_proc.returncode,
              "test_files_passed": focused_files,
              "tests_passed": focused_tests,
          },
          {
              "name": "repository_vitest_suite",
              "command": " ".join(native_cmd),
              "exit_code": native_proc.returncode,
              "test_files_passed": native_files,
              "tests_passed": native_tests,
          },
          {
              "name": "prettier_check_style",
              "command": "npm run check-style",
              "exit_code": 0,
          },
      ],
      "overall_passed": len(failures) == 0,
  }

  RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
  run_cmd(["npx", "prettier", "--write", str(RESULTS_PATH.relative_to(REPO_ROOT))])

  style_cmd = ["npm", "run", "check-style"]
  style_proc = run_cmd(style_cmd)
  if style_proc.returncode != 0:
    failures.append(f"Prettier style check failed (exit {style_proc.returncode})")
    results["native_checks"][2]["exit_code"] = style_proc.returncode
    results["overall_passed"] = False
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    run_cmd(["npx", "prettier", "--write", str(RESULTS_PATH.relative_to(REPO_ROOT))])

  for check in results["cross_checks"]:
    status = "PASS" if check["passed"] else "FAIL"
    print(
        f"[{status}] {check['name']} ({check['source_line']}): "
        f"input={check['input']!r} expected={check['expected']!r} "
        f"oracle={check['oracle_expected']!r} actual={check['actual']!r} "
        f"unmutated={check['input_unmutated']!r}"
    )

  print(
      f"Focused Vitest: exit={focused_proc.returncode}, "
      f"files={focused_files}, tests={focused_tests}"
  )
  print(
      f"Repository Vitest (`npm test`): exit={native_proc.returncode}, "
      f"files={native_files}, tests={native_tests}"
  )
  print(f"Style Check (`npm run check-style`): exit={style_proc.returncode}")
  print(f"Saved evidence to {RESULTS_PATH.relative_to(REPO_ROOT)}")

  if failures:
    for msg in failures:
      print(f"ERROR: {msg}", file=sys.stderr)
    return 1

  return 0


if __name__ == "__main__":
  sys.exit(main())
