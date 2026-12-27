import { ElMessage } from 'element-plus'
import { h } from 'vue'

import { i18n } from './i18n'

// A toast with a link to Settings, kept up long enough to click it.
function settingsLinkToast(type, text, router) {
  const message = ElMessage({
    type,
    showClose: true,
    duration: 10000,
    message: h('span', [
      text,
      ' ',
      h(
        'a',
        {
          href: '/settings',
          onClick: (event) => {
            event.preventDefault()
            message.close()
            router.push('/settings')
          },
        },
        i18n.global.t('common.goToSettings'),
      ),
    ]),
  })
}

// Shows an API error as a toast. When the LLM couldn't be reached
// (err.llmUnavailable, set in api.js), the toast carries a link to Settings
// instead of the raw provider error.
export function showApiError(err, fallbackText, router) {
  if (!err?.llmUnavailable) {
    ElMessage.error(fallbackText)
    return
  }
  settingsLinkToast('error', err.message, router)
}

// Create endpoints save the record first and then ask the LLM for skills;
// when that second step fails the record is still saved and the response
// carries extraction_error. Returns true when it warned, so the caller can
// skip its own success toast.
export function warnIfExtractionFailed(result, router) {
  if (!result?.extraction_error) return false
  settingsLinkToast('warning', i18n.global.t('common.savedWithoutExtraction'), router)
  return true
}
