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

export async function createEvent(event) {
  const response = await apiClient.post('/events', event)
  return response.data
}

export async function updateEvent(eventId, event) {
  const response = await apiClient.put(
    `/events/${eventId}`,
    event
  )

  return response.data
}

export async function deleteEvent(eventId) {
  await apiClient.delete(`/events/${eventId}`)
}

export async function addSeats(eventId, seats) {
  const response = await apiClient.post(
    `/events/${eventId}/add-seats`,
    { seats }
  )

  return response.data
}