import { describe, expect, it } from 'vitest'

import { pickInitialLocale } from './i18n'

describe('pickInitialLocale', () => {
  it('keeps a saved preference regardless of the browser language', () => {
    expect(pickInitialLocale('en', ['ja-JP'])).toBe('en')
    expect(pickInitialLocale('ja', ['en-US'])).toBe('ja')
  })

  it('picks Japanese on first run when the browser prefers Japanese', () => {
    expect(pickInitialLocale(null, ['ja-JP', 'en-US'])).toBe('ja')
    expect(pickInitialLocale(null, ['ja'])).toBe('ja')
  })

  it('falls back to English for any other or missing browser language', () => {
    expect(pickInitialLocale(null, ['en-US', 'ja-JP'])).toBe('en')
    expect(pickInitialLocale(null, ['fr'])).toBe('en')
    expect(pickInitialLocale(null, [])).toBe('en')
    expect(pickInitialLocale(null)).toBe('en')
  })
})
