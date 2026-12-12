import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-50 p-6 text-center">
      <p className="text-7xl font-bold text-violet-600">
        404
      </p>

      <h1 className="mt-4 text-3xl font-bold">
        Page not found
      </h1>

      <Link
        to="/"
        className="mt-6 rounded-lg bg-violet-600 px-6 py-3 text-white"
      >
        Go to homepage
      </Link>
    </main>
  )
}