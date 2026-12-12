import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import AdminDashboard from '../pages/AdminDashboard'

import {
  getEvents,
  createEvent,
  updateEvent,
  deleteEvent,
  addSeats,
} from '../api/eventapi'

vi.mock('../api/eventapi', () => ({
  getEvents: vi.fn(),
  createEvent: vi.fn(),
  updateEvent: vi.fn(),
  deleteEvent: vi.fn(),
  addSeats: vi.fn(),
}))

const event = {
  id: 1,
  event_code: 'TECH001',
  name: 'Technology Conference',
  venue: 'Bhubaneswar',
  category: 'Technology',
  event_datetime: '2099-12-20T10:00:00Z',
  ticket_price: '500.00',
  seats_available: 100,
}

describe('Admin Dashboard', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    getEvents.mockResolvedValue([event])
  })

  it('displays events', async () => {
    render(<AdminDashboard />)

    expect(
      await screen.findByText('Technology Conference')
    ).toBeInTheDocument()

    expect(
      screen.getByText('TECH001')
    ).toBeInTheDocument()
  })

  it('displays loading state', () => {
    getEvents.mockReturnValue(new Promise(() => {}))

    render(<AdminDashboard />)

    expect(
      screen.getByRole('status')
    ).toBeInTheDocument()
  })

  it('displays empty state', async () => {
    getEvents.mockResolvedValue([])

    render(<AdminDashboard />)

    expect(
      await screen.findByText('No events found')
    ).toBeInTheDocument()
  })

  it('displays API errors', async () => {
    getEvents.mockRejectedValue(new Error('API error'))

    render(<AdminDashboard />)

    expect(
      await screen.findByRole('alert')
    ).toBeInTheDocument()
  })

  it('creates an event', async () => {
    const user = userEvent.setup()

    createEvent.mockResolvedValue({
      ...event,
      id: 2,
      event_code: 'MUSIC001',
      name: 'Music Festival',
    })

    render(<AdminDashboard />)

    await screen.findByText('Technology Conference')

    await user.click(
      screen.getByRole('button', { name: 'Create event' })
    )

    await user.type(
      screen.getByLabelText('Event code'),
      'MUSIC001'
    )

    await user.type(
      screen.getByLabelText('Event name'),
      'Music Festival'
    )

    await user.type(
      screen.getByLabelText('Venue'),
      'Bhubaneswar'
    )

    await user.type(
      screen.getByLabelText('Category'),
      'Music'
    )

    await user.type(
      screen.getByLabelText('Event date and time'),
      '2099-12-25T18:00'
    )

    await user.type(
      screen.getByLabelText('Ticket price'),
      '500'
    )

    await user.type(
      screen.getByLabelText('Available seats'),
      '100'
    )

    await user.click(
      screen.getByRole('button', { name: 'Save event' })
    )

    expect(createEvent).toHaveBeenCalledWith(
      expect.objectContaining({
        event_code: 'MUSIC001',
        name: 'Music Festival',
        seats_available: 100,
      })
    )
  })

  it('updates an existing event', async () => {
    const user = userEvent.setup()

    updateEvent.mockResolvedValue({
      ...event,
      name: 'Updated Conference',
    })

    render(<AdminDashboard />)

    await screen.findByText('Technology Conference')

    await user.click(
      screen.getByRole('button', { name: 'Edit event' })
    )

    const nameInput = screen.getByLabelText('Event name')

    await user.clear(nameInput)
    await user.type(nameInput, 'Updated Conference')

    await user.click(
      screen.getByRole('button', { name: 'Save event' })
    )

    expect(updateEvent).toHaveBeenCalledWith(
      1,
      expect.objectContaining({
        name: 'Updated Conference',
        seats_available: 100,
      })
    )
  })

  it('deletes an event after confirmation', async () => {
    const user = userEvent.setup()

    deleteEvent.mockResolvedValue(undefined)

    render(<AdminDashboard />)

    await screen.findByText('Technology Conference')

    await user.click(
      screen.getByRole('button', { name: 'Delete event' })
    )

    await user.click(
      screen.getByRole('button', {
        name: 'Confirm deletion',
      })
    )

    expect(deleteEvent).toHaveBeenCalledWith(1)
  })

  it('adds seats to an event', async () => {
    const user = userEvent.setup()

    addSeats.mockResolvedValue({
      ...event,
      seats_available: 150,
    })

    render(<AdminDashboard />)

    await screen.findByText('Technology Conference')

    await user.click(
      screen.getByRole('button', { name: 'Add seats' })
    )

    await user.type(
      screen.getByLabelText('Additional seats'),
      '50'
    )

    await user.click(
      screen.getByRole('button', {
        name: 'Confirm add seats',
      })
    )

    expect(addSeats).toHaveBeenCalledWith(1, 50)
  })

  it('prevents invalid seat additions', async () => {
    const user = userEvent.setup()

    render(<AdminDashboard />)

    await screen.findByText('Technology Conference')

    await user.click(
      screen.getByRole('button', { name: 'Add seats' })
    )

    await user.type(
      screen.getByLabelText('Additional seats'),
      '0'
    )

    expect(
      screen.getByRole('button', {
        name: 'Confirm add seats',
      })
    ).toBeDisabled()

    expect(addSeats).not.toHaveBeenCalled()
  })
})