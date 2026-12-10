const API_BASE_URL = '/api/v1'

export async function request(endpoint, options = {}) {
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
    const detail = data.detail || data.message || 'Request failed. Please try again.'
    const error = new Error(
      Array.isArray(detail) ? detail.map(item => item.msg).join(', ') : detail
    )
    error.status = response.status
    throw error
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
  },

  changePassword(current_password, new_password) {
    return request('/auth/change-password', {
      method: 'PUT',
      body: JSON.stringify({ current_password, new_password })
    })
  }
}
