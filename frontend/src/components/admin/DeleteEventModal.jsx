import { useState } from 'react'
import { AlertTriangle } from 'lucide-react'
import Modal from '../common/Modal'
import ErrorMessage from '../common/ErrorMessage'
import { deleteEvent } from '../../api/eventapi'
import { getApiError } from '../../utils/apiError'

export default function DeleteEventModal({
  event,
  onClose,
  onSuccess,
}) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function handleDelete() {
    if (submitting) return

    setSubmitting(true)
    setError('')

    try {
      await deleteEvent(event.id)
    } catch (error) {
      setError(
        getApiError(error, 'Unable to delete event.')
      )
      setSubmitting(false)
      return
    }

    setSubmitting(false)
    onSuccess(event.id)
  }

  return (
    <Modal
      title="Delete event?"
      onClose={onClose}
      busy={submitting}
    >
      <div className="space-y-5">

        <div className="rounded-xl bg-red-50 p-5">

          <AlertTriangle
            size={30}
            className="mb-3 text-red-600"
          />

          <h3 className="font-bold text-slate-900">
            {event.name}
          </h3>

          <p className="mt-2 text-sm text-slate-600">
            This will permanently delete the event.
            This action cannot be undone.
          </p>

          <p className="mt-2 text-sm text-slate-600">
            Events with existing bookings cannot be deleted.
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
            Keep event
          </button>

          <button
            type="button"
            disabled={submitting}
            onClick={handleDelete}
            className="rounded-lg bg-red-600 py-3 font-semibold text-white hover:bg-red-700 disabled:opacity-50"
          >
            {submitting
              ? 'Deleting...'
              : 'Confirm deletion'}
          </button>

        </div>
      </div>
    </Modal>
  )
}