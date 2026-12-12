import { useState } from 'react'
import { AlertTriangle } from 'lucide-react'

import Modal from '../common/Modal'
import ErrorMessage from '../common/ErrorMessage'
import { cancelBooking } from '../../api/bookingApi'
import { getApiError } from '../../utils/apiError'

export default function CancelBookingModal({
  booking,
  onClose,
  onSuccess,
}) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function handleCancel() {
    if (submitting) return

    setSubmitting(true)
    setError('')

    let result

    try {
      result = await cancelBooking(booking.id)
    } catch (error) {
      setError(
        getApiError(error, 'Unable to cancel booking.')
      )

      setSubmitting(false)
      return
    }

    onSuccess(result)
    setSubmitting(false)
  }

  return (
    <Modal
      title="Cancel booking?"
      onClose={onClose}
      busy={submitting}
    >
      <div className="space-y-5">

        <div className="rounded-xl bg-amber-50 p-4">

          <AlertTriangle
            size={28}
            className="mb-3 text-amber-600"
          />

          <p className="font-semibold text-slate-900">
            {booking.event.name}
          </p>

          <p className="mt-2 text-sm text-slate-600">
            Cancelling this booking will release{' '}
            {booking.tickets} ticket(s). This action cannot
            be undone.
          </p>

        </div>

        <ErrorMessage message={error} />

        <div className="grid grid-cols-2 gap-3">

          <button
            type="button"
            disabled={submitting}
            onClick={onClose}
            className="rounded-lg border border-slate-300 py-3 font-medium hover:bg-slate-100"
          >
            Keep booking
          </button>

          <button
            type="button"
            disabled={submitting}
            onClick={handleCancel}
            className="rounded-lg bg-red-600 py-3 font-semibold text-white hover:bg-red-700 disabled:opacity-50"
          >
            {submitting
              ? 'Cancelling...'
              : 'Confirm cancellation'}
          </button>

        </div>
      </div>
    </Modal>
  )
}