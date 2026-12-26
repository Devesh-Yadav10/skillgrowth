import { ElMessage } from 'element-plus'
import { h } from 'vue'

import { i18n } from './i18n'

// Shows an API error as a toast. When the LLM couldn't be reached
// (err.llmUnavailable, set in api.js), the toast carries a link to Settings
// instead of the raw provider error, and stays up long enough to click it.
export function showApiError(err, fallbackText, router) {
  if (!err?.llmUnavailable) {
    ElMessage.error(fallbackText)
    return
  }
  const message = ElMessage({
    type: 'error',
    showClose: true,
    duration: 10000,
    message: h('span', [
      err.message,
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
