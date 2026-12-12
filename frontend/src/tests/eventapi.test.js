import { describe, it, expect, vi, beforeEach } from 'vitest'
import apiClient from '../api/axios'
import { getEvents, searchEvents } from '../api/eventApi'

vi.mock('../api/axios', () => ({
  default: {
    get: vi.fn(),
  },
}))

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Event API', () => {
  it('fetches upcoming events', async () => {
    const events = [{ id: 1, name: 'Music Festival' }]

    apiClient.get.mockResolvedValue({ data: events })

    expect(await getEvents()).toEqual(events)

    expect(apiClient.get).toHaveBeenCalledWith('/events')
  })

  it('searches events using filters', async () => {
    const filters = {
      name: 'Music',
      category: 'Concert',
      min_price: 100,
      max_price: 1000,
    }

    apiClient.get.mockResolvedValue({ data: [] })

    expect(await searchEvents(filters)).toEqual([])

    expect(apiClient.get).toHaveBeenCalledWith(
      '/events/search',
      { params: filters }
    )
  })

  it('excludes empty filters', async () => {
    apiClient.get.mockResolvedValue({ data: [] })

    await searchEvents({
      name: 'Music',
      venue: '',
      category: '',
      min_price: 0,
    })

    expect(apiClient.get).toHaveBeenCalledWith(
      '/events/search',
      {
        params: {
          name: 'Music',
          min_price: 0,
        },
      }
    )
  })

  it('propagates API errors', async () => {
    apiClient.get.mockRejectedValue(
      new Error('Network error')
    )

    await expect(getEvents()).rejects.toThrow(
      'Network error'
    )
  })
})