import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import {
  getMe,
  login as apiLogin,
  updateMe,
} from '../api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!token.value)

  function setSession(res) {
    token.value = res.token
    user.value = res.user
    localStorage.setItem('token', res.token)
    localStorage.setItem('user', JSON.stringify(res.user))
  }

  function setUser(nextUser) {
    user.value = nextUser
    localStorage.setItem('user', JSON.stringify(nextUser))
  }

  async function login(form) {
    const res = await apiLogin(form)
    setSession(res)
    return res
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function refreshMe() {
    const current = await getMe()
    setUser(current)
    return current
  }

  async function updateProfile(form) {
    const updated = await updateMe(form)
    setUser(updated)
    return updated
  }

  return {
    token,
    user,
    isLoggedIn,
    setSession,
    login,
    logout,
    refreshMe,
    updateProfile,
  }
})
