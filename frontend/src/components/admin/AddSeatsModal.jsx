import { useState } from 'react'
import Modal from '../common/Modal'
import FormInput from '../common/FormInput'
import ErrorMessage from '../common/ErrorMessage'
import { addSeats } from '../../api/eventapi'
import { getApiError } from '../../utils/apiError'

export default function AddSeatsModal({
  event,
  onClose,
  onSuccess,
}) {
  const [quantity, setQuantity] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const seats = Number(quantity)

  const valid =
    Number.isInteger(seats) &&
    seats > 0 &&
    seats + event.seats_available <= 2147483647

  async function handleSubmit(e) {
    e.preventDefault()

    if (!valid || submitting) return

    setSubmitting(true)
    setError('')

    let result

    try {
      result = await addSeats(event.id, seats)
    } catch (error) {
      setError(
        getApiError(error, 'Unable to add seats.')
      )
      setSubmitting(false)
      return
    }

    setSubmitting(false)
    onSuccess(result)
  }

  return (
    <Modal
      title="Add seats"
      onClose={onClose}
      busy={submitting}
    >
      <form onSubmit={handleSubmit} className="space-y-5">

        <div className="rounded-xl bg-violet-50 p-4">
          <h3 className="font-bold text-slate-900">
            {event.name}
          </h3>

          <p className="mt-2 text-sm text-slate-600">
            Current available seats: {event.seats_available}
          </p>
        </div>

        <ErrorMessage message={error} />

        <FormInput
          id="additional-seats"
          label="Additional seats"
          type="number"
          min="1"
          max="2147483647"
          step="1"
          value={quantity}
          onChange={e => setQuantity(e.target.value)}
          disabled={submitting}
          required
        />

        {valid && (
          <div className="rounded-lg bg-green-50 p-4 text-green-700">
            Estimated available seats after addition:{' '}
            <strong>
              {event.seats_available + seats}
            </strong>
          </div>
        )}

        <button
          type="submit"
          disabled={!valid || submitting}
          className="w-full rounded-lg bg-violet-600 py-3 font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
        >
          {submitting
            ? 'Adding seats...'
            : 'Confirm add seats'}
        </button>

      </form>
    </Modal>
  )
}