import {
  CalendarDays,
  MapPin,
  Users,
  Music,
  Trophy,
  Laptop,
  Utensils,
  Ticket,
  ArrowRight,
} from 'lucide-react'

import {
  formatPrice,
  formatDate,
  hasEventStarted,
} from '../../utils/formatters'

function getCategoryStyle(category) {
  const value = category.toLowerCase()

  if (/music|concert/.test(value)) {
    return {
      Icon: Music,
      style: 'from-violet-600 to-purple-900',
    }
  }

  if (/sport/.test(value)) {
    return {
      Icon: Trophy,
      style: 'from-emerald-500 to-teal-800',
    }
  }

  if (/tech|conference/.test(value)) {
    return {
      Icon: Laptop,
      style: 'from-blue-500 to-indigo-800',
    }
  }

  if (/food/.test(value)) {
    return {
      Icon: Utensils,
      style: 'from-orange-400 to-red-700',
    }
  }

  return {
    Icon: Ticket,
    style: 'from-indigo-500 to-violet-800',
  }
}

export default function EventCard({ event, onBook }) {
  const { Icon, style } = getCategoryStyle(event.category)

  const soldOut = event.seats_available <= 0
  const started = hasEventStarted(event.event_datetime)

  return (
    <article className="flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition-shadow hover:shadow-lg">

      <div
        className={`relative flex h-44 items-center justify-center bg-gradient-to-br ${style}`}
      >
        <Icon
          size={72}
          strokeWidth={1.3}
          className="text-white/80"
          aria-hidden="true"
        />

        <span className="absolute left-4 top-4 rounded-full bg-white/90 px-3 py-1 text-xs font-semibold text-slate-800">
          {event.category}
        </span>
      </div>

      <div className="flex flex-1 flex-col p-5">

        <h2 className="mb-4 text-xl font-bold text-slate-900 break-words">
          {event.name}
        </h2>

        <div className="space-y-3 text-sm text-slate-600">

          <p className="flex items-center gap-2">
            <MapPin size={17} className="shrink-0 text-violet-600" />
            {event.venue}
          </p>

          <p className="flex items-center gap-2">
            <CalendarDays size={17} className="shrink-0 text-violet-600" />
            {formatDate(event.event_datetime)}
          </p>

          <p className="flex items-center gap-2">
            <Users size={17} className="shrink-0 text-violet-600" />
            {event.seats_available} seats available
          </p>

        </div>

        <div className="mt-auto pt-5">

          <div className="mb-4 border-t border-slate-100 pt-4">
            <p className="text-xs text-slate-500">
              Price per ticket
            </p>

            <p className="text-2xl font-bold text-slate-900">
              {formatPrice(event.ticket_price)}
            </p>
          </div>

          <button
            type="button"
            disabled={soldOut || started}
            onClick={() => onBook?.(event)}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 py-3 font-semibold text-white transition-colors hover:bg-violet-700 disabled:bg-slate-200 disabled:text-slate-500"
          >
            {started
              ? 'Event started'
              : soldOut
                ? 'Sold out'
                : 'Book now'}

            {!soldOut && !started && (
              <ArrowRight size={17} aria-hidden="true" />
            )}
          </button>

        </div>
      </div>
    </article>
  )
}