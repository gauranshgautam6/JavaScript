# R50-T022: Boundary Contract Record for `IsPowerOfTwo` (`Bit-Manipulation/IsPowerOfTwo.js`)

## 1. Pre-Change Contract Inspection

- **Target file**: `Bit-Manipulation/IsPowerOfTwo.js`
- **Target symbol**: `IsPowerOfTwo` (line 25: `export const IsPowerOfTwo = (n) => { ... }`)
- **Public inputs**:
  - Accepts a single parameter `n` (line 25) with no runtime type guard or thrown exception.
- **Return value**:
  - Returns a boolean (`n > 0 && (n & (n - 1)) === 0`, line 26).
- **Mutation behavior**:
  - Pure evaluation; performs no mutations on inputs, globals, or module state.
- **External dependencies**:
  - None (standard ECMAScript comparison `>`, bitwise `&`, and strict equality `===` only). Runs natively in Node.js and Vitest (not browser-only).
- **Note on header comment vs. implementation**:
  - Lines 17–22 illustrate `8` (`1000 & 0111 = 0000`) as a valid positive power of two.
  - Line 8 notes `except 01 because (2^0 = 1) which is not a power of 2`, whereas `2^0 = 1` is mathematically a power of two and line 26 (`1 > 0 && (1 & 0) === 0`) returns `true`, matching the existing repository test `IsPowerOfTwo(1) === true`.

## 2. Partitioned Boundary Table

| Partition               | Input (`n`)                                | Source Line & Precondition                                       | Independent Expected Output | Baseline / Actual Output | Notes                                                                                   |
| ----------------------- | ------------------------------------------ | ---------------------------------------------------------------- | --------------------------- | ------------------------ | --------------------------------------------------------------------------------------- |
| Valid boundary (below)  | `-8`, `-1`, `0`                            | `Bit-Manipulation/IsPowerOfTwo.js:26` (`n > 0`)                  | `false`                     | `false`                  | Non-positive numbers short-circuit `n > 0` to `false`.                                  |
| Valid boundary (min)    | `1`                                        | `Bit-Manipulation/IsPowerOfTwo.js:26` (`n > 0`, `1 & 0 === 0`)   | `true`                      | `true`                   | Smallest valid positive power-of-two input (`2^0 = 1`).                                 |
| Valid boundary (above)  | `2`, `3`                                   | `Bit-Manipulation/IsPowerOfTwo.js:26` (`n > 0 && (n&(n-1))===0`) | `true`, `false`             | `true`, `false`          | Immediately above smallest valid input (`2^1 = 2` vs `3`).                              |
| Valid interior          | `4`, `8`, `16`, `1024`                     | `Bit-Manipulation/IsPowerOfTwo.js:26` (lines 17–22 example `8`)  | `true`                      | `true`                   | Ordinary positive integer powers of two.                                                |
| Valid interior          | `5`, `6`, `1025`                           | `Bit-Manipulation/IsPowerOfTwo.js:26` (`(n & (n - 1)) === 0`)    | `false`                     | `false`                  | Ordinary positive non-power-of-two integers.                                            |
| Valid boundary (32-bit) | `1073741823`, `1073741824`, `1073741825`   | `Bit-Manipulation/IsPowerOfTwo.js:26` (`&` `ToInt32`)            | `false`, `true`, `false`    | `false`, `true`, `false` | Around largest signed 32-bit positive power of two (`2^30 = 1073741824`).               |
| Valid boundary (sign)   | `2147483647`, `2147483648`, `2147483649`   | `Bit-Manipulation/IsPowerOfTwo.js:26` (`&` `ToInt32`)            | `false`, `true`, `false`    | `false`, `true`, `false` | Around `INT32_MAX` (`2^31 - 1`) and `2^31` (`ToInt32(2^31) === -2^31`).                 |
| Explicitly unsupported  | `1.5`, `'4'`, `NaN`, `Infinity`, `2 ** 32` | `Bit-Manipulation/IsPowerOfTwo.js:25-26` (undefined)             | Undefined (no throw rule)   | N/A (not asserted)       | Source defines no `TypeError`/`RangeError` or `>= 2^32` guard; no rejection rule added. |

Existing supported behavior and the public interface (`export const IsPowerOfTwo`) are preserved without edits to `Bit-Manipulation/IsPowerOfTwo.js`.

## 3. Native Check & Regression Evidence

- Lockfile install command: `npm ci`
- Focused regression test command: `npm test -- Bit-Manipulation/test/IsPowerOfTwo.test.js` (`1` test file passed, `20` tests passed)
- Full repository non-watch test command: `npm test` (executes `vitest run`; `346` test files passed, `11985` tests passed)
- Style check command: `npm run check-style` (`npx prettier . --check`, exit `0`)
- Focused check runner: `python3 work/R50-T022/check.py` (writes `work/R50-T022/results.json` and exits non-zero if any check fails)
- Tool versions: Python `3.14.7`, Node `v26.13.1`, npm `11.20.0`, Vitest `1.2.1`, Prettier `3.0.3`
