import { computed, ref, watch } from 'vue'
import { defineStore } from 'pinia'

const KEY = 'cart'

export const useCartStore = defineStore('cart', () => {
  // 初始化时从 localStorage 读回来，刷新不丢
  const items = ref(JSON.parse(localStorage.getItem(KEY) || '[]'))

  // 任何改动都同步写回 localStorage
  watch(
    items,
    (v) => localStorage.setItem(KEY, JSON.stringify(v)),
    { deep: true }
  )

  // 角标要显示“总件数”，不是“几种商品”
  const count = computed(() => items.value.reduce((sum, i) => sum + i.qty, 0))
  const total = computed(() => items.value.reduce((sum, i) => sum + i.price * i.qty, 0))

  function add(product, qty = 1) {
    const max = product.stock ?? 99
    const hit = items.value.find((i) => i.id === product.id)

    if (hit) {
      hit.qty = Math.min(hit.qty + qty, max)
    } else {
      items.value.push({
        id: product.id,
        name: product.name,
        price: product.price,
        emoji: product.emoji,
        image: product.mainImage || product.image || '',
        stock: max,
        qty: Math.min(qty, max),
      })
    }
  }

  function setQty(id, qty) {
    const hit = items.value.find((i) => i.id === id)
    if (!hit) return
    hit.qty = Math.min(Math.max(1, qty), hit.stock ?? 99)
  }

  function remove(id) {
    items.value = items.value.filter((i) => i.id !== id)
  }

  function clear() {
    items.value = []
  }

  return { items, count, total, add, setQty, remove, clear }
})