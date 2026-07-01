import { NavLink, useNavigate } from 'react-router-dom'
import { BookOpen, MessageCircle, PenLine, BarChart2, Home, LogOut, FlaskConical } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'

const NAV = [
  { to: '/', icon: Home, label: 'Home' },
  { to: '/learn', icon: BookOpen, label: 'Learn' },
  { to: '/solve', icon: PenLine, label: 'Solve' },
  { to: '/practice', icon: FlaskConical, label: 'Practice' },
  { to: '/chat', icon: MessageCircle, label: 'Chat Tutor' },
  { to: '/progress', icon: BarChart2, label: 'My Progress' },
]

function avatarColor(seed) {
  const colors = ['bg-indigo-100 text-indigo-700', 'bg-teal-100 text-teal-700', 'bg-rose-100 text-rose-700', 'bg-amber-100 text-amber-700']
  const idx = seed ? parseInt(seed.slice(0, 2), 16) % colors.length : 0
  return colors[idx]
}

export default function Sidebar() {
  const { student, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <aside className="w-60 min-w-60 h-screen bg-white border-r border-gray-100 flex flex-col py-5 px-3">
      {/* Logo */}
      <div className="flex items-center gap-2 px-2 mb-6">
        <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
          <BookOpen size={16} className="text-white" />
        </div>
        <span className="font-semibold text-gray-900 text-[15px]">AI Tutor</span>
      </div>

      {/* Student card */}
      {student && (
        <div className="card p-3 mb-5">
          <div className="flex items-center gap-2.5">
            <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold text-sm flex-shrink-0 ${avatarColor(student.avatar_seed)}`}>
              {student.name?.charAt(0).toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="font-medium text-gray-900 text-sm truncate">{student.name}</p>
              <p className="text-xs text-gray-500 truncate">{student.grade} · {student.board}</p>
            </div>
          </div>
          <div className="flex gap-1.5 mt-2.5 flex-wrap">
            {student.subjects?.map(s => (
              <span key={s} className="text-[11px] bg-primary-soft text-primary px-2 py-0.5 rounded-full">
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Nav */}
      <nav className="flex-1 space-y-0.5">
        {NAV.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                isActive
                  ? 'bg-primary-soft text-primary font-medium'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              }`
            }
          >
            <Icon size={17} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Logout */}
      <button
        onClick={handleLogout}
        className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-gray-500 hover:bg-gray-50 hover:text-gray-700 transition-colors mt-2"
      >
        <LogOut size={17} />
        Sign out
      </button>
    </aside>
  )
}
