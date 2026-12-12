export default function FormInput({ label, id, ...props }) {
  return (
    <div>
      <label
        htmlFor={id}
        className="block mb-2 text-sm font-medium text-slate-700"
      >
        {label}
      </label>

      <input
        id={id}
        className="w-full rounded-lg border border-slate-300 px-4 py-3 outline-none focus:border-violet-600 focus:ring-2 focus:ring-violet-200"
        {...props}
      />
    </div>
  )
}