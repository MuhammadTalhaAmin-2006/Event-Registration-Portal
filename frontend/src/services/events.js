import { request } from './api'

export const eventsAPI = {
  list: () => request('/events/'),
  get: id => request(`/events/${id}`),
  create: data => request('/events/', { method: 'POST', body: JSON.stringify(data) }),
  update: (id, data) => request(`/events/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  remove: id => request(`/events/${id}`, { method: 'DELETE' }),
  register: event_id => request('/registrations/', {
    method: 'POST', body: JSON.stringify({ event_id })
  })
}
