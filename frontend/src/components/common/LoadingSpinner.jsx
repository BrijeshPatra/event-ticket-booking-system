import { LoaderCircle } from 'lucide-react'

export default function LoadingSpinner({
  message = 'Loading...',
}) {
  return (
    <div
      role="status"
      className="flex flex-col items-center justify-center gap-3 py-16 text-slate-500"
    >
      <LoaderCircle
        size={32}
        className="animate-spin text-violet-600"
        aria-hidden="true"
      />

      <p>{message}</p>
    </div>
  )
}