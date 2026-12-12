import apiClient from './axios'

export async function getEvents() {
  const response = await apiClient.get('/events')
  return response.data
}

export async function searchEvents(filters) {
  const params = Object.fromEntries(
    Object.entries(filters).filter(
      ([, value]) =>
        value !== '' &&
        value !== null &&
        value !== undefined
    )
  )

  const response = await apiClient.get('/events/search', {
    params,
  })

  return response.data
}