import { IsPowerOfTwo } from '../IsPowerOfTwo'

describe('IsPowerOfTwo contract and boundaries (Bit-Manipulation/IsPowerOfTwo.js)', () => {
  // Precondition (line 26: `n > 0`): lower positivity boundary
  test.each([
    [-8, false],
    [-1, false],
    [0, false]
  ])('line 26 (n > 0) below boundary: %i returns %s', (input, expected) => {
    expect(IsPowerOfTwo(input)).toBe(expected)
  })

  test('line 26 (n > 0) smallest valid input: 1 returns true', () => {
    expect(IsPowerOfTwo(1)).toBe(true)
  })

  test.each([
    [2, true],
    [3, false]
  ])(
    'line 26 (n > 0) just above smallest valid input: %i returns %s',
    (input, expected) => {
      expect(IsPowerOfTwo(input)).toBe(expected)
    }
  )

  // Precondition (line 26: `n > 0 && (n & (n - 1)) === 0`): ordinary valid interior
  test.each([
    [4, true],
    [5, false],
    [6, false],
    [8, true],
    [16, true],
    [1024, true],
    [1025, false]
  ])(
    'line 26 ((n & (n - 1)) === 0) valid interior: %i returns %s',
    (input, expected) => {
      expect(IsPowerOfTwo(input)).toBe(expected)
    }
  )

  // Precondition (line 26: bitwise `&` ToInt32 semantics): 32-bit boundary sides
  test.each([
    [1073741823, false],
    [1073741824, true],
    [1073741825, false],
    [2147483647, false],
    [2147483648, true],
    [2147483649, false]
  ])(
    'line 26 (32-bit ToInt32 bitwise boundary): %i returns %s',
    (input, expected) => {
      expect(IsPowerOfTwo(input)).toBe(expected)
    }
  )

  test('pure evaluation: repeated boundary and interior calls stay deterministic', () => {
    const inputs = [0, 1, 2, 4, 8, 1024, 1025, 1]
    const expected = [false, true, true, true, true, true, false, true]
    expect(inputs.map((n) => IsPowerOfTwo(n))).toStrictEqual(expected)
  })
})
