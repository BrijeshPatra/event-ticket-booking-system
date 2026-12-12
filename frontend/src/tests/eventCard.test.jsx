import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import EventCard from '../components/events/EventCard'

const event = {
  id: 1,
  event_code: 'MUSIC001',
  name: 'Music Festival',
  venue: 'Bhubaneswar',
  category: 'Music',
  event_datetime: '2099-12-20T18:00:00Z',
  ticket_price: '500.00',
  seats_available: 100,
}

describe('Event card', () => {
  it('displays event information', () => {
    render(<EventCard event={event} />)

    expect(screen.getByText('Music Festival')).toBeInTheDocument()
    expect(screen.getByText('Bhubaneswar')).toBeInTheDocument()
    expect(screen.getByText('Music')).toBeInTheDocument()
    expect(screen.getByText(/100 seats/i)).toBeInTheDocument()
    expect(screen.getByText(/500/)).toBeInTheDocument()
  })

  it('allows booking an available event', () => {
    render(<EventCard event={event} />)

    expect(
      screen.getByRole('button', { name: 'Book now' })
    ).toBeEnabled()
  })

  it('disables booking when sold out', () => {
    render(
      <EventCard
        event={{ ...event, seats_available: 0 }}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Sold out' })
    ).toBeDisabled()
  })

  it('disables booking for past events', () => {
    render(
      <EventCard
        event={{
          ...event,
          event_datetime: '2020-01-01T10:00:00Z',
        }}
      />
    )

    expect(
      screen.getByRole('button', { name: 'Event started' })
    ).toBeDisabled()
  })

  it('passes the selected event to the booking handler', async () => {
    const onBook = vi.fn()
    const user = userEvent.setup()

    render(
      <EventCard event={event} onBook={onBook} />
    )

    await user.click(
      screen.getByRole('button', { name: 'Book now' })
    )

    expect(onBook).toHaveBeenCalledWith(event)
  })
})