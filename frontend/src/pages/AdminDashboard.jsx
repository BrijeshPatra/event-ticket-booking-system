import { useEffect, useState, useRef } from 'react'
import {
  CalendarDays,
  Ticket,
  Plus,
  ShieldCheck,
  RefreshCw,
} from 'lucide-react'

import { getEvents } from '../api/eventapi'
import { getApiError } from '../utils/apiError'

import AdminEventTable from '../components/admin/AdminEventTable'
import EventFormModal from '../components/admin/EventFormModal'
import AddSeatsModal from '../components/admin/AddSeatsModal'
import DeleteEventModal from '../components/admin/DeleteEventModal'

import LoadingSpinner from '../components/common/LoadingSpinner'
import ErrorMessage from '../components/common/ErrorMessage'
import EmptyState from '../components/common/EmptyState'

export default function AdminDashboard() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [modal, setModal] = useState(null)
  const [reloadKey, setReloadKey] = useState(0)

  const requestId = useRef(0)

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
  }, [reloadKey])

  function refreshEvents() {
    setLoading(true)
    setError('')
    setReloadKey(previous => previous + 1)
  }

  function handleSuccess(message) {
    setModal(null)
    setSuccess(message)
    refreshEvents()
  }

  function openModal(type, event = null) {
    setSuccess('')
    setModal({ type, event })
  }

  const totalSeats = events.reduce(
    (total, event) => total + event.seats_available,
    0
  )

  const soldOutEvents = events.filter(
    event => event.seats_available === 0
  ).length

  return (
    <div className="space-y-8">

      <section className="rounded-3xl bg-gradient-to-br from-indigo-950 to-violet-700 p-8 text-white sm:p-10">

        <ShieldCheck
          size={38}
          className="mb-4 text-violet-300"
        />

        <h1 className="text-4xl font-bold">
          Admin Dashboard
        </h1>

        <p className="mt-3 text-indigo-200">
          Manage upcoming events, ticket inventory and event details.
        </p>

      </section>

      {!loading && !error && (
        <section className="grid gap-5 sm:grid-cols-3">

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

            <CalendarDays
              className="mb-4 text-violet-600"
              size={26}
            />

            <p className="text-sm text-slate-500">
              Upcoming events
            </p>

            <p className="mt-2 text-3xl font-bold">
              {events.length}
            </p>

          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

            <Ticket
              className="mb-4 text-green-600"
              size={26}
            />

            <p className="text-sm text-slate-500">
              Available seats
            </p>

            <p className="mt-2 text-3xl font-bold">
              {totalSeats}
            </p>

          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">

            <Ticket
              className="mb-4 text-red-600"
              size={26}
            />

            <p className="text-sm text-slate-500">
              Sold out events
            </p>

            <p className="mt-2 text-3xl font-bold">
              {soldOutEvents}
            </p>

          </div>

        </section>
      )}

      <section className="space-y-5">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <h2 className="text-2xl font-bold text-slate-900">
            Manage Events
          </h2>

          <div className="flex flex-wrap gap-3">

            <button
              type="button"
              disabled={loading}
              onClick={refreshEvents}
              className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-3 font-medium hover:bg-slate-100 disabled:opacity-50"
            >
              <RefreshCw size={17} />
              Refresh
            </button>

            <button
              type="button"
              onClick={() => openModal('create')}
              className="flex items-center gap-2 rounded-lg bg-violet-600 px-5 py-3 font-semibold text-white hover:bg-violet-700"
            >
              <Plus size={19} />
              Create event
            </button>

          </div>

        </div>

        <ErrorMessage message={error} />

        {success && (
          <div
            role="status"
            className="rounded-xl border border-green-200 bg-green-50 p-4 text-green-700"
          >
            {success}
          </div>
        )}

        {loading ? (
          <LoadingSpinner message="Loading events..." />
        ) : !error && events.length === 0 ? (
          <EmptyState
            title="No events found"
            description="Create an event to start selling tickets."
          />
        ) : !error ? (
          <AdminEventTable
            events={events}
            onEdit={event => openModal('edit', event)}
            onDelete={event => openModal('delete', event)}
            onAddSeats={event => openModal('seats', event)}
          />
        ) : null}

      </section>

      {(modal?.type === 'create' ||
        modal?.type === 'edit') && (
        <EventFormModal
          event={modal.event}
          onClose={() => setModal(null)}
          onSuccess={() =>
            handleSuccess(
              modal.type === 'create'
                ? 'Event created successfully.'
                : 'Event updated successfully.'
            )
          }
        />
      )}

      {modal?.type === 'seats' && (
        <AddSeatsModal
          event={modal.event}
          onClose={() => setModal(null)}
          onSuccess={() =>
            handleSuccess('Seats added successfully.')
          }
        />
      )}

      {modal?.type === 'delete' && (
        <DeleteEventModal
          event={modal.event}
          onClose={() => setModal(null)}
          onSuccess={() =>
            handleSuccess('Event deleted successfully.')
          }
        />
      )}

    </div>
  )
}