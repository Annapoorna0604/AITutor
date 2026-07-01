import { useEffect, useState } from 'react'
import { BarChart2, Flame, BookOpen, CheckCircle } from 'lucide-react'
import { getProgress } from '../api/client'

export default function ProgressPage() {
  const [progress, setProgress] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getProgress().then(setProgress).catch(() => {}).finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div className="flex-1 flex items-center justify-center text-gray-400">
      <div className="w-6 h-6 border-2 border-primary/30 border-t-primary rounded-full animate-spin" />
    </div>
  )

  if (!progress) return (
    <div className="p-6 text-gray-500 text-sm">Could not load progress. Try again later.</div>
  )

  // Group by subject
  const bySubject = {}
  for (const s of progress.subjects) {
    if (!bySubject[s.subject]) bySubject[s.subject] = []
    bySubject[s.subject].push(s)
  }

  return (
    <div className="p-6 max-w-3xl mx-auto">
      <div className="flex items-center gap-2 mb-6">
        <BarChart2 size={20} className="text-primary" />
        <h1 className="text-xl font-bold text-gray-900">My Progress</h1>
      </div>

      {/* Top stats */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <StatCard icon={<Flame size={18} className="text-orange-500" />} value={progress.streak_days} label="Day Streak" bg="bg-orange-50" />
        <StatCard icon={<CheckCircle size={18} className="text-green-600" />} value={progress.total_problems} label="Problems Solved" bg="bg-green-50" />
        <StatCard icon={<BookOpen size={18} className="text-primary" />} value={progress.total_sessions} label="Study Sessions" bg="bg-primary-soft" />
      </div>

      {/* Unlocked Badges */}
      {progress.badges && progress.badges.length > 0 && (
        <div className="mb-8">
          <h2 className="font-semibold text-gray-800 mb-3 text-sm uppercase tracking-wide">Unlocked Badges</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {progress.badges.map(badge => (
              <div key={badge.id} className="card p-4 flex flex-col items-center text-center border border-gray-100 bg-white hover:shadow-sm transition-all">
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

      {/* By subject */}
      {Object.keys(bySubject).length === 0 ? (
        <div className="card p-8 text-center text-gray-400 text-sm">
          <p>No progress data yet.</p>
          <p className="mt-1">Start solving problems to see your stats here!</p>
        </div>
      ) : (
        Object.entries(bySubject).map(([subject, topics]) => (
          <div key={subject} className="mb-6">
            <h2 className="font-semibold text-gray-800 mb-3 text-sm uppercase tracking-wide">{subject}</h2>
            <div className="card overflow-hidden">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100 bg-gray-50 text-xs text-gray-500">
                    <th className="text-left px-4 py-2.5 font-medium">Topic</th>
                    <th className="text-center px-4 py-2.5 font-medium">Solved</th>
                    <th className="text-center px-4 py-2.5 font-medium">Avg Score</th>
                    <th className="text-right px-4 py-2.5 font-medium">Last Practiced</th>
                  </tr>
                </thead>
                <tbody>
                  {topics.map((t, i) => (
                    <tr key={i} className="border-b border-gray-50 last:border-0 hover:bg-gray-50">
                      <td className="px-4 py-3 text-gray-900">{t.topic}</td>
                      <td className="px-4 py-3 text-center text-gray-700">{t.problems_solved}</td>
                      <td className="px-4 py-3 text-center">
                        <ScoreBadge score={t.avg_score} />
                      </td>
                      <td className="px-4 py-3 text-right text-gray-400 text-xs">
                        {t.last_practiced ? new Date(t.last_practiced).toLocaleDateString() : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))
      )}
    </div>
  )
}

function StatCard({ icon, value, label, bg }) {
  return (
    <div className={`card p-4 flex flex-col items-center gap-1.5 ${bg}`}>
      {icon}
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      <p className="text-xs text-gray-500">{label}</p>
    </div>
  )
}

function ScoreBadge({ score }) {
  const pct = Math.round(score * 100)
  const color = pct >= 80 ? 'text-green-700 bg-green-50' : pct >= 50 ? 'text-amber-700 bg-amber-50' : 'text-red-700 bg-red-50'
  return <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${color}`}>{pct}%</span>
}
