import { CalendarDays, MapPin, Ticket, Clock } from 'lucide-react'

import {
  formatDate,
  formatPrice,
  hasEventStarted,
} from '../../utils/formatters'

export default function BookingCard({ booking, onCancel }) {
  const cancelled = booking.status === 'cancelled'

  const started = hasEventStarted(
    booking.event.event_datetime
  )

  const canCancel =
    booking.status === 'confirmed' && !started

  return (
    <article className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">

      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 bg-slate-50 p-5">

        <span className="text-sm font-medium text-slate-500">
          Booking #{booking.id}
        </span>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
            cancelled
              ? 'bg-red-100 text-red-700'
              : 'bg-green-100 text-green-700'
          }`}
        >
          {booking.status}
        </span>

      </div>

      <div className="space-y-5 p-5">

        <div>
          <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-violet-600">
            {booking.event.category}
          </p>

          <h2 className="text-xl font-bold">
            {booking.event.name}
          </h2>
        </div>

        <div className="space-y-3 text-sm text-slate-600">

          <p className="flex items-center gap-2">
            <MapPin size={17} className="text-violet-600" />
            {booking.event.venue}
          </p>

          <p className="flex items-center gap-2">
            <CalendarDays size={17} className="text-violet-600" />
            {formatDate(booking.event.event_datetime)}
          </p>

          <p className="flex items-center gap-2">
            <Ticket size={17} className="text-violet-600" />
            {booking.tickets} ticket(s)
          </p>

          <p className="flex items-center gap-2">
            <Clock size={17} className="text-violet-600" />
            Booked on {formatDate(booking.booked_at)}
          </p>

        </div>

        <div className="border-t border-slate-100 pt-4">

          <p className="text-sm text-slate-500">
            Total booking amount
          </p>

          <p className="mt-1 text-2xl font-bold">
            {formatPrice(booking.total_price)}
          </p>

        </div>

        <button
          type="button"
          disabled={!canCancel}
          onClick={() => onCancel(booking)}
          className="w-full rounded-lg border border-red-200 py-3 font-medium text-red-600 hover:bg-red-50 disabled:border-slate-200 disabled:bg-slate-100 disabled:text-slate-400"
        >
          Cancel booking
        </button>

        {!canCancel && (
          <p className="text-center text-xs text-slate-500">
            {cancelled
              ? 'This booking has been cancelled.'
              : 'Cancellation is unavailable after the event starts.'}
          </p>
        )}

      </div>
    </article>
  )
}