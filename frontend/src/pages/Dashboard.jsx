import { useEffect, useState, useRef } from 'react'
import { Sparkles } from 'lucide-react'

import { getEvents, searchEvents } from '../api/eventapi'
import BookingModal from '../components/bookings/BookingModal'
import { formatPrice } from '../utils/formatters'
import EventCard from '../components/events/EventCard'
import EventFilters from '../components/events/EventFilters'
import LoadingSpinner from '../components/common/LoadingSpinner'
import EmptyState from '../components/common/EmptyState'
import ErrorMessage from '../components/common/ErrorMessage'
import { getApiError } from '../utils/apiError'

export default function Dashboard() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [selectedEvent, setSelectedEvent] = useState(null)

  const requestId = useRef(0)
  const activeFilters = useRef(null)

  useEffect(() => {
    const id = ++requestId.current

    async function loadEvents() {
      try {
        const data = await getEvents()

        if (id === requestId.current) {
          setEvents(data)
        }
      } catch (error) {
        if (id === requestId.current) {
          setError(
            getApiError(error, 'Unable to load events.')
          )
        }
      } finally {
        if (id === requestId.current) {
          setLoading(false)
        }
      }
    }

    loadEvents()

    return () => {
      requestId.current += 1
    }
  }, [])

  async function fetchEvents(filters = null) {
    const id = ++requestId.current

    activeFilters.current = filters

    setLoading(true)
    setError('')
    setSuccess('')
    setSelectedEvent(null)

    try {
      const data = filters
        ? await searchEvents(filters)
        : await getEvents()

      if (id === requestId.current) {
        setEvents(data)
      }
    } catch (error) {
      if (id === requestId.current) {
        setError(
          getApiError(error, 'Unable to load events.')
        )
      }
    } finally {
      if (id === requestId.current) {
        setLoading(false)
      }
    }
  }

  function handleBookingSuccess(booking) {
    setSelectedEvent(null)

    fetchEvents(activeFilters.current)

    setSuccess(
      `Booking confirmed! ${booking.tickets} ticket(s) booked. Total: ${formatPrice(booking.total_price)}.`
    )
  }

  return (
    <div className="space-y-8">

      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-950 via-indigo-900 to-violet-700 px-6 py-12 text-white sm:px-10 sm:py-16">

        <div className="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-violet-400/20" />

        <div className="absolute -bottom-20 right-24 h-56 w-56 rounded-full bg-violet-400/10" />

        <div className="relative">

          <p className="mb-4 flex items-center gap-2 text-sm font-semibold tracking-widest text-violet-300">
            <Sparkles size={17} />
            YOUR NEXT EXPERIENCE
          </p>

          <h1 className="max-w-2xl text-4xl font-bold leading-tight sm:text-5xl">
            Discover amazing events.
          </h1>

          <p className="mt-4 max-w-xl text-indigo-200">
            From live music to technology conferences,
            find experiences worth remembering.
          </p>

        </div>
      </section>

      <EventFilters
        onSearch={fetchEvents}
        onReset={() => fetchEvents()}
        loading={loading}
      />

      <section className="space-y-5">

        <div className="flex flex-wrap items-center justify-between gap-3">

          <h2 className="text-2xl font-bold text-slate-900">
            Upcoming Events
          </h2>

          {!loading && !error && (
            <span className="text-sm text-slate-500">
              {events.length} events found
            </span>
          )}

        </div>

        <ErrorMessage message={error} />

        {error && (
          <button
            onClick={() => fetchEvents(activeFilters.current)}
            className="rounded-lg bg-violet-600 px-5 py-2 text-white"
          >
            Try again
          </button>
        )}

        {success && (
          <div
            role="status"
            className="rounded-xl border border-green-200 bg-green-50 p-4 text-green-700"
          >
            {success}
          </div>
        )}

        {selectedEvent && (
          <BookingModal
            event={selectedEvent}
            onClose={() => setSelectedEvent(null)}
            onSuccess={handleBookingSuccess}
          />
        )}

        {loading ? (
          <LoadingSpinner message="Finding amazing events..." />
        ) : !error && events.length === 0 ? (
          <EmptyState
            title="No events found"
            description="Try changing your filters or check back later."
          />
        ) : !error ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">

            {events.map((event) => (
              <EventCard
                key={event.id}
                event={event}
                onBook={setSelectedEvent}
              />
            ))}

          </div>
        ) : null}

      </section>
    </div>
  )
}