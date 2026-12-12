import { NavLink, Link, useNavigate } from 'react-router-dom'
import { Ticket, CalendarDays, LogOut, Shield } from 'lucide-react'
import { useAuth } from '../../hooks/useAuth'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  const linkStyle = ({ isActive }) =>
    `flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium ${
      isActive
        ? 'bg-violet-100 text-violet-700'
        : 'text-slate-600 hover:bg-slate-100'
    }`

  return (
    <header className="border-b border-slate-200 bg-white">
      <nav
        aria-label="Main navigation"
        className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6"
      >
        <Link
          to="/"
          className="flex items-center gap-2 text-2xl font-bold text-violet-700"
        >
          <Ticket />
          Evently
        </Link>

        <div className="flex flex-wrap items-center gap-2">
          <NavLink to="/" end className={linkStyle}>
            <CalendarDays size={18} />
            Explore
          </NavLink>

          <NavLink to="/my-bookings" className={linkStyle}>
            <Ticket size={18} />
            My Bookings
          </NavLink>

          {user?.role === 'admin' && (
            <NavLink to="/admin" className={linkStyle}>
              <Shield size={18} />
              Admin
            </NavLink>
          )}
        </div>

        <div className="flex items-center gap-3">
          <span className="hidden sm:block text-sm text-slate-600">
            {user?.name}
          </span>

          <button
            onClick={handleLogout}
            className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm hover:bg-slate-100"
          >
            <LogOut size={16} />
            Logout
          </button>
        </div>
      </nav>
    </header>
  )
}