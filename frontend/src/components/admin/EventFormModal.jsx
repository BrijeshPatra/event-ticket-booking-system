import { useState } from 'react'
import Modal from '../common/Modal'
import FormInput from '../common/FormInput'
import ErrorMessage from '../common/ErrorMessage'
import { createEvent, updateEvent } from '../../api/eventapi'
import { getApiError } from '../../utils/apiError'

function toLocalDateTime(value) {
  if (!value) return ''

  const date = new Date(value)

  return new Date(
    date.getTime() - date.getTimezoneOffset() * 60000
  ).toISOString().slice(0, 16)
}

export default function EventFormModal({
  event,
  onClose,
  onSuccess,
}) {
  const editing = Boolean(event)

  const [form, setForm] = useState({
    event_code: event?.event_code ?? '',
    name: event?.name ?? '',
    venue: event?.venue ?? '',
    category: event?.category ?? '',
    event_datetime: toLocalDateTime(event?.event_datetime),
    ticket_price: event?.ticket_price ?? '',
    seats_available: event?.seats_available ?? '',
  })

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  function handleChange(e) {
    const { name, value } = e.target

    setForm(previous => ({
      ...previous,
      [name]: value,
    }))
  }

  async function handleSubmit(e) {
    e.preventDefault()

    if (submitting) return

    setError('')

    const seats = Number(form.seats_available)
    const price = Number(form.ticket_price)

    if (
      !form.event_code.trim() ||
      !form.name.trim() ||
      !form.venue.trim() ||
      !form.category.trim()
    ) {
      setError('Please complete all event details.')
      return
    }

    if (
      !Number.isInteger(seats) ||
      seats < 0 ||
      seats > 2147483647 ||
      form.seats_available === ''
    ) {
      setError('Please enter a valid seat quantity.')
      return
    }

    if (
      !Number.isFinite(price) ||
      price < 0 ||
      form.ticket_price === ''
    ) {
      setError('Please enter a valid ticket price.')
      return
    }

    const date = new Date(form.event_datetime)

    if (Number.isNaN(date.getTime())) {
      setError('Please enter a valid event date.')
      return
    }

    const payload = {
      event_code: form.event_code.trim(),
      name: form.name.trim(),
      venue: form.venue.trim(),
      category: form.category.trim(),
      event_datetime: date.toISOString(),
      ticket_price: form.ticket_price.toString(),
      seats_available: seats,
    }

    setSubmitting(true)

    let result

    try {
      result = editing
        ? await updateEvent(event.id, payload)
        : await createEvent(payload)
    } catch (error) {
      setError(
        getApiError(error, 'Unable to save event.')
      )
      setSubmitting(false)
      return
    }

    setSubmitting(false)
    onSuccess(result)
  }

  return (
    <Modal
      title={editing ? 'Edit event' : 'Create event'}
      onClose={onClose}
      busy={submitting}
    >
      <form onSubmit={handleSubmit} className="space-y-4">

        <ErrorMessage message={error} />

        <FormInput
          id="event-code"
          label="Event code"
          name="event_code"
          value={form.event_code}
          onChange={handleChange}
          maxLength={50}
          required
        />

        <FormInput
          id="event-name"
          label="Event name"
          name="name"
          value={form.name}
          onChange={handleChange}
          maxLength={150}
          required
        />

        <FormInput
          id="event-venue"
          label="Venue"
          name="venue"
          value={form.venue}
          onChange={handleChange}
          maxLength={255}
          required
        />

        <FormInput
          id="event-category"
          label="Category"
          name="category"
          value={form.category}
          onChange={handleChange}
          maxLength={100}
          required
        />

        <FormInput
          id="event-datetime"
          label="Event date and time"
          name="event_datetime"
          type="datetime-local"
          value={form.event_datetime}
          onChange={handleChange}
          required
        />

        <div className="grid gap-4 sm:grid-cols-2">

          <FormInput
            id="ticket-price"
            label="Ticket price"
            name="ticket_price"
            type="number"
            min="0"
            max="9999999999.99"
            step="0.01"
            value={form.ticket_price}
            onChange={handleChange}
            required
          />

          <FormInput
            id="available-seats"
            label="Available seats"
            name="seats_available"
            type="number"
            min="0"
            max="2147483647"
            step="1"
            value={form.seats_available}
            onChange={handleChange}
            readOnly={editing}
            required
          />

        </div>

        {editing && (
          <p className="text-xs text-slate-500">
            Use Add seats to increase ticket inventory.
            If inventory has changed, close this form and
            refresh the event list before editing again.
          </p>
        )}

        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded-lg bg-violet-600 py-3 font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
        >
          {submitting ? 'Saving...' : 'Save event'}
        </button>

      </form>
    </Modal>
  )
}