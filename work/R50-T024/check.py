#!/usr/bin/env python3
"""Focused invariant runner for R50-T024 (Maths/ParityOutlier.js)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
RESULTS_PATH = OUT_DIR / "results.json"

NODE_PROBE_TEMPLATE = r"""
import { parityOutlier } from '__TARGET_URL__'

function createSeededRng(seed) {
  let state = seed >>> 0
  return () => {
    state = (state + 0x6d2b79f5) >>> 0
    let t = Math.imul(state ^ (state >>> 15), 1 | state)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

function randInt(rng, min, max) {
  return Math.floor(rng() * (max - min + 1)) + min
}

function shuffleWithRng(items, rng) {
  const copy = [...items]
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

function generateBoundedCases(seed, count) {
  const rng = createSeededRng(seed)
  const cases = []
  for (let i = 0; i < count; i++) {
    const kind = i % 5
    const makeEven = () => randInt(rng, -500, 500) * 2
    const makeOdd = () => randInt(rng, -500, 500) * 2 + 1
    if (kind === 0) {
      const arr = Array.from({ length: randInt(rng, 2, 10) }, makeEven)
      const outlier = makeOdd()
      arr.push(outlier)
      cases.push({ kind: 'unique_odd', arr: shuffleWithRng(arr, rng), outlier })
    } else if (kind === 1) {
      const arr = Array.from({ length: randInt(rng, 2, 10) }, makeOdd)
      const outlier = makeEven()
      arr.push(outlier)
      cases.push({ kind: 'unique_even', arr: shuffleWithRng(arr, rng), outlier })
    } else if (kind === 2) {
      const odd = makeOdd()
      const even = makeEven()
      cases.push({
        kind: 'two_element_tie',
        arr: rng() < 0.5 ? [odd, even] : [even, odd],
        outlier: odd
      })
    } else if (kind === 3) {
      const len = randInt(rng, 0, 8)
      const useEven = rng() < 0.5
      const arr = Array.from({ length: len }, useEven ? makeEven : makeOdd)
      cases.push({ kind: 'no_outlier_uniform', arr, outlier: null })
    } else {
      const arr = [
        ...Array.from({ length: randInt(rng, 2, 5) }, makeOdd),
        ...Array.from({ length: randInt(rng, 2, 5) }, makeEven)
      ]
      cases.push({ kind: 'no_outlier_ambiguous', arr: shuffleWithRng(arr, rng), outlier: null })
    }
  }
  return cases
}

const fixtureChecks = [
  {
    name: 'smallest_valid_empty',
    source_line: 'Maths/ParityOutlier.js:30 (oddsCount === 0 || evensCount === 0)',
    input: [],
    expected: null
  },
  {
    name: 'smallest_numeric_outlier_pair',
    source_line: 'Maths/ParityOutlier.js:33 (oddsCount === 1 ? odd : even)',
    input: [1, 2],
    expected: 1
  },
  {
    name: 'ordinary_jsdoc_example',
    source_line: 'Maths/ParityOutlier.js:7,19-27,33',
    input: [1, 3, 5, 8, 9],
    expected: 8
  },
  {
    name: 'non_integer_rejection',
    source_line: 'Maths/ParityOutlier.js:15-18 (!Number.isInteger)',
    input: [2, 1.5, 4],
    expected: null
  }
].map((tc) => {
  const snapshot = [...tc.input]
  const actual = parityOutlier(tc.input)
  const unmutated = JSON.stringify(tc.input) === JSON.stringify(snapshot)
  return {
    ...tc,
    actual,
    input_unmutated: unmutated,
    passed: actual === tc.expected && unmutated
  }
})

const seededCases = generateBoundedCases(20260421, 120)
const permRng = createSeededRng(991177)
let seededPassedCount = 0
let firstFailure = null

for (let idx = 0; idx < seededCases.length; idx++) {
  const { kind, arr, outlier } = seededCases[idx]
  const snapshot = [...arr]
  const fresh = [...arr]
  const permuted = shuffleWithRng(arr, permRng)

  const result = parityOutlier(arr)
  const freshResult = parityOutlier(fresh)
  const permutedResult = parityOutlier(permuted)

  const unmutated = JSON.stringify(arr) === JSON.stringify(snapshot)
  let shiftOk = true
  let membershipOk = true
  if (outlier !== null) {
    membershipOk = Number.isInteger(result) && arr.includes(result)
    if (kind === 'unique_odd' || kind === 'unique_even') {
      const shifted = parityOutlier(arr.map((x) => x + 1))
      const sameParityCount = arr.filter(
        (x) => Math.abs(x % 2) === Math.abs(result % 2)
      ).length
      shiftOk = shifted === result + 1 && sameParityCount === 1
    }
  }

  const ok =
    unmutated &&
    freshResult === result &&
    permutedResult === result &&
    result === outlier &&
    membershipOk &&
    shiftOk

  if (ok) {
    seededPassedCount++
  } else if (!firstFailure) {
    firstFailure = { index: idx, kind, arr, expected: outlier, actual: result }
  }
}

const summary = {
  fixture_checks: fixtureChecks,
  seeded_property_check: {
    seed: 20260421,
    total_cases: seededCases.length,
    passed_cases: seededPassedCount,
    first_failure: firstFailure,
    passed: seededPassedCount === seededCases.length
  }
}

process.stdout.write(JSON.stringify(summary))
if (!fixtureChecks.every((c) => c.passed) || seededPassedCount !== seededCases.length) {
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


def to_file_url(path: Path) -> str:
  return "file://" + quote(str(path.resolve()))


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


def verify_broken_copy_fails() -> dict[str, object]:
  source_text = (REPO_ROOT / "Maths" / "ParityOutlier.js").read_text(encoding="utf-8")
  broken_text = source_text.replace(
      "return oddsCount === 1 ? odd : even",
      "return even",
  )
  if broken_text == source_text:
    return {"passed": False, "reason": "Failed to mutate temporary copy"}

  with tempfile.TemporaryDirectory() as tmpdir:
    broken_path = Path(tmpdir) / "ParityOutlier.broken.mjs"
    broken_path.write_text(broken_text, encoding="utf-8")
    probe_src = NODE_PROBE_TEMPLATE.replace("__TARGET_URL__", to_file_url(broken_path))
    broken_proc = run_cmd(["node", "--input-type=module", "-e", probe_src])
    return {
        "mutation": "replaced `return oddsCount === 1 ? odd : even` with `return even`",
        "exit_code": broken_proc.returncode,
        "failed_as_expected": broken_proc.returncode != 0,
        "passed": broken_proc.returncode != 0,
    }


def main() -> int:
  failures: list[str] = []

  target_url = to_file_url(REPO_ROOT / "Maths" / "ParityOutlier.js")
  probe_src = NODE_PROBE_TEMPLATE.replace("__TARGET_URL__", target_url)
  probe = run_cmd(["node", "--input-type=module", "-e", probe_src])
  if probe.returncode != 0:
    failures.append(f"Node invariant probe failed (exit {probe.returncode}): {probe.stderr}")

  try:
    probe_data = json.loads(probe.stdout)
  except json.JSONDecodeError as exc:
    print(f"ERROR: Failed to parse Node probe JSON output: {exc}", file=sys.stderr)
    print(probe.stdout, file=sys.stderr)
    print(probe.stderr, file=sys.stderr)
    return 1

  mutation_probe = verify_broken_copy_fails()
  if not mutation_probe["passed"]:
    failures.append("Deliberately broken temporary copy did not fail invariant check")

  focused_cmd = ["npm", "test", "--", "Maths/test/ParityOutlier.test.js"]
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
      "task": "R50-T024",
      "target": "Maths/ParityOutlier.js",
      "symbol": "parityOutlier",
      "tool_versions": get_tool_versions(),
      "fixture_checks": probe_data["fixture_checks"],
      "seeded_property_check": probe_data["seeded_property_check"],
      "broken_invariant_probe": mutation_probe,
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
        f"[{status}] {check['name']} ({check['source_line']}): "
        f"input={check['input']!r} expected={check['expected']!r} actual={check['actual']!r}"
    )

  prop = results["seeded_property_check"]
  print(
      f"[{'PASS' if prop['passed'] else 'FAIL'}] seeded_property_check "
      f"(seed={prop['seed']}): {prop['passed_cases']}/{prop['total_cases']} passed"
  )
  print(
      f"[{'PASS' if mutation_probe['passed'] else 'FAIL'}] broken_invariant_probe: "
      f"exit={mutation_probe.get('exit_code')} failed_as_expected={mutation_probe.get('failed_as_expected')}"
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
