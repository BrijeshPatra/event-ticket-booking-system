import { Pencil, Plus, Trash2 } from 'lucide-react'
import {
  formatDate,
  formatPrice,
} from '../../utils/formatters'

export default function AdminEventTable({
  events,
  onEdit,
  onDelete,
  onAddSeats,
}) {
  return (
    <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">

      <table className="w-full whitespace-nowrap text-left text-sm">

        <thead className="bg-slate-50 text-slate-600">
          <tr>
            {[
              'Event',
              'Venue',
              'Date and time',
              'Price',
              'Seats',
              'Actions',
            ].map(heading => (
              <th
                key={heading}
                scope="col"
                className="px-5 py-4 font-semibold"
              >
                {heading}
              </th>
            ))}
          </tr>
        </thead>

        <tbody className="divide-y divide-slate-100">

          {events.map(event => (
            <tr key={event.id} className="hover:bg-slate-50">

              <td className="px-5 py-5">
                <p className="font-semibold text-slate-900">
                  {event.name}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  {event.event_code}
                </p>

                <p className="mt-1 text-xs text-violet-600">
                  {event.category}
                </p>
              </td>

              <td className="px-5 py-5">
                {event.venue}
              </td>

              <td className="px-5 py-5">
                {formatDate(event.event_datetime)}
              </td>

              <td className="px-5 py-5 font-medium">
                {formatPrice(event.ticket_price)}
              </td>

              <td className="px-5 py-5">
                <span className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  event.seats_available > 0
                    ? 'bg-green-100 text-green-700'
                    : 'bg-red-100 text-red-700'
                }`}>
                  {event.seats_available}
                </span>
              </td>

              <td className="px-5 py-5">

                <div className="flex gap-2">

                  <button
                    type="button"
                    aria-label="Edit event"
                    title="Edit event"
                    onClick={() => onEdit(event)}
                    className="rounded-lg bg-blue-50 p-2.5 text-blue-600 hover:bg-blue-100"
                  >
                    <Pencil size={17} />
                  </button>

                  <button
                    type="button"
                    aria-label="Add seats"
                    title="Add seats"
                    onClick={() => onAddSeats(event)}
                    className="rounded-lg bg-green-50 p-2.5 text-green-600 hover:bg-green-100"
                  >
                    <Plus size={17} />
                  </button>

                  <button
                    type="button"
                    aria-label="Delete event"
                    title="Delete event"
                    onClick={() => onDelete(event)}
                    className="rounded-lg bg-red-50 p-2.5 text-red-600 hover:bg-red-100"
                  >
                    <Trash2 size={17} />
                  </button>

                </div>

              </td>
            </tr>
          ))}

        </tbody>
      </table>
    </div>
  )
}