import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BookOpen, PenLine, FlaskConical, MessageCircle, BarChart2, ArrowRight } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { getProgress, getSessions } from '../api/client'

const QUICK_ACTIONS = [
  { to: '/learn', icon: BookOpen, label: 'Learn a Concept', color: 'bg-teal-50 text-teal-700 border-teal-100', desc: 'Explore topics with explanations' },
  { to: '/solve', icon: PenLine, label: 'Solve a Problem', color: 'bg-indigo-50 text-indigo-700 border-indigo-100', desc: 'Step-by-step guided solving' },
  { to: '/practice', icon: FlaskConical, label: 'Practice Problems', color: 'bg-amber-50 text-amber-700 border-amber-100', desc: 'AI-generated question sets' },
  { to: '/chat', icon: MessageCircle, label: 'Chat with Tutor', color: 'bg-rose-50 text-rose-700 border-rose-100', desc: 'Ask anything freely' },
]

export default function HomePage() {
  const { student } = useAuth()
  const [progress, setProgress] = useState(null)
  const [sessions, setSessions] = useState([])

  useEffect(() => {
    getProgress().then(setProgress).catch(() => {})
    getSessions().then(setSessions).catch(() => {})
  }, [])

  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'
  const firstName = student?.name?.split(' ')[0] || 'there'

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">{greeting}, {firstName}! 👋</h1>
        <p className="text-gray-500 mt-1 text-sm">{student?.grade} · {student?.board}</p>
      </div>

      {/* Stats row */}
      {progress && (
        <div className="grid grid-cols-3 gap-4 mb-8">
          <StatCard label="Problems Solved" value={progress.total_problems} />
          <StatCard label="Study Sessions" value={progress.total_sessions} />
          <StatCard label="Day Streak 🔥" value={progress.streak_days} highlight />
        </div>
      )}

      {/* Suggested for You */}
      {progress && progress.recommendations && progress.recommendations.length > 0 && (
        <div className="mb-8">
          <h2 className="text-base font-semibold text-gray-900 mb-3">Suggested for You</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {progress.recommendations.slice(0, 2).map((rec, i) => (
              <div
                key={i}
                className={`card p-4 border flex gap-3 ${
                  rec.type === 'weakness'
                    ? 'border-red-100 bg-red-50/20'
                    : 'border-indigo-100 bg-indigo-50/20'
                }`}
              >
                <div className="mt-0.5 text-lg">
                  {rec.type === 'weakness' ? '⚠️' : '💡'}
                </div>
                <div>
                  <p className={`font-semibold text-[10px] uppercase tracking-wider ${
                    rec.type === 'weakness' ? 'text-red-700' : 'text-indigo-700'
                  }`}>
                    {rec.subject} · {rec.type === 'weakness' ? 'Focus Area' : 'Syllabus Topic'}
                  </p>
                  <p className="font-bold text-gray-900 text-sm mt-0.5">{rec.topic}</p>
                  <p className="text-xs text-gray-500 mt-1 leading-relaxed">{rec.reason}</p>
                  <Link
                    to={`/practice?subject=${rec.subject}&topic=${rec.topic}`}
                    className={`inline-flex items-center gap-1 text-xs font-semibold mt-3 ${
                      rec.type === 'weakness'
                        ? 'text-red-700 hover:text-red-800'
                        : 'text-indigo-700 hover:text-indigo-800'
                    }`}
                  >
                    Start Practice →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Quick actions */}
      <h2 className="text-base font-semibold text-gray-900 mb-3">What would you like to do?</h2>
      <div className="grid grid-cols-2 gap-3 mb-8">
        {QUICK_ACTIONS.map(({ to, icon: Icon, label, color, desc }) => (
          <Link key={to} to={to}
            className={`card p-4 flex items-start gap-3 hover:shadow-md transition-all border ${color} group`}>
            <div className="mt-0.5"><Icon size={20} /></div>
            <div>
              <p className="font-medium text-sm">{label}</p>
              <p className="text-xs opacity-70 mt-0.5">{desc}</p>
            </div>
            <ArrowRight size={14} className="ml-auto mt-0.5 opacity-0 group-hover:opacity-100 transition-opacity" />
          </Link>
        ))}
      </div>

      {/* Unlocked Badges */}
      {progress && progress.badges && progress.badges.length > 0 && (
        <div className="mb-8">
          <h2 className="text-base font-semibold text-gray-900 mb-3">Your Badges ({progress.badges.length})</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {progress.badges.map(badge => (
              <div key={badge.id} className="card p-4 flex flex-col items-center text-center border border-gray-100 hover:shadow-sm transition-all bg-white">
                <div className="text-3xl mb-2">{badge.icon}</div>
                <p className="font-bold text-gray-900 text-xs truncate max-w-full" title={badge.name}>
                  {badge.name}
                </p>
                <p className="text-[10px] text-gray-500 mt-1 leading-normal">
                  {badge.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent sessions */}
      {sessions.length > 0 && (
        <div>
          <h2 className="text-base font-semibold text-gray-900 mb-3">Recent Sessions</h2>
          <div className="space-y-2">
            {sessions.slice(0, 5).map(s => (
              <div key={s.id} className="card px-4 py-3 flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg bg-primary-soft flex items-center justify-center flex-shrink-0">
                  <BookOpen size={14} className="text-primary" />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {s.topic || s.subject || 'General chat'}
                  </p>
                  <p className="text-xs text-gray-400">
                    {s.subject} · {new Date(s.last_active_at).toLocaleDateString()}
                  </p>
                </div>
                <span className="text-xs text-gray-400 flex-shrink-0 ml-auto capitalize">{s.mode}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({ label, value, highlight }) {
  return (
    <div className={`card p-4 text-center ${highlight ? 'border-primary/20 bg-primary-soft' : ''}`}>
      <p className={`text-2xl font-bold ${highlight ? 'text-primary' : 'text-gray-900'}`}>{value}</p>
      <p className="text-xs text-gray-500 mt-1">{label}</p>
    </div>
  )
}
