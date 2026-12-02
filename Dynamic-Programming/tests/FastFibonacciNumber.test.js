import { fastFibonacci } from '../FastFibonacciNumber'

describe('Testing FastFibonacciNumber (fib contract)', () => {
  const errorCases = ['0', '12', true, 1.5, NaN, Infinity, null, undefined, {}]

  test.each(errorCases)(
    'throws TypeError with explicit message if %p is not an integer',
    (input) => {
      expect(() => {
        fastFibonacci(input)
      }).toThrow(new TypeError('Input should be integer'))
    }
  )

  test('handles smallest supported input (N = 0)', () => {
    expect(fastFibonacci(0)).toBe(0)
  })

  test('handles repeated-value domain boundary (F(1) === F(2) === 1)', () => {
    const first = fastFibonacci(1)
    const second = fastFibonacci(2)
    expect(first).toBe(1)
    expect(second).toBe(1)
    expect(first).toBe(second)
  })

  const fixtureCases = [
    [0, 0],
    [1, 1],
    [2, 1],
    [5, 5],
    [10, 55],
    [25, 75025],
    [40, 102334155]
  ]

  test.each(fixtureCases)(
    'if input is %i it returns %i (zero-based fib)',
    (input, expected) => {
      expect(fastFibonacci(input)).toBe(expected)
    }
  )

  test('matches the full zero-based fixture [0, 1, 2, 5, 10] -> [0, 1, 1, 5, 55]', () => {
    const indices = [0, 1, 2, 5, 10]
    const expected = [0, 1, 1, 5, 55]
    const actual = indices.map((n) => fastFibonacci(n))
    expect(actual).toStrictEqual(expected)
  })

  describe('observable mutation and purity checks', () => {
    test('repeated and interleaved calls do not mutate shared state', () => {
      const sequence = [10, 0, 2, 5, 1, 10]
      const expected = [55, 0, 1, 5, 1, 55]
      const actual = sequence.map((n) => fastFibonacci(n))
      expect(actual).toStrictEqual(expected)
    })

    test('invalid object and array inputs are not mutated when rejected', () => {
      const objInput = { value: 5 }
      const arrInput = [5]

      expect(() => fastFibonacci(objInput)).toThrow(TypeError)
      expect(() => fastFibonacci(arrInput)).toThrow(TypeError)

      expect(objInput).toStrictEqual({ value: 5 })
      expect(arrInput).toStrictEqual([5])
    })

    test('does not mutate standard built-in helpers used by fib', () => {
      const origTrunc = Math.trunc
      const origIsInteger = Number.isInteger

      expect(fastFibonacci(10)).toBe(55)

      expect(Math.trunc).toBe(origTrunc)
      expect(Number.isInteger).toBe(origIsInteger)
    })
  })
})
