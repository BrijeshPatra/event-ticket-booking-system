import apiClient from './axios'

export async function bookEvent(eventId, tickets) {
  const response = await apiClient.post(
    `/events/${eventId}/book`,
    { tickets }
  )

  return response.data
}

export async function getMyBookings() {
  const response = await apiClient.get('/bookings/me')
  return response.data
}

export async function cancelBooking(bookingId) {
  const response = await apiClient.post(
    `/bookings/${bookingId}/cancel`
  )

  return response.data
}