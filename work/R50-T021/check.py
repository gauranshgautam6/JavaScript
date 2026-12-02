#!/usr/bin/env python3
"""Focused regression runner for R50-T021 (Dynamic-Programming/FastFibonacciNumber.js)."""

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
import { fastFibonacci } from './Dynamic-Programming/FastFibonacciNumber.js'

const fixtureCases = [
  { name: 'smallest_supported_input_0', category: 'smallest_supported', input: 0, expected: 0 },
  { name: 'repeated_value_boundary_1', category: 'repeated_value_boundary', input: 1, expected: 1 },
  { name: 'repeated_value_boundary_2', category: 'repeated_value_boundary', input: 2, expected: 1 },
  { name: 'ordinary_input_5', category: 'ordinary_input', input: 5, expected: 5 },
  { name: 'ordinary_input_10', category: 'ordinary_input', input: 10, expected: 55 }
]

const fixtureResults = fixtureCases.map((tc) => {
  const actual = fastFibonacci(tc.input)
  const passed = actual === tc.expected
  return { ...tc, actual, passed }
})

const boundaryEqual = fastFibonacci(1) === fastFibonacci(2)
fixtureResults.push({
  name: 'repeated_value_equality_f1_eq_f2',
  category: 'repeated_value_boundary',
  input: [1, 2],
  expected: true,
  actual: boundaryEqual,
  passed: boundaryEqual === true
})

let invalidErrorMessage = null
try {
  fastFibonacci(1.5)
} catch (err) {
  invalidErrorMessage = `${err.name}: ${err.message}`
}
fixtureResults.push({
  name: 'non_integer_float_throws_type_error',
  category: 'domain_boundary',
  input: 1.5,
  expected: 'TypeError: Input should be integer',
  actual: invalidErrorMessage,
  passed: invalidErrorMessage === 'TypeError: Input should be integer'
})

const sequence = [10, 0, 2, 5, 1, 10]
const expectedSequence = [55, 0, 1, 5, 1, 55]
const actualSequence = sequence.map((n) => fastFibonacci(n))
const sequencePassed =
  actualSequence.length === expectedSequence.length &&
  actualSequence.every((val, idx) => val === expectedSequence[idx])

const objInput = { value: 5 }
let objThrew = false
try {
  fastFibonacci(objInput)
} catch (err) {
  objThrew = err instanceof TypeError
}
const objUnmutated = objThrew && JSON.stringify(objInput) === JSON.stringify({ value: 5 })

const arrInput = [5]
let arrThrew = false
try {
  fastFibonacci(arrInput)
} catch (err) {
  arrThrew = err instanceof TypeError
}
const arrUnmutated = arrThrew && JSON.stringify(arrInput) === JSON.stringify([5])

const mutationResults = [
  {
    name: 'repeated_interleaved_calls_no_state_leakage',
    input: sequence,
    expected: expectedSequence,
    actual: actualSequence,
    passed: sequencePassed
  },
  {
    name: 'rejected_object_input_unmutated',
    input: { value: 5 },
    expected: { threwTypeError: true, after: { value: 5 } },
    actual: { threwTypeError: objThrew, after: objInput },
    passed: objUnmutated
  },
  {
    name: 'rejected_array_input_unmutated',
    input: [5],
    expected: { threwTypeError: true, after: [5] },
    actual: { threwTypeError: arrThrew, after: arrInput },
    passed: arrUnmutated
  }
]

const report = {
  fixture_checks: fixtureResults,
  mutation_checks: mutationResults
}

process.stdout.write(JSON.stringify(report))
if (
  !fixtureResults.every((r) => r.passed) ||
  !mutationResults.every((r) => r.passed)
) {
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
  node_ver = run_cmd(["node", "--version"]).stdout.strip()
  npm_ver = run_cmd(["npm", "--version"]).stdout.strip()
  vitest_ver = run_cmd(["npx", "vitest", "--version"]).stdout.strip()
  prettier_ver = run_cmd(["npx", "prettier", "--version"]).stdout.strip()
  return {
      "python": sys.version.split()[0],
      "node": node_ver,
      "npm": npm_ver,
      "vitest": vitest_ver,
      "prettier": prettier_ver,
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
    failures.append(f"Node contract probe failed (exit {probe.returncode}): {probe.stderr}")

  try:
    probe_data = json.loads(probe.stdout)
  except json.JSONDecodeError as exc:
    print(f"ERROR: Failed to parse Node probe JSON output: {exc}", file=sys.stderr)
    print(probe.stdout, file=sys.stderr)
    print(probe.stderr, file=sys.stderr)
    return 1

  focused_cmd = ["npm", "test", "--", "Dynamic-Programming/tests/FastFibonacciNumber.test.js"]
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
      "task": "R50-T021",
      "target": "Dynamic-Programming/FastFibonacciNumber.js",
      "symbol": "fib (via fastFibonacci)",
      "tool_versions": get_tool_versions(),
      "fixture_checks": probe_data["fixture_checks"],
      "mutation_checks": probe_data["mutation_checks"],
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

  for check in results["fixture_checks"]:
    status = "PASS" if check["passed"] else "FAIL"
    print(
        f"[{status}] {check['name']}: input={check['input']!r} "
        f"expected={check['expected']!r} actual={check['actual']!r}"
    )

  for check in results["mutation_checks"]:
    status = "PASS" if check["passed"] else "FAIL"
    print(
        f"[{status}] {check['name']}: input={check['input']!r} "
        f"expected={check['expected']!r} actual={check['actual']!r}"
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
