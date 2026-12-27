import { describe, expect, it } from 'vitest'
import { useBusy } from './busy.js'

describe('useBusy', () => {
  it('ignores a second run while the first is in flight', async () => {
    const { busy, run } = useBusy()
    let calls = 0
    let release
    const slow = () => {
      calls += 1
      return new Promise((resolve) => (release = resolve))
    }
    const first = run(slow)
    expect(busy.value).toBe(true)
    await run(slow)
    expect(calls).toBe(1)
    release()
    await first
    expect(busy.value).toBe(false)
  })

  it('clears busy even when the action throws', async () => {
    const { busy, run } = useBusy()
    await expect(run(() => Promise.reject(new Error('x')))).rejects.toThrow('x')
    expect(busy.value).toBe(false)
  })
})
