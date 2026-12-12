import { describe, it, expect, vi, beforeEach } from 'vitest'
import apiClient from '../api/axios'
import {
  bookEvent,
  getMyBookings,
  cancelBooking,
} from '../api/bookingApi'

vi.mock('../api/axios', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
  },
}))

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Booking API', () => {
  it('books tickets for an event', async () => {
    const booking = {
      id: 1,
      tickets: 2,
      status: 'confirmed',
    }

    apiClient.post.mockResolvedValue({ data: booking })

    expect(await bookEvent(1, 2)).toEqual(booking)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/events/1/book',
      { tickets: 2 }
    )
  })

  it('retrieves booking history', async () => {
    const bookings = [{ id: 1, status: 'confirmed' }]

    apiClient.get.mockResolvedValue({ data: bookings })

    expect(await getMyBookings()).toEqual(bookings)

    expect(apiClient.get).toHaveBeenCalledWith(
      '/bookings/me'
    )
  })

  it('cancels a booking', async () => {
    const booking = { id: 1, status: 'cancelled' }

    apiClient.post.mockResolvedValue({ data: booking })

    expect(await cancelBooking(1)).toEqual(booking)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/bookings/1/cancel'
    )
  })

  it('propagates booking errors', async () => {
    apiClient.post.mockRejectedValue(
      new Error('Insufficient available seats')
    )

    await expect(bookEvent(1, 100)).rejects.toThrow(
      'Insufficient available seats'
    )
  })
})