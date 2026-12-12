import { useState } from 'react'
import { MapPin, CalendarDays, Ticket } from 'lucide-react'

import Modal from '../common/Modal'
import FormInput from '../common/FormInput'
import ErrorMessage from '../common/ErrorMessage'

import { bookEvent } from '../../api/bookingApi'
import { getApiError } from '../../utils/apiError'

import {
  formatPrice,
  formatDate,
  hasEventStarted,
} from '../../utils/formatters'

export default function BookingModal({
  event,
  onClose,
  onSuccess,
}) {
  const [quantity, setQuantity] = useState('1')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const tickets = Number(quantity)

  const validQuantity =
    Number.isInteger(tickets) &&
    tickets >= 1 &&
    tickets <= event.seats_available

  const started = hasEventStarted(event.event_datetime)

  const totalPrice = validQuantity
    ? Number(event.ticket_price) * tickets
    : 0

  async function handleSubmit(e) {
    e.preventDefault()

    if (
      !validQuantity ||
      submitting ||
      hasEventStarted(event.event_datetime)
    ) {
      return
    }

    setSubmitting(true)
    setError('')

    let booking

    try {
      booking = await bookEvent(event.id, tickets)
    } catch (error) {
      setError(
        getApiError(
          error,
          'Unable to confirm booking. Check My Bookings before retrying.'
        )
      )

      setSubmitting(false)
      return
    }

    onSuccess(booking)
    setSubmitting(false)
  }

  return (
    <Modal
      title="Book your tickets"
      onClose={onClose}
      busy={submitting}
    >
      <form onSubmit={handleSubmit} className="space-y-5">

        <div className="space-y-3 rounded-xl bg-violet-50 p-4">
          <h3 className="text-lg font-bold text-violet-900">
            {event.name}
          </h3>

          <p className="flex items-center gap-2 text-sm text-slate-600">
            <MapPin size={16} />
            {event.venue}
          </p>

          <p className="flex items-center gap-2 text-sm text-slate-600">
            <CalendarDays size={16} />
            {formatDate(event.event_datetime)}
          </p>

          <p className="flex items-center gap-2 text-sm text-slate-600">
            <Ticket size={16} />
            {event.seats_available} seats available
          </p>
        </div>

        <ErrorMessage message={error} />

        <FormInput
          id="ticket-quantity"
          label="Number of tickets"
          type="number"
          min="1"
          max={event.seats_available}
          step="1"
          value={quantity}
          disabled={submitting}
          onChange={(e) => setQuantity(e.target.value)}
          required
        />

        {!validQuantity && (
          <p className="text-sm text-red-600">
            Enter a whole number between 1 and{' '}
            {event.seats_available}.
          </p>
        )}

        <div className="space-y-3 border-t border-slate-200 pt-4">

          <div className="flex justify-between text-sm text-slate-600">
            <span>Price per ticket</span>
            <span>{formatPrice(event.ticket_price)}</span>
          </div>

          <div className="flex justify-between text-lg font-bold">
            <span>Total price</span>

            <span
              data-testid="total-price"
              className="text-violet-700"
            >
              {formatPrice(totalPrice)}
            </span>
          </div>

          <p className="text-xs text-slate-500">
            Final price and availability are confirmed by the server.
          </p>

        </div>

        <button
          type="submit"
          disabled={!validQuantity || submitting || started}
          className="w-full rounded-xl bg-violet-600 py-3 font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
        >
          {submitting ? 'Confirming...' : 'Confirm booking'}
        </button>

      </form>
    </Modal>
  )
}