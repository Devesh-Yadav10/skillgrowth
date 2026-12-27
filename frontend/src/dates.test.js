import { describe, expect, it } from 'vitest'
import { localDateString } from './dates.js'

describe('localDateString', () => {
  it('uses the local calendar date, not the UTC one', () => {
    // 00:30 local time: toISOString() would give the previous day east of UTC.
    const d = new Date(2026, 0, 2, 0, 30)
    expect(localDateString(d)).toBe('2026-01-02')
  })

  it('zero-pads month and day', () => {
    expect(localDateString(new Date(2026, 8, 5, 12))).toBe('2026-09-05')
  })
})
