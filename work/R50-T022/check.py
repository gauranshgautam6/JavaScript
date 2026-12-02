#!/usr/bin/env python3
"""Focused boundary regression runner for R50-T022 (Bit-Manipulation/IsPowerOfTwo.js)."""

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
import { IsPowerOfTwo } from './Bit-Manipulation/IsPowerOfTwo.js'

const boundaryCases = [
  {
    name: 'below_positivity_boundary_negative_8',
    partition: 'valid_boundary_below',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0)',
    input: -8,
    expected: false
  },
  {
    name: 'below_positivity_boundary_negative_1',
    partition: 'valid_boundary_below',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0)',
    input: -1,
    expected: false
  },
  {
    name: 'below_positivity_boundary_zero',
    partition: 'valid_boundary_below',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0)',
    input: 0,
    expected: false
  },
  {
    name: 'smallest_valid_input_1',
    partition: 'valid_boundary_min',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0 && (n & (n - 1)) === 0)',
    input: 1,
    expected: true
  },
  {
    name: 'above_smallest_valid_input_2',
    partition: 'valid_boundary_above',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0 && (n & (n - 1)) === 0)',
    input: 2,
    expected: true
  },
  {
    name: 'above_smallest_valid_input_3',
    partition: 'valid_boundary_above',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 ((n & (n - 1)) === 0)',
    input: 3,
    expected: false
  },
  {
    name: 'ordinary_interior_power_4',
    partition: 'valid_interior',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0 && (n & (n - 1)) === 0)',
    input: 4,
    expected: true
  },
  {
    name: 'ordinary_interior_non_power_5',
    partition: 'valid_interior',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 ((n & (n - 1)) === 0)',
    input: 5,
    expected: false
  },
  {
    name: 'ordinary_interior_power_8',
    partition: 'valid_interior',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:17-22,26 ((n & (n - 1)) === 0)',
    input: 8,
    expected: true
  },
  {
    name: 'ordinary_interior_power_1024',
    partition: 'valid_interior',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (n > 0 && (n & (n - 1)) === 0)',
    input: 1024,
    expected: true
  },
  {
    name: 'ordinary_interior_non_power_1025',
    partition: 'valid_interior',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 ((n & (n - 1)) === 0)',
    input: 1025,
    expected: false
  },
  {
    name: 'below_2_pow_30_boundary',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 1073741823,
    expected: false
  },
  {
    name: 'at_2_pow_30_signed_int32_max_power',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 1073741824,
    expected: true
  },
  {
    name: 'above_2_pow_30_boundary',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 1073741825,
    expected: false
  },
  {
    name: 'below_2_pow_31_int32_max',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 2147483647,
    expected: false
  },
  {
    name: 'at_2_pow_31_toint32_sign_boundary',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 2147483648,
    expected: true
  },
  {
    name: 'above_2_pow_31_boundary',
    partition: 'valid_boundary_32bit',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 bitwise &)',
    input: 2147483649,
    expected: false
  }
]

const boundaryResults = boundaryCases.map((tc) => {
  const actual = IsPowerOfTwo(tc.input)
  const passed = actual === tc.expected
  return { ...tc, actual, passed }
})

const unsupportedDocumented = [
  {
    name: 'non_integer_float',
    partition: 'explicitly_unsupported',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:25-26 (no Number.isInteger guard; undefined)',
    input_example: 1.5
  },
  {
    name: 'non_number_string',
    partition: 'explicitly_unsupported',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:25-26 (no typeof guard; undefined)',
    input_example: '4'
  },
  {
    name: 'above_32bit_integer_wrap',
    partition: 'explicitly_unsupported',
    source_line: 'Bit-Manipulation/IsPowerOfTwo.js:26 (ToInt32 truncates >= 2^32; undefined)',
    input_example: 4294967296
  }
]

process.stdout.write(
  JSON.stringify({
    boundary_checks: boundaryResults,
    unsupported_partitions: unsupportedDocumented
  })
)

if (!boundaryResults.every((r) => r.passed)) {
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
    failures.append(f"Node boundary probe failed (exit {probe.returncode}): {probe.stderr}")

  try:
    probe_data = json.loads(probe.stdout)
  except json.JSONDecodeError as exc:
    print(f"ERROR: Failed to parse Node probe JSON output: {exc}", file=sys.stderr)
    print(probe.stdout, file=sys.stderr)
    print(probe.stderr, file=sys.stderr)
    return 1

  focused_cmd = ["npm", "test", "--", "Bit-Manipulation/test/IsPowerOfTwo.test.js"]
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
      "task": "R50-T022",
      "target": "Bit-Manipulation/IsPowerOfTwo.js",
      "symbol": "IsPowerOfTwo",
      "tool_versions": get_tool_versions(),
      "boundary_checks": probe_data["boundary_checks"],
      "unsupported_partitions": probe_data["unsupported_partitions"],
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

  for check in results["boundary_checks"]:
    status = "PASS" if check["passed"] else "FAIL"
    print(
        f"[{status}] {check['name']} ({check['source_line']}): "
        f"input={check['input']!r} expected={check['expected']!r} actual={check['actual']!r}"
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
