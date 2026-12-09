import { defineStore } from 'pinia'
import { ref } from 'vue'

const STORAGE_KEY = 'cinema_city'

/**
 * 当前选择的城市。空字符串表示「全部城市」。
 * 顶栏城市选择器与各页面通过该 store 联动。
 */
export const useCityStore = defineStore('city', () => {
  const city = ref(localStorage.getItem(STORAGE_KEY) ?? '')

  function setCity(value: string) {
    city.value = value
    localStorage.setItem(STORAGE_KEY, value)
  }

  return { city, setCity }
})
