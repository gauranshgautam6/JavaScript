# R50-T023: Contract & Cross-Check Record for `rodCut` (`Dynamic-Programming/RodCutting.js`)

## 1. Pre-Change Contract Inspection

- **Target file**: `Dynamic-Programming/RodCutting.js`
- **Target symbol**: `rodCut` (line 6: `export function rodCut(prices, n)`)
- **Public inputs**:
  - `prices`: array of length at least `n`, where `prices[j]` is the price of a rod piece of length `j + 1` (line 13: `prices[j] + memo[i - j - 1]`).
  - `n`: non-negative integer rod length (`n >= 0`, lines 7–10).
- **Return value**:
  - Numeric maximum obtainable profit (`memo[n]`, line 18).
- **Mutation behavior**:
  - Allocates local `memo` array of length `n + 1` (line 7); does not mutate `prices` or any external/global state.
- **External dependencies**:
  - None (standard ECMAScript `Array`, `Math.max`, and numeric literals only). Runs natively in Node.js and Vitest (not browser-only).

## 2. Independent Reference Oracle & Baseline Mismatch

- **Independent oracle**: `referenceRodCut(prices, n)` enumerates every integer composition `k_1 + ... + k_m = n` (`k_r >= 1`) recursively without DP memoization or calling `rodCut`, returning `0` when `n === 0` and the maximum total price across all compositions when `n >= 1`.
- **Minimal reproducible defect found on baseline**:
  - **Minimal case**: `rodCut([0], 1)`
  - **Independent oracle expected output**: `0`
  - **Baseline actual output**: `5e-324` (`Number.MIN_VALUE`)
  - **Root cause**: `Dynamic-Programming/RodCutting.js:11` initialized `let maxVal = Number.MIN_VALUE`. In JavaScript, `Number.MIN_VALUE` is `5e-324` (the smallest positive IEEE-754 float `> 0`), not `-Infinity`. As a result, `Math.max(Number.MIN_VALUE, 0)` evaluated to `5e-324` whenever all valid cuts yielded `0` profit (`[0], 1`; `[0, 0], 2`; `[0, 0, 0], 3`; `[0, 0, 0, 0, 0], 5`).
  - **Fix applied**: Changed line 11 from `let maxVal = Number.MIN_VALUE` to `let maxVal = -Infinity`, preserving the public interface (`export function rodCut(prices, n)`) and all existing positive-price behavior.

## 3. Preconditions & Native Check Evidence

- Line 6 (`export function rodCut(prices, n)`): public function signature and interface.
- Lines 7–8 (`const memo = new Array(n + 1); memo[0] = 0`): establishes smallest valid input `n = 0` returning `0`.
- Lines 10–16 (`for (let i = 1; i <= n; i++)` / `prices[j] + memo[i - j - 1]`): requires `prices.length >= n` and reads `prices` without mutating it.
- Line 11 (`let maxVal = -Infinity`): ensures zero and negative cut totals are not overridden by `Number.MIN_VALUE` (`5e-324`).
- Lockfile install command: `npm ci`
- Focused regression test command: `npm test -- Dynamic-Programming/tests/RodCutting.test.js` (`1` test file passed, `28` tests passed)
- Full repository non-watch test command: `npm test` (executes `vitest run`; `346` test files passed, `11993` tests passed)
- Style check command: `npm run check-style` (`npx prettier . --check`, exit `0`)
- Focused check runner: `python3 work/R50-T023/check.py` (writes `work/R50-T023/results.json` and exits non-zero if any check fails)
- Tool versions: Python `3.14.7`, Node `v26.13.1`, npm `11.20.0`, Vitest `1.2.1`, Prettier `3.0.3`
