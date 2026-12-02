# R50-T024: Contract & Invariant Record for `parityOutlier` (`Maths/ParityOutlier.js`)

## 1. Pre-Change Contract Inspection

- **Target file**: `Maths/ParityOutlier.js`
- **Target symbol**: `parityOutlier` (line 9: `const parityOutlier = (integers) => { ... }`, line 36: `export { parityOutlier }`)
- **Public inputs**:
  - `integers`: array/iterable of integers (line 14: `for (const e of integers)`).
  - Non-integer guard (lines 15–18): `if (!Number.isInteger(e)) return null`.
- **Return value & preconditions**:
  - Lines 30: `if (oddsCount === 0 || evensCount === 0) return null` (empty array `[]`, single-element `[x]`, all-even, or all-odd arrays return `null`).
  - Line 31: `if (oddsCount > 1 && evensCount > 1) return null` (ambiguous parity counts return `null`).
  - Line 33: `return oddsCount === 1 ? odd : even` (returns the unique odd outlier if `oddsCount === 1`, including the 2-element tie `[odd, even]`, else the unique even outlier).
- **Mutation behavior**:
  - Pure read-only iteration (`for (const e of integers)` on line 14); does not mutate `integers` or any external/global state.
- **External dependencies**:
  - None (standard ECMAScript `Number.isInteger` only). Runs natively in Node.js and Vitest (not browser-only).

## 2. Invariant & Fixture Verification

- **Fixture examples**:
  - Smallest valid input (`[]`): expected `null` (line 30: `oddsCount === 0 || evensCount === 0`).
  - Smallest numeric-outlier input (`[1, 2]`): expected `1` (line 33: `oddsCount === 1 ? odd : even`).
  - Ordinary JSDoc example (`[1, 3, 5, 8, 9]`): expected `8` (lines 7, 19–27, 33).
  - Non-integer input (`[2, 1.5, 4]`): expected `null` without input mutation (lines 15–18).
- **Justified property invariants (tested over 120 fixed-seed cases, seed `20260421`)**:
  - **Input non-mutation & fresh equivalence**: `parityOutlier(arr)` never mutates `arr`, and `parityOutlier([...arr]) === parityOutlier(arr)`.
  - **Permutation invariance**: any permutation of `arr` yields the exact same output (`null` or the unique outlier).
  - **Outlier membership & uniqueness**: whenever `arr` has a unique outlier (`unique_odd` or `unique_even`), `parityOutlier(arr)` is an integer element of `arr` whose parity occurs exactly once in `arr`.
  - **Parity-shift invariance (`+1`)**: for arrays with a unique outlier (`length >= 3`), shifting every element by `+1` flips all parities, so `parityOutlier(arr.map(x => x + 1)) === parityOutlier(arr) + 1`.
- Existing supported behavior and public interface (`export { parityOutlier }`) are preserved unchanged; deliberate invariant breakage in a temporary copy is verified by `work/R50-T024/check.py` to fail non-zero.

## 3. Native Check & Regression Evidence

- Lockfile install command: `npm ci`
- Focused regression test command: `npm test -- Maths/test/ParityOutlier.test.js` (`1` test file passed, `10` tests passed)
- Full repository non-watch test command: `npm test` (executes `vitest run`; `346` test files passed, `11976` tests passed)
- Style check command: `npm run check-style` (`npx prettier . --check`, exit `0`)
- Focused check runner: `python3 work/R50-T024/check.py` (writes `work/R50-T024/results.json` and exits non-zero if any check fails)
- Tool versions: Python `3.14.7`, Node `v26.13.1`, npm `11.20.0`, Vitest `1.2.1`, Prettier `3.0.3`
