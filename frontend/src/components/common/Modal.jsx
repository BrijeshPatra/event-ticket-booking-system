import { useEffect, useRef, useId } from 'react'
import { X } from 'lucide-react'

export default function Modal({
  title,
  children,
  onClose,
  busy = false,
}) {
  const dialogRef = useRef(null)
  const titleId = useId()

  useEffect(() => {
    const dialog = dialogRef.current
    const previousFocus = document.activeElement

    if (typeof dialog.showModal === 'function') {
      dialog.showModal()
    } else {
      dialog.setAttribute('open', '')
    }

    return () => {
      if (typeof dialog.close === 'function') {
        dialog.close()
      }

      previousFocus?.focus()
    }
  }, [])

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      aria-modal="true"
      onCancel={(event) => {
        event.preventDefault()
        if (!busy) onClose()
      }}
      className="fixed inset-0 m-auto max-h-[90vh] w-[calc(100%-2rem)] max-w-lg overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl backdrop:bg-slate-950/60"
    >
      <div className="mb-6 flex items-center justify-between gap-4">
        <h2
          id={titleId}
          className="text-xl font-bold text-slate-900"
        >
          {title}
        </h2>

        <button
          type="button"
          aria-label="Close"
          disabled={busy}
          onClick={onClose}
          className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 disabled:opacity-50"
        >
          <X size={22} />
        </button>
      </div>

      {children}
    </dialog>
  )
}