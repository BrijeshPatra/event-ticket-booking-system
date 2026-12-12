import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import BookingModal from '../components/bookings/BookingModal'
import { bookEvent } from '../api/bookingApi'

vi.mock('../api/bookingApi', () => ({
  bookEvent: vi.fn(),
}))

const event = {
  id: 1,
  name: 'Music Festival',
  venue: 'Bhubaneswar',
  category: 'Music',
  event_datetime: '2099-12-20T18:00:00Z',
  ticket_price: '500.00',
  seats_available: 5,
}

beforeEach(() => {
  vi.resetAllMocks()
})

function renderModal(props = {}) {
  return render(
    <BookingModal
      event={event}
      onClose={vi.fn()}
      onSuccess={vi.fn()}
      {...props}
    />
  )
}

describe('Booking modal', () => {
  it('displays the selected event', () => {
    renderModal()

    expect(screen.getByRole('dialog')).toBeInTheDocument()
    expect(screen.getByText('Music Festival')).toBeInTheDocument()
  })

  it('defaults to one ticket', () => {
    renderModal()

    expect(
      screen.getByLabelText('Number of tickets')
    ).toHaveValue(1)
  })

  it('updates total price when quantity changes', async () => {
    const user = userEvent.setup()
    renderModal()

    const quantity = screen.getByLabelText('Number of tickets')

    await user.clear(quantity)
    await user.type(quantity, '2')

    expect(
      screen.getByTestId('total-price')
    ).toHaveTextContent('1,000.00')
  })

  it('disables booking when quantity exceeds availability', async () => {
    const user = userEvent.setup()
    renderModal()

    const quantity = screen.getByLabelText('Number of tickets')

    await user.clear(quantity)
    await user.type(quantity, '6')

    expect(
      screen.getByRole('button', { name: 'Confirm booking' })
    ).toBeDisabled()
  })

  it('disables booking for zero tickets', async () => {
    const user = userEvent.setup()
    renderModal()

    const quantity = screen.getByLabelText('Number of tickets')

    await user.clear(quantity)
    await user.type(quantity, '0')

    expect(
      screen.getByRole('button', { name: 'Confirm booking' })
    ).toBeDisabled()
  })

  it('successfully books tickets', async () => {
    const booking = {
      id: 1,
      tickets: 1,
      status: 'confirmed',
    }

    bookEvent.mockResolvedValue(booking)

    const onSuccess = vi.fn()
    const user = userEvent.setup()

    renderModal({ onSuccess })

    await user.click(
      screen.getByRole('button', { name: 'Confirm booking' })
    )

    expect(bookEvent).toHaveBeenCalledWith(1, 1)
    expect(onSuccess).toHaveBeenCalledWith(booking)
  })

  it('displays backend booking errors', async () => {
    bookEvent.mockRejectedValue({
      response: {
        data: {
          detail: 'Insufficient available seats',
        },
      },
    })

    const user = userEvent.setup()
    renderModal()

    await user.click(
      screen.getByRole('button', { name: 'Confirm booking' })
    )

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Insufficient available seats'
    )
  })

  it('closes the modal when requested', async () => {
    const onClose = vi.fn()
    const user = userEvent.setup()

    renderModal({ onClose })

    await user.click(
      screen.getByRole('button', { name: 'Close' })
    )

    expect(onClose).toHaveBeenCalledOnce()
  })
})