import { rodCut } from '../RodCutting'

/**
 * Independent brute-force reference oracle for small n:
 * enumerates all integer compositions k_1 + ... + k_m = n (k_r >= 1)
 * and takes the maximum profit without using DP memoization or calling rodCut.
 */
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

describe('rodCut contract and cross-check (Dynamic-Programming/RodCutting.js)', () => {
  // Precondition (line 7-8: memo[0] = 0): smallest valid input n = 0
  test('line 7-8 (memo[0] = 0) smallest valid input: ([], 0) returns 0', () => {
    expect(rodCut([], 0)).toBe(0)
  })

  // Precondition (line 6, 10-16): ordinary input from existing fixture
  test('line 6, 10-16 ordinary input: ([1, 5, 8, 9, 10, 17, 17, 20], 8) returns 22', () => {
    expect(rodCut([1, 5, 8, 9, 10, 17, 17, 20], 8)).toBe(22)
  })

  // Minimal reproducible case for line 11 (`Number.MIN_VALUE` vs `-Infinity`)
  test('line 11 (maxVal initialization) minimal zero-price case: ([0], 1) returns 0', () => {
    expect(rodCut([0], 1)).toBe(0)
  })

  // 24 small valid inputs enumerated and cross-checked against literal expected table and oracle
  const smallCases = [
    [[], 0, 0],
    [[0], 1, 0],
    [[3], 1, 3],
    [[0, 0], 2, 0],
    [[0, 5], 2, 5],
    [[2, 3], 2, 4],
    [[1, 5], 2, 5],
    [[1, 2, 1], 3, 3],
    [[0, 0, 0], 3, 0],
    [[2, 5, 7], 3, 7],
    [[1, 5, 8], 3, 8],
    [[3, 5, 8], 3, 9],
    [[0, 2, 4, 5], 4, 5],
    [[1, 5, 8, 9], 4, 10],
    [[2, 3, 7, 8], 4, 9],
    [[5, 4, 3, 2], 4, 20],
    [[1, 1, 1, 1], 4, 4],
    [[0, 0, 0, 0, 0], 5, 0],
    [[5, 4, 3, 2, 1], 5, 25],
    [[1, 5, 8, 9, 10], 5, 13],
    [[2, 5, 7, 8, 10], 5, 12],
    [[1, 3, 8, 9, 11], 5, 11],
    [[1, 5, 4, 2, 1, 11, 19, 12], 8, 20],
    [[3, 5, 8, 8, 10, 16, 14, 19], 8, 24]
  ]

  test.each(smallCases)(
    'line 6, 10-16 cross-check: prices=%j, n=%i returns %i and matches oracle without mutation',
    (prices, n, expected) => {
      const freshInput = [...prices]
      const snapshot = [...prices]
      const oracleExpected = referenceRodCut(freshInput, n)
      expect(oracleExpected).toBe(expected)

      const actual = rodCut(freshInput, n)
      expect(actual).toBe(expected)
      expect(actual).toBe(oracleExpected)
      expect(freshInput).toStrictEqual(snapshot)
    }
  )

  test('line 10-16 fresh equivalent inputs under controlled state produce identical output', () => {
    const first = rodCut([1, 5, 8, 9, 10], 5)
    const second = rodCut([1, 5, 8, 9, 10], 5)
    expect(first).toBe(13)
    expect(second).toBe(first)
  })
})
