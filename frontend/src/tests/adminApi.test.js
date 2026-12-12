import { describe, it, expect, vi, beforeEach } from 'vitest'
import apiClient from '../api/axios'

import {
  createEvent,
  updateEvent,
  deleteEvent,
  addSeats,
} from '../api/eventapi'

vi.mock('../api/axios', () => ({
  default: {
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))

const event = {
  event_code: 'TECH001',
  name: 'Technology Conference',
  venue: 'Bhubaneswar',
  category: 'Technology',
  event_datetime: '2099-12-20T10:00:00Z',
  ticket_price: '500.00',
  seats_available: 100,
}

describe('Admin event API', () => {
  beforeEach(() => {
    vi.resetAllMocks()
  })

  it('creates an event', async () => {
    const created = { id: 1, ...event }

    apiClient.post.mockResolvedValue({
      data: created,
    })

    const result = await createEvent(event)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/events',
      event
    )

    expect(result).toEqual(created)
  })

  it('updates an event', async () => {
    const updated = {
      ...event,
      name: 'Updated Conference',
    }

    apiClient.put.mockResolvedValue({
      data: { id: 1, ...updated },
    })

    const result = await updateEvent(1, updated)

    expect(apiClient.put).toHaveBeenCalledWith(
      '/events/1',
      updated
    )

    expect(result.name).toBe('Updated Conference')
  })

  it('deletes an event', async () => {
    apiClient.delete.mockResolvedValue({
      status: 204,
    })

    await deleteEvent(1)

    expect(apiClient.delete).toHaveBeenCalledWith(
      '/events/1'
    )
  })

  it('adds seats to an event', async () => {
    apiClient.post.mockResolvedValue({
      data: {
        id: 1,
        ...event,
        seats_available: 150,
      },
    })

    const result = await addSeats(1, 50)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/events/1/add-seats',
      { seats: 50 }
    )

    expect(result.seats_available).toBe(150)
  })

  it('propagates event creation errors', async () => {
    const error = new Error('Event code already exists')

    apiClient.post.mockRejectedValue(error)

    await expect(createEvent(event)).rejects.toThrow(
      'Event code already exists'
    )
  })

  it('propagates event deletion errors', async () => {
    const error = new Error(
      'Cannot delete an event with existing bookings'
    )

    apiClient.delete.mockRejectedValue(error)

    await expect(deleteEvent(1)).rejects.toThrow(
      'Cannot delete an event with existing bookings'
    )
  })
})