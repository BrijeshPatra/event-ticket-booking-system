import { useEffect, useState, useRef } from 'react'
import { Ticket } from 'lucide-react'

import { getMyBookings } from '../api/bookingApi'

import BookingCard from '../components/bookings/BookingCard'
import CancelBookingModal from '../components/bookings/CancelBookingModal'

import LoadingSpinner from '../components/common/LoadingSpinner'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'

import { getApiError } from '../utils/apiError'

export default function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [selectedBooking, setSelectedBooking] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  const requestId = useRef(0)

  useEffect(() => {
    const id = ++requestId.current

    async function loadBookings() {
      try {
        const data = await getMyBookings()

        if (id === requestId.current) {
          setBookings(data)
        }
      } catch (error) {
        if (id === requestId.current) {
          setError(
            getApiError(error, 'Unable to load bookings.')
          )
        }
      } finally {
        if (id === requestId.current) {
          setLoading(false)
        }
      }
    }

    loadBookings()

    return () => {
      requestId.current += 1
    }
  }, [reloadKey])

  function refreshBookings() {
    setLoading(true)
    setError('')
    setReloadKey(previous => previous + 1)
  }

  function handleCancellationSuccess(result) {
    setBookings(previous =>
      previous.map(booking =>
        booking.id === result.id
          ? { ...booking, ...result }
          : booking
      )
    )

    setSelectedBooking(null)
    setSuccess('Your booking was cancelled successfully.')

    refreshBookings()
  }

  return (
    <div className="space-y-8">

      <section className="rounded-3xl bg-gradient-to-br from-indigo-950 to-violet-700 p-8 text-white sm:p-10">

        <Ticket size={36} className="mb-4 text-violet-300" />

        <h1 className="text-4xl font-bold">
          My Bookings
        </h1>

        <p className="mt-3 text-indigo-200">
          View your tickets and manage your upcoming experiences.
        </p>

      </section>

      <ErrorMessage message={error} />

      {success && (
        <div
          role="status"
          className="rounded-xl border border-green-200 bg-green-50 p-4 text-green-700"
        >
          {success}
        </div>
      )}

      {error && (
        <button
          onClick={refreshBookings}
          className="rounded-lg bg-violet-600 px-5 py-2 text-white"
        >
          Try again
        </button>
      )}

      {loading ? (
        <LoadingSpinner message="Loading your bookings..." />
      ) : !error && bookings.length === 0 ? (
        <EmptyState
          title="No bookings found"
          description="Your booked events will appear here."
        />
      ) : !error ? (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">

          {bookings.map(booking => (
            <BookingCard
              key={booking.id}
              booking={booking}
              onCancel={setSelectedBooking}
            />
          ))}

        </div>
      ) : null}

      {selectedBooking && (
        <CancelBookingModal
          booking={selectedBooking}
          onClose={() => setSelectedBooking(null)}
          onSuccess={handleCancellationSuccess}
        />
      )}

    </div>
  )
}