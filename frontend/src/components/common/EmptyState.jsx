import { CalendarX } from 'lucide-react'

export default function EmptyState({
  title,
  description,
}) {
  return (
    <div className="flex flex-col items-center rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">

      <div className="mb-4 rounded-full bg-violet-100 p-5">
        <CalendarX
          size={36}
          className="text-violet-600"
          aria-hidden="true"
        />
      </div>

      <h2 className="text-xl font-semibold text-slate-900">
        {title}
      </h2>

      <p className="mt-2 text-sm text-slate-500">
        {description}
      </p>

    </div>
  )
}