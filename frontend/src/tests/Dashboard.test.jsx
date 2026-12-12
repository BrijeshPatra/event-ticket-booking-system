import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import Dashboard from '../pages/Dashboard'
import { getEvents, searchEvents } from '../api/eventApi'

vi.mock('../api/eventApi', () => ({
  getEvents: vi.fn(),
  searchEvents: vi.fn(),
}))

const events = [
  {
    id: 1,
    event_code: 'MUSIC001',
    name: 'Music Festival',
    venue: 'Bhubaneswar',
    category: 'Music',
    event_datetime: '2099-12-20T18:00:00Z',
    ticket_price: '500.00',
    seats_available: 100,
  },
]

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Event dashboard', () => {
  it('displays upcoming events', async () => {
    getEvents.mockResolvedValue(events)

    render(<Dashboard />)

    expect(
      await screen.findByText('Music Festival')
    ).toBeInTheDocument()
  })

  it('displays loading state', () => {
    getEvents.mockReturnValue(new Promise(() => {}))

    render(<Dashboard />)

    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('displays an empty state', async () => {
    getEvents.mockResolvedValue([])

    render(<Dashboard />)

    expect(
      await screen.findByText('No events found')
    ).toBeInTheDocument()
  })

  it('displays an error when fetching events fails', async () => {
    getEvents.mockRejectedValue(new Error('Network error'))

    render(<Dashboard />)

    expect(
      await screen.findByRole('alert')
    ).toBeInTheDocument()
  })

  it('searches events by name', async () => {
    getEvents.mockResolvedValue(events)
    searchEvents.mockResolvedValue([])

    const user = userEvent.setup()

    render(<Dashboard />)

    await screen.findByText('Music Festival')

    await user.type(
      screen.getByLabelText('Event name'),
      'Technology'
    )

    await user.click(
      screen.getByRole('button', { name: 'Search' })
    )

    expect(searchEvents).toHaveBeenCalledWith(
      expect.objectContaining({
        name: 'Technology',
      })
    )

    expect(
      await screen.findByText('No events found')
    ).toBeInTheDocument()
  })
})