import { Ticket } from 'lucide-react'

export default function AuthLayout({ title, subtitle, children }) {
  return (
    <main className="min-h-screen grid lg:grid-cols-2 bg-white">
      <section className="hidden lg:flex flex-col justify-between bg-indigo-950 text-white p-14">
        <div className="flex items-center gap-3 text-2xl font-bold">
          <Ticket className="text-violet-400" />
          Evently
        </div>

        <div>
          <h2 className="text-6xl font-bold leading-tight">
            Discover.<br />
            Book.<br />
            <span className="text-violet-400">Experience.</span>
          </h2>

          <p className="mt-6 text-lg text-indigo-200">
            Your next great experience starts here.
          </p>
        </div>

        <p className="text-sm text-indigo-300">
          © 2026 Evently
        </p>
      </section>

      <section className="flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md">
          <div className="lg:hidden flex items-center gap-2 mb-8 text-violet-700 text-2xl font-bold">
            <Ticket />
            Evently
          </div>

          <h1 className="text-3xl font-bold text-slate-900">
            {title}
          </h1>

          <p className="mt-2 mb-8 text-slate-500">
            {subtitle}
          </p>

          {children}
        </div>
      </section>
    </main>
  )
}