# R50-T021: Contract Record for `fib` (`Dynamic-Programming/FastFibonacciNumber.js`)

## 1. Pre-Change Contract Inspection

- **Target file**: `Dynamic-Programming/FastFibonacciNumber.js`
- **Target symbol**: `fib` (module-private recursive helper at lines 10-16), exposed via `fastFibonacci` (lines 18-23, `export { fastFibonacci }`).
- **Public inputs**:
  - `fastFibonacci(N)` accepts a single argument `N`.
  - Validates `Number.isInteger(N)` and throws `TypeError('Input should be integer')` for any non-integer input.
  - `fib(N)` accepts integer `N` and recurses on `Math.trunc(N / 2)` until `N === 0`.
- **Return value & indexing convention**:
  - Zero-based Fibonacci indexing: `fib(0)` returns `[0, 1]`, corresponding to `[F(0), F(1)]`.
  - `fib(N)` uses fast doubling (`c = a * (b * 2 - a)`, `d = a * a + b * b`) and returns `[F(N), F(N + 1)]`.
  - `fastFibonacci(N)` returns `fib(N)[0]`, i.e., `F(N)`.
  - Note on source comment (line 9): the inline comment states `(F(n), F(n-1))`, whereas the actual base case and recurrence return `[F(n), F(n + 1)]` so `fib(N)[0]` evaluates to `F(N)`.
- **Mutation behavior**:
  - Pure computation with no shared/module-level mutable state, no global mutations, and no argument mutations.
  - Each `fib` call allocates fresh 2-element arrays; `fastFibonacci` returns a primitive number.
- **External dependencies**:
  - None (standard ECMAScript built-ins only: `Number.isInteger`, `Math.trunc`, `TypeError`).
  - Runs natively in Node.js and Vitest (not browser-only).

## 2. Independent Expected Results vs. Baseline

Zero-based recurrence: `F(0) = 0`, `F(1) = 1`, `F(n) = F(n - 1) + F(n - 2)` for `n >= 2`.

| Index `N` | Category                  | Independent Expected `F(N)` | `fib(N)` Pair `[F(N), F(N+1)]` | Baseline `fastFibonacci(N)` | Match |
| --------- | ------------------------- | --------------------------- | ------------------------------ | --------------------------- | ----- |
| `0`       | Smallest supported input  | `0`                         | `[0, 1]`                       | `0`                         | Yes   |
| `1`       | Repeated-value boundary 1 | `1`                         | `[1, 1]`                       | `1`                         | Yes   |
| `2`       | Repeated-value boundary 2 | `1`                         | `[1, 2]`                       | `1`                         | Yes   |
| `5`       | Ordinary odd input        | `5`                         | `[5, 8]`                       | `5`                         | Yes   |
| `10`      | Ordinary even input       | `55`                        | `[55, 89]`                     | `55`                        | Yes   |

Baseline `npm test -- FastFibonacciNumber` passed 8/8 existing tests; no defects were found in the zero-based contract, so `Dynamic-Programming/FastFibonacciNumber.js` and its public interface (`export { fastFibonacci }`) are preserved unchanged.

## 3. Native Check & Regression Evidence

- Lockfile install command: `npm ci`
- Focused regression test command: `npm test -- Dynamic-Programming/tests/FastFibonacciNumber.test.js` (`1` test file passed, `22` tests passed)
- Full repository non-watch test command: `npm test` (executes `vitest run`; `346` test files passed, `11984` tests passed)
- Style check command: `npm run check-style` (`npx prettier . --check`, exit `0`)
- Focused check runner: `python3 work/R50-T021/check.py` (writes structured results and tool versions to `work/R50-T021/results.json` and exits non-zero if any check fails)
- Tool versions: Python `3.14.7`, Node `v26.13.1`, npm `11.20.0`, Vitest `1.2.1`, Prettier `3.0.3`
