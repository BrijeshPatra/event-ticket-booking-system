import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import MyBookings from '../pages/MyBookings'
import { getMyBookings, cancelBooking } from '../api/bookingApi'

vi.mock('../api/bookingApi', () => ({
  getMyBookings: vi.fn(),
  cancelBooking: vi.fn(),
}))

const booking = {
  id: 1,
  user_id: 1,
  event_id: 1,
  tickets: 2,
  total_price: '1000.00',
  booked_at: '2026-12-12T10:00:00Z',
  status: 'confirmed',
  event: {
    id: 1,
    name: 'Music Festival',
    venue: 'Bhubaneswar',
    category: 'Music',
    event_datetime: '2099-12-20T18:00:00Z',
  },
}

beforeEach(() => {
  vi.resetAllMocks()
})

describe('My Bookings', () => {
  it('displays booking history', async () => {
    getMyBookings.mockResolvedValue([booking])

    render(<MyBookings />)

    expect(
      await screen.findByText('Music Festival')
    ).toBeInTheDocument()

    expect(screen.getByText(/confirmed/i)).toBeInTheDocument()
    expect(screen.getByText(/1,000.00/)).toBeInTheDocument()
  })

  it('displays an empty state', async () => {
    getMyBookings.mockResolvedValue([])

    render(<MyBookings />)

    expect(
      await screen.findByText('No bookings found')
    ).toBeInTheDocument()
  })

  it('displays a loading state', () => {
    getMyBookings.mockReturnValue(new Promise(() => {}))

    render(<MyBookings />)

    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('displays an error when loading fails', async () => {
    getMyBookings.mockRejectedValue(new Error('Network error'))

    render(<MyBookings />)

    expect(await screen.findByRole('alert')).toBeInTheDocument()
  })

  it('disables cancellation for cancelled bookings', async () => {
    getMyBookings.mockResolvedValue([
      { ...booking, status: 'cancelled' },
    ])

    render(<MyBookings />)

    expect(
      await screen.findByRole('button', {
        name: 'Cancel booking',
      })
    ).toBeDisabled()
  })

  it('disables cancellation for started events', async () => {
    getMyBookings.mockResolvedValue([
      {
        ...booking,
        event: {
          ...booking.event,
          event_datetime: '2020-01-01T10:00:00Z',
        },
      },
    ])

    render(<MyBookings />)

    expect(
      await screen.findByRole('button', {
        name: 'Cancel booking',
      })
    ).toBeDisabled()
  })

  it('cancels a booking after confirmation', async () => {
    getMyBookings
      .mockResolvedValueOnce([booking])
      .mockResolvedValueOnce([
        { ...booking, status: 'cancelled' },
      ])

    cancelBooking.mockResolvedValue({
      ...booking,
      status: 'cancelled',
    })

    const user = userEvent.setup()

    render(<MyBookings />)

    await user.click(
      await screen.findByRole('button', {
        name: 'Cancel booking',
      })
    )

    await user.click(
      screen.getByRole('button', {
        name: 'Confirm cancellation',
      })
    )

    expect(cancelBooking).toHaveBeenCalledWith(1)

    expect(
      await screen.findByText(/^cancelled$/i)
    ).toBeInTheDocument()
  })
})