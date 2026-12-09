
const API_BASE_URL = 'http://127.0.0.1:8000/api/v1'

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    }
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.detail || data.message || 'Something went wrong')
  }

  return data
}

export const authAPI = {
  register(username, email, password) {
    return request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password })
    })
  },

  login(email, password) {
    return request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    })
  },

  logout() {
    return request('/auth/logout', {
      method: 'POST'
    })
  },

  getMe() {
    return request('/auth/me')
  }
}
