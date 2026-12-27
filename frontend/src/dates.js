// "Today" as YYYY-MM-DD in the browser's own time zone. new Date().toISOString()
// is UTC, so in Japan it still says yesterday until 09:00.
export function localDateString(date = new Date()) {
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}
