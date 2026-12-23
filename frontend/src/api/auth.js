import request from './request'
import { USE_MOCK } from '../mock/products'
import { mockLogin, mockRegister } from '../mock/auth'

const delay = (ms = 500) => new Promise((r) => setTimeout(r, ms))

export async function login({ username, password }) {
  if (USE_MOCK) {
    await delay()
    return mockLogin({ username, password })
  }
  const { data } = await request.post('/auth/login', { username, password })
  return data.data
}

export async function register({ username, password, nickname }) {
  if (USE_MOCK) {
    await delay()
    return mockRegister({ username, password, nickname })
  }
  const { data } = await request.post('/auth/register', { username, password, nickname })
  return data.data
}

export async function getMe() {
  const { data } = await request.get('/auth/me')
  return data.data
}

export async function updateMe(form) {
  const { data } = await request.patch('/auth/me', form)
  return data.data
}
