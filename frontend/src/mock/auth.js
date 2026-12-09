export function mockLogin({ username, password }) {
  if (!username || !password) throw new Error('用户名和密码不能为空')
  if (password.length < 6) throw new Error('密码至少 6 位')

  if (username === 'admin' && password === '123456') {
    return {
      token: 'mock-admin-token',
      user: { id: 1, username: 'admin', nickname: '管理员', role: 'admin' },
    }
  }
  if (password === '123456') {
    return {
      token: 'mock-user-token',
      user: { id: 2, username, nickname: username, role: 'user' },
    }
  }
  throw new Error('用户名或密码错误')
}

export function mockRegister({ username, password, nickname }) {
  if (!username || !password) throw new Error('用户名和密码不能为空')
  if (password.length < 6) throw new Error('密码至少 6 位')
  if (username === 'admin') throw new Error('用户名已存在')
  return {
    token: 'mock-token-' + username,
    user: { id: 99, username, nickname: nickname || username, role: 'user' },
  }
}