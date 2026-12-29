import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ElMessage } from 'element-plus'
import { i18n } from './i18n'
import { showApiError, warnIfExtractionFailed } from './llmError'

vi.mock('element-plus', () => ({
  ElMessage: Object.assign(vi.fn(() => ({ close: vi.fn() })), { error: vi.fn() }),
}))

describe('LLM error toasts', () => {
  const router = { push: vi.fn() }
  beforeEach(() => vi.clearAllMocks())

  it('shows the fallback for ordinary API failures', () => {
    showApiError(new Error('network'), 'Unable to save', router)
    expect(ElMessage.error).toHaveBeenCalledWith('Unable to save')
    expect(ElMessage).not.toHaveBeenCalled()
  })

  it('shows the LLM failure and a working Settings link', () => {
    showApiError({ llmUnavailable: true, message: 'Provider unavailable' }, 'Fallback', router)
    expect(ElMessage.error).not.toHaveBeenCalled()
    const toast = ElMessage.mock.calls[0][0]
    expect(toast.type).toBe('error')
    expect(toast.message.children[0]).toBe('Provider unavailable')
    const link = toast.message.children[2]
    expect(link.props.href).toBe('/settings')
    const event = { preventDefault: vi.fn() }
    link.props.onClick(event)
    expect(event.preventDefault).toHaveBeenCalled()
    expect(ElMessage.mock.results[0].value.close).toHaveBeenCalled()
    expect(router.push).toHaveBeenCalledWith('/settings')
  })

  it('does not warn when extraction succeeded', () => {
    expect(warnIfExtractionFailed({}, router)).toBe(false)
    expect(ElMessage).not.toHaveBeenCalled()
    expect(ElMessage.error).not.toHaveBeenCalled()
  })

  it('warns when extraction failed after saving', () => {
    expect(warnIfExtractionFailed({ extraction_error: 'offline' }, router)).toBe(true)
    const toast = ElMessage.mock.calls[0][0]
    expect(toast.type).toBe('warning')
    expect(toast.message.children[0]).toBe(i18n.global.t('common.savedWithoutExtraction'))
    expect(toast.message.children[2].props.href).toBe('/settings')
  })
})
