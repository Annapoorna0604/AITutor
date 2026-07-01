import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { BookOpen, Check } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const GRADES = [
  'KG', 'Class 1', 'Class 2', 'Class 3', 'Class 4', 'Class 5',
  'Class 6', 'Class 7', 'Class 8', 'Class 9', 'Class 10',
  'Class 11', 'Class 12', 'JEE / CET Aspirant',
]
const BOARDS = ['CBSE', 'ICSE', 'State Board', 'JEE', 'CET', 'NEET']
const SUBJECTS = ['Math', 'Physics', 'Chemistry', 'Biology']

export default function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [step, setStep] = useState(1) // 1=profile, 2=credentials
  const [form, setForm] = useState({
    name: '', grade: '', board: '', subjects: [],
    username: '', email: '', password: '', confirmPassword: '',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const toggleSubject = (s) => {
    setForm(f => ({
      ...f,
      subjects: f.subjects.includes(s) ? f.subjects.filter(x => x !== s) : [...f.subjects, s],
    }))
  }

  const handleNext = (e) => {
    e.preventDefault()
    if (!form.name || !form.grade || !form.board || form.subjects.length === 0) {
      setError('Please fill all fields and select at least one subject.')
      return
    }
    setError('')
    setStep(2)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.password !== form.confirmPassword) {
      setError('Passwords do not match.')
      return
    }
    setLoading(true)
    try {
      await register({
        name: form.name, grade: form.grade, board: form.board, subjects: form.subjects,
        username: form.username, email: form.email, password: form.password,
      })
      navigate('/')
    } catch (err) {
      setError(err?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-surface flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="flex flex-col items-center mb-8">
          <div className="w-12 h-12 rounded-2xl bg-primary flex items-center justify-center mb-3">
            <BookOpen size={22} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Create your account</h1>
          <p className="text-sm text-gray-500 mt-1">Step {step} of 2 — {step === 1 ? 'Your profile' : 'Login details'}</p>
        </div>

        <div className="card p-6">
          {/* Step indicator */}
          <div className="flex gap-2 mb-6">
            {[1, 2].map(s => (
              <div key={s} className={`h-1.5 flex-1 rounded-full transition-colors ${s <= step ? 'bg-primary' : 'bg-gray-100'}`} />
            ))}
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-3 py-2.5 rounded-lg mb-4">
              {error}
            </div>
          )}

          {step === 1 ? (
            <form onSubmit={handleNext} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Your name</label>
                <input className="input" placeholder="e.g. Arjun Sharma" value={form.name}
                  onChange={e => setForm(f => ({ ...f, name: e.target.value }))} required />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Grade / Class</label>
                <select className="input" value={form.grade} onChange={e => setForm(f => ({ ...f, grade: e.target.value }))} required>
                  <option value="">Select your grade</option>
                  {GRADES.map(g => <option key={g} value={g}>{g}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Board / Exam</label>
                <select className="input" value={form.board} onChange={e => setForm(f => ({ ...f, board: e.target.value }))} required>
                  <option value="">Select board</option>
                  {BOARDS.map(b => <option key={b} value={b}>{b}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Subjects (select all that apply)</label>
                <div className="grid grid-cols-2 gap-2">
                  {SUBJECTS.map(s => (
                    <button
                      type="button" key={s}
                      onClick={() => toggleSubject(s)}
                      className={`flex items-center gap-2 px-3 py-2.5 rounded-lg border text-sm transition-all ${
                        form.subjects.includes(s)
                          ? 'border-primary bg-primary-soft text-primary font-medium'
                          : 'border-gray-200 text-gray-600 hover:border-gray-300'
                      }`}
                    >
                      <div className={`w-4 h-4 rounded flex items-center justify-center flex-shrink-0 ${form.subjects.includes(s) ? 'bg-primary' : 'border border-gray-300'}`}>
                        {form.subjects.includes(s) && <Check size={10} className="text-white" />}
                      </div>
                      {s}
                    </button>
                  ))}
                </div>
              </div>
              <button type="submit" className="btn-primary w-full">Continue →</button>
            </form>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
                <input className="input" placeholder="e.g. arjun_2024" value={form.username}
                  onChange={e => setForm(f => ({ ...f, username: e.target.value }))} required autoComplete="username" />
                <p className="text-xs text-gray-400 mt-1">Letters, numbers, underscores only</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input type="email" className="input" placeholder="your@email.com" value={form.email}
                  onChange={e => setForm(f => ({ ...f, email: e.target.value }))} required autoComplete="email" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
                <input type="password" className="input" placeholder="Min. 8 characters" value={form.password}
                  onChange={e => setForm(f => ({ ...f, password: e.target.value }))} required autoComplete="new-password" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Confirm password</label>
                <input type="password" className="input" placeholder="Repeat password" value={form.confirmPassword}
                  onChange={e => setForm(f => ({ ...f, confirmPassword: e.target.value }))} required />
              </div>
              <div className="flex gap-3">
                <button type="button" onClick={() => setStep(1)} className="btn-secondary flex-1">← Back</button>
                <button type="submit" disabled={loading} className="btn-primary flex-1 justify-center flex">
                  {loading ? <span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" /> : 'Create account'}
                </button>
              </div>
            </form>
          )}

          <p className="text-sm text-center text-gray-500 mt-4">
            Already have an account?{' '}
            <Link to="/login" className="text-primary font-medium hover:underline">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
