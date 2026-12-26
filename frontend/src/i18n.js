import { createI18n } from 'vue-i18n'

import en from './locales/en.json'
import ja from './locales/ja.json'

const STORAGE_KEY = 'skillgrowth-locale'

// A saved choice always wins; on first run, follow the browser's preferred
// language (Japanese if it starts with "ja"), otherwise English.
export function pickInitialLocale(saved, languages = []) {
  if (saved) return saved
  return languages[0]?.toLowerCase().startsWith('ja') ? 'ja' : 'en'
}

function browserLanguages() {
  if (navigator.languages?.length) return navigator.languages
  return navigator.language ? [navigator.language] : []
}

export const i18n = createI18n({
  legacy: false,
  locale: pickInitialLocale(localStorage.getItem(STORAGE_KEY), browserLanguages()),
  fallbackLocale: 'en',
  messages: { en, ja },
})

// <html lang> drives screen-reader pronunciation and the browser's
// "translate this page?" prompt, so keep it in step with the UI language.
document.documentElement.lang = i18n.global.locale.value

export function setLocale(locale) {
  i18n.global.locale.value = locale
  localStorage.setItem(STORAGE_KEY, locale)
  document.documentElement.lang = locale
}
