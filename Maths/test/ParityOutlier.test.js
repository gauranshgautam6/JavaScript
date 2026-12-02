import { parityOutlier } from '../ParityOutlier'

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
      // Unique odd outlier among >= 2 evens
      const evensLen = randInt(rng, 2, 10)
      const arr = Array.from({ length: evensLen }, makeEven)
      const outlier = makeOdd()
      arr.push(outlier)
      cases.push({ kind: 'unique_odd', arr: shuffleWithRng(arr, rng), outlier })
    } else if (kind === 1) {
      // Unique even outlier among >= 2 odds
      const oddsLen = randInt(rng, 2, 10)
      const arr = Array.from({ length: oddsLen }, makeOdd)
      const outlier = makeEven()
      arr.push(outlier)
      cases.push({
        kind: 'unique_even',
        arr: shuffleWithRng(arr, rng),
        outlier
      })
    } else if (kind === 2) {
      // Smallest numeric-outlier domain: 1 odd + 1 even (line 33 selects odd)
      const odd = makeOdd()
      const even = makeEven()
      const arr = rng() < 0.5 ? [odd, even] : [even, odd]
      cases.push({ kind: 'two_element_tie', arr, outlier: odd })
    } else if (kind === 3) {
      // Uniform parity (all even or all odd) or length <= 1 (line 30 returns null)
      const len = randInt(rng, 0, 8)
      const useEven = rng() < 0.5
      const arr = Array.from({ length: len }, useEven ? makeEven : makeOdd)
      cases.push({ kind: 'no_outlier_uniform', arr, outlier: null })
    } else {
      // Multiple odds and multiple evens (line 31 returns null)
      const oddsLen = randInt(rng, 2, 5)
      const evensLen = randInt(rng, 2, 5)
      const arr = [
        ...Array.from({ length: oddsLen }, makeOdd),
        ...Array.from({ length: evensLen }, makeEven)
      ]
      cases.push({
        kind: 'no_outlier_ambiguous',
        arr: shuffleWithRng(arr, rng),
        outlier: null
      })
    }
  }

  return cases
}

describe('Testing parityOutlier contract and invariants (Maths/ParityOutlier.js)', () => {
  // Existing repository behavior
  it('should return the odd number in an array of even numbers', () => {
    expect(parityOutlier([1, 2, 16, -8848, 5126])).toBe(1)
  })

  it('should return the even number in an array of odd numbers', () => {
    expect(parityOutlier([177, 5, 76, 1919])).toBe(76)
  })

  it('should, if the given array has only an odd and an even number, return the odd outlier', () => {
    expect(parityOutlier([1, 2])).toBe(1)
    expect(parityOutlier([4, 3])).toBe(3)
  })

  it('should return null if the given array is empty, contains only one integer, contains non-integer elements or does not have a parity outlier', () => {
    expect(parityOutlier([])).toBe(null)
    expect(parityOutlier([2])).toBe(null)
    expect(parityOutlier([2, {}, 5, 'GitHub'])).toBe(null)
    expect(parityOutlier([1, 3, 5, 7, 9])).toBe(null)
    expect(parityOutlier([0, 2, 4, 6, 8])).toBe(null)
    expect(parityOutlier([1, 3, 5, 7, 2, 4, 6, 8])).toBe(null)
  })

  // Precondition (line 30): smallest valid array [] returns null
  it('line 30 (oddsCount === 0 || evensCount === 0) smallest valid input [] returns null', () => {
    expect(parityOutlier([])).toBe(null)
  })

  // Precondition (line 33): smallest valid numeric-outlier input [1, 2] returns 1
  it('line 33 (oddsCount === 1 ? odd : even) smallest outlier input [1, 2] returns 1', () => {
    expect(parityOutlier([1, 2])).toBe(1)
  })

  // Precondition (line 7, 19-27, 33): ordinary JSDoc example [1, 3, 5, 8, 9] returns 8
  it('line 7, 19-27, 33 ordinary example [1, 3, 5, 8, 9] returns 8', () => {
    expect(parityOutlier([1, 3, 5, 8, 9])).toBe(8)
  })

  // Precondition (line 15-18): non-integer rejection returns null
  it('line 15-18 (!Number.isInteger) rejects non-integer elements with null without mutating input', () => {
    const input = [2, 1.5, 4]
    const snapshot = [...input]
    expect(parityOutlier(input)).toBe(null)
    expect(input).toStrictEqual(snapshot)
  })

  it('readable fixture invariant: permutation, parity-shift (+1), fresh copy, and non-mutation', () => {
    const base = [1, 3, 5, 8, 9]
    const permuted = [9, 8, 3, 1, 5]
    const shifted = base.map((x) => x + 1)

    const outBase = parityOutlier(base)
    const outFresh = parityOutlier([...base])
    const outPermuted = parityOutlier(permuted)
    const outShifted = parityOutlier(shifted)

    expect(outBase).toBe(8)
    expect(outFresh).toBe(8)
    expect(outPermuted).toBe(8)
    expect(outShifted).toBe(9)
    expect(base).toStrictEqual([1, 3, 5, 8, 9])
  })

  it('property invariant across 120 seeded bounded integer cases (seed 20260421)', () => {
    const seededCases = generateBoundedCases(20260421, 120)
    const permRng = createSeededRng(991177)

    expect(seededCases.length).toBe(120)

    for (const { kind, arr, outlier } of seededCases) {
      const snapshot = [...arr]
      const fresh = [...arr]
      const permuted = shuffleWithRng(arr, permRng)

      const result = parityOutlier(arr)
      const freshResult = parityOutlier(fresh)
      const permutedResult = parityOutlier(permuted)

      // Input array must never be mutated (lines 14-28 read-only iteration)
      expect(arr).toStrictEqual(snapshot)

      // Fresh equivalent inputs and permutations must yield the exact same result
      expect(freshResult).toBe(result)
      expect(permutedResult).toBe(result)

      // Exact expected value & type/shape invariants
      expect(result).toBe(outlier)

      if (outlier === null) {
        expect(result).toBeNull()
      } else {
        expect(Number.isInteger(result)).toBe(true)
        expect(arr.includes(result)).toBe(true)

        if (kind === 'unique_odd' || kind === 'unique_even') {
          const shifted = arr.map((x) => x + 1)
          expect(parityOutlier(shifted)).toBe(result + 1)

          const sameParityCount = arr.filter(
            (x) => Math.abs(x % 2) === Math.abs(result % 2)
          ).length
          expect(sameParityCount).toBe(1)
        }
      }
    }
  })
})
