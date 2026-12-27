import { ref } from 'vue'

// Guards a submit button against double clicks: bind :loading="busy" and
// @click="run(submit)". A click while the previous run is still awaiting is
// ignored instead of sending the same record twice.
export function useBusy() {
  const busy = ref(false)
  async function run(action) {
    if (busy.value) return
    busy.value = true
    try {
      return await action()
    } finally {
      busy.value = false
    }
  }
  return { busy, run }
}
