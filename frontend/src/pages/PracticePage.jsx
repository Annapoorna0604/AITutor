import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { FlaskConical, ChevronRight, CheckCircle, XCircle, Lightbulb } from 'lucide-react'
import { generatePractice, submitAttempt } from '../api/client'
import { useAuth } from '../context/AuthContext'
import { useSession } from '../context/SessionContext'
import MathRenderer from '../components/ui/MathRenderer'

const DIFFICULTIES = ['easy', 'medium', 'hard']
const TYPES = [
  { value: 'mcq', label: 'MCQ' },
  { value: 'short_answer', label: 'Short Answer' },
  { value: 'long_answer', label: 'Long Answer' },
]

const TOPIC_SUGGESTIONS_BY_CATEGORY = {
  primary: {
    Math: [
      'Addition & Subtraction', 'Multiplication Tables', 'Fractions & Decimals', 
      'Shapes & Symmetry', 'Word Problems', 'Place Value & Number Names', 
      'Measurement (Length & Weight)', 'Time & Calendar', 'Money Math', 'Basic Patterns'
    ],
    Physics: [
      'Light & Shadows', 'Forces & Friction', 'States of Matter', 
      'Sound & Vibration', 'Simple Machines (Levers & Pulleys)', 'Earth, Sun & Moon',
      'Magnetism Basics', 'Heat Transfer Basics'
    ],
    Chemistry: [
      'Water & Solutions', 'Air & Atmosphere', 'Properties of Materials', 
      'Recycling & Waste Management', 'Physical vs Chemical Changes', 'Natural & Synthetic Fibres'
    ],
    Biology: [
      'Plants & Photosynthesis', 'Animals & Habitats', 'Human Body Organs', 
      'Food, Nutrition & Health', 'Life Cycles of Animals', 'Seed Germination', 'Plant Adaptations'
    ],
  },
  middle: {
    Math: [
      'Integers & Decimals', 'Ratios & Proportions', 'Simple Equations', 
      'Basic Geometry (Angles & Triangles)', 'Data Handling & Probability', 
      'Profit, Loss & Simple Interest', 'Exponents & Powers', 'Squares & Square Roots', 
      'Factorisation', 'Mensuration (Area & Perimeter)'
    ],
    Physics: [
      'Light (Reflection & Refraction)', 'Electricity & Circuits', 'Heat & Temperature Transfer', 
      'Force & Pressure', 'Sound Propagation', 'Friction & Drag', 'Motion & Time', 'Stars & Solar System'
    ],
    Chemistry: [
      'Physical & Chemical Changes', 'Acids, Bases & Salts', 'Coal, Petroleum & Combustion', 
      'Synthetic Fibres & Plastics', 'Metals & Non-metals', 'Structure of the Atom', 'Water Pollution'
    ],
    Biology: [
      'Cell Structure & Functions', 'Microorganisms: Friend & Foe', 'Crop Production & Management', 
      'Conservation of Plants & Animals', 'Animal Reproduction & Adolescence', 'Respiration in Organisms'
    ],
  },
  high: {
    Math: [
      'Polynomials & Linear Equations', 'Quadratic Equations', 'Probability & Statistics', 
      'Arithmetic Progressions', 'Surface Areas & Volumes', 'Coordinate Geometry', 
      'Trigonometry & Applications', 'Triangles & Circles Theorems', 'Real Numbers'
    ],
    Physics: [
      'Motion & Equations of Motion', 'Force & Laws of Motion', 'Gravitation & Kepler\'s Laws', 
      'Work, Energy & Power', 'Electricity & Ohm\'s Law', 'Magnetic Effects of Current', 
      'Light: Reflection & Refraction', 'Human Eye & Colorful World'
    ],
    Chemistry: [
      'Chemical Reactions & Equations', 'Acids, Bases & Salts', 'Metals & Non-metals', 
      'Carbon & Its Compounds', 'Periodic Classification', 'Atoms & Molecules (Mole Concept)',
      'Matter in Our Surroundings', 'Is Matter Around Us Pure'
    ],
    Biology: [
      'Life Processes (Nutrition & Respiration)', 'Control & Coordination', 'How do Organisms Reproduce', 
      'Heredity & Evolution', 'Our Environment & Ecosystems', 'Cell: Fundamental Unit of Life', 
      'Tissues (Plant & Animal)', 'Diversity in Living Organisms'
    ],
  },
  higher: {
    Math: [
      'Sets, Relations & Functions', 'Calculus (Limits & Differentiation)', 'Integral Calculus', 
      'Matrices & Determinants', 'Vectors & 3D Geometry', 'Probability & Bayes Theorem', 
      'Permutations & Combinations', 'Complex Numbers & Quadratic Equations', 'Conic Sections'
    ],
    Physics: [
      'Kinematics & Mechanics', 'Rotational Dynamics', 'Gravitation & Planetary Motion', 
      'Thermodynamics & Kinetic Theory', 'Electrostatics & Coulomb\'s Law', 'Current Electricity', 
      'Magnetic Effects & Magnetism', 'Electromagnetic Induction & AC', 'Optics & Wave Physics', 'Modern Physics'
    ],
    Chemistry: [
      'Atomic Structure & Periodic Table', 'Chemical Bonding', 'Thermodynamics & Thermochemistry', 
      'Equilibrium (Chemical & Ionic)', 'Redox Reactions & Electrochemistry', 'Chemical Kinetics', 
      'General Organic Chemistry (GOC)', 'Hydrocarbons & Organic Synthesis', 'Coordination Compounds'
    ],
    Biology: [
      'Genetics & Molecular Basis', 'Biotechnology & Applications', 'Ecology & Environmental Issues', 
      'Plant Physiology', 'Human Physiology', 'Cell Cycle & Division', 'Human Health & Diseases'
    ],
  }
}

const getLetter = (str) => {
  if (!str) return '';
  const cleaned = str.trim();
  const match = cleaned.match(/^([A-D])(?:\s*[\).]\s*|\s+|$)/i);
  if (match) return match[1].toUpperCase();
  
  const matchAny = cleaned.match(/\b([A-D])\b/i);
  if (matchAny) return matchAny[1].toUpperCase();

  const first = cleaned.charAt(0).toUpperCase();
  if (first >= 'A' && first <= 'D') return first;
  return '';
}

export default function PracticePage() {
  const { student } = useAuth()
  const { activeSessions, startSession } = useSession()

  const getCategory = (grade) => {
    if (!grade) return 'high';
    const g = grade.toLowerCase();
    if (g.includes('kg') || g.includes('kindergarten')) {
      return 'primary';
    }
    const match = g.match(/\d+/);
    if (match) {
      const num = parseInt(match[0], 10);
      if (num >= 1 && num <= 5) return 'primary';
      if (num >= 6 && num <= 8) return 'middle';
      if (num >= 9 && num <= 10) return 'high';
      if (num >= 11 && num <= 12) return 'higher';
    }
    if (g.includes('jee') || g.includes('cet') || g.includes('neet') || g.includes('aspirant') || g.includes('higher')) {
      return 'higher';
    }
    if (g.includes('primary') || g.includes('elementary')) {
      return 'primary';
    }
    if (g.includes('middle') || g.includes('junior')) {
      return 'middle';
    }
    if (g.includes('high')) {
      return 'high';
    }
    return 'high';
  }

  const category = getCategory(student?.grade);
  const topicSuggestions = TOPIC_SUGGESTIONS_BY_CATEGORY[category] || TOPIC_SUGGESTIONS_BY_CATEGORY.high;

  const [searchParams] = useSearchParams()

  const [config, setConfig] = useState({
    subject: searchParams.get('subject') || student?.subjects?.[0] || 'Math',
    topic: searchParams.get('topic') || '',
    difficulty: 'medium',
    type: 'mcq',
    count: 5,
  })
  const [questions, setQuestions] = useState([])
  const [current, setCurrent] = useState(0)
  const [selected, setSelected] = useState(null)
  const [revealed, setRevealed] = useState(false)
  const [score, setScore] = useState({ correct: 0, total: 0 })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState(false)

  const generate = async () => {
    if (!config.topic.trim()) { setError('Please enter a topic.'); return }
    setError('')
    setLoading(true)
    try {
      let session = activeSessions['practice']
      if (!session || session.subject !== config.subject || session.topic !== config.topic) {
        session = await startSession({ subject: config.subject, topic: config.topic, mode: 'practice', key: 'practice' })
      }

      const qs = await generatePractice({ ...config, session_id: session.id })
      setQuestions(qs)
      setCurrent(0)
      setSelected(null)
      setRevealed(false)
      setScore({ correct: 0, total: 0 })
      setDone(false)
    } catch (e) {
      setError(e?.detail || 'Failed to generate problems. Is the AI provider running?')
    } finally {
      setLoading(false)
    }
  }

  const checkAnswer = () => {
    if (selected === null && config.type !== 'mcq') return
    setRevealed(true)
    const q = questions[current]
    let correct = false
    if (config.type === 'mcq') {
      const selectedLetter = getLetter(selected)
      const correctLetter = getLetter(q.correct_answer)
      if (selectedLetter && correctLetter) {
        correct = selectedLetter === correctLetter
      } else {
        correct = selected?.startsWith(q.correct_answer) || q.correct_answer?.startsWith(selected)
      }
    } else {
      correct = true  // for non-MCQ we just reveal; no auto-check
    }
    if (correct) setScore(s => ({ ...s, correct: s.correct + 1 }))
    setScore(s => ({ ...s, total: s.total + 1 }))

    // Submit attempt to backend
    const session = activeSessions['practice']
    if (session?.id) {
      submitAttempt({
        session_id: session.id,
        problem_text: q.question,
        subject: config.subject,
        topic: config.topic || 'General',
        difficulty: q.difficulty || config.difficulty,
        steps_total: 1,
        steps_correct: correct ? 1 : 0,
        hints_used: 0,
        completed: true
      }).catch(err => {
        console.error('Failed to submit attempt:', err)
      })
    }
  }

  const next = () => {
    if (current + 1 >= questions.length) {
      setDone(true)
    } else {
      setCurrent(c => c + 1)
      setSelected(null)
      setRevealed(false)
    }
  }

  const q = questions[current]

  return (
    <div className="flex flex-col h-full">
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-2">
        <FlaskConical size={18} className="text-amber-600" />
        <h1 className="font-semibold text-gray-900">Practice Problems</h1>
        {questions.length > 0 && !done && (
          <span className="text-xs bg-amber-50 text-amber-700 px-2 py-0.5 rounded-full ml-auto">
            {current + 1} / {questions.length}
          </span>
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-5">
        {/* Config panel */}
        {questions.length === 0 && !loading && (
          <div className="max-w-xl mx-auto">
            <div className="card p-5 space-y-4">
              <h2 className="font-medium text-gray-900">Configure your practice set</h2>

              {error && <div className="bg-red-50 text-red-700 text-sm px-3 py-2 rounded-lg border border-red-200">{error}</div>}

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Subject</label>
                  <select className="input" value={config.subject} onChange={e => setConfig(c => ({ ...c, subject: e.target.value, topic: '' }))}>
                    {student?.subjects?.map(s => <option key={s} value={s}>{s}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Difficulty</label>
                  <select className="input" value={config.difficulty} onChange={e => setConfig(c => ({ ...c, difficulty: e.target.value }))}>
                    {DIFFICULTIES.map(d => <option key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</option>)}
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Topic</label>
                <input className="input" placeholder="e.g. Newton's Laws, Integration..." value={config.topic}
                  onChange={e => setConfig(c => ({ ...c, topic: e.target.value }))} />
                <div className="flex gap-1.5 mt-2 flex-wrap">
                  {(topicSuggestions[config.subject] || []).map(t => (
                    <button key={t} onClick={() => setConfig(c => ({ ...c, topic: t }))}
                      className="text-xs px-2.5 py-1 rounded-full border border-gray-200 text-gray-600 hover:border-primary hover:text-primary transition-colors">
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Question type</label>
                  <select className="input" value={config.type} onChange={e => setConfig(c => ({ ...c, type: e.target.value }))}>
                    {TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Number of questions</label>
                  <select className="input" value={config.count} onChange={e => setConfig(c => ({ ...c, count: Number(e.target.value) }))}>
                    {[3, 5, 10].map(n => <option key={n} value={n}>{n} questions</option>)}
                  </select>
                </div>
              </div>

              <button onClick={generate} className="btn-primary w-full">
                Generate Practice Set →
              </button>
            </div>
          </div>
        )}

        {/* Loading */}
        {loading && (
          <div className="flex flex-col items-center justify-center gap-3 py-16 text-gray-400">
            <div className="w-8 h-8 border-2 border-primary/30 border-t-primary rounded-full animate-spin" />
            <p className="text-sm">Generating {config.count} {config.difficulty} problems on {config.topic}...</p>
          </div>
        )}

        {/* Done screen */}
        {done && (
          <div className="max-w-md mx-auto text-center py-10">
            <div className="text-5xl mb-4">{score.correct === score.total ? '🌟' : score.correct >= score.total / 2 ? '👍' : '💪'}</div>
            <h2 className="text-xl font-bold text-gray-900">Practice Complete!</h2>
            <p className="text-gray-500 mt-1 text-sm">You got {score.correct} out of {score.total} correct</p>
            <div className="mt-6 flex gap-3 justify-center">
              <button onClick={() => setQuestions([])} className="btn-secondary">New Practice Set</button>
              <button onClick={() => { setCurrent(0); setSelected(null); setRevealed(false); setDone(false); setScore({ correct: 0, total: 0 }) }}
                className="btn-primary">Retry Same Set</button>
            </div>
          </div>
        )}

        {/* Question */}
        {q && !done && (
          <div className="max-w-2xl mx-auto">
            {/* Meta */}
            <div className="flex gap-2 mb-3 flex-wrap">
              <span className="text-xs bg-amber-50 text-amber-700 px-2.5 py-1 rounded-full border border-amber-100">{q.difficulty}</span>
              <span className="text-xs bg-gray-50 text-gray-600 px-2.5 py-1 rounded-full border border-gray-100">{q.marks} mark{q.marks > 1 ? 's' : ''}</span>
              <span className="text-xs bg-teal-50 text-teal-700 px-2.5 py-1 rounded-full border border-teal-100">{q.concept_tested}</span>
              <span className="text-xs text-gray-400 ml-auto">{q.source_hint}</span>
            </div>

            <div className="card p-5">
              <div className="text-sm font-medium text-gray-700 mb-4 leading-relaxed">
                <MathRenderer content={q.question} />
              </div>

              {/* MCQ options */}
              {q.type === 'mcq' && q.options && (
                <div className="space-y-2 mb-4">
                  {q.options.map((opt, i) => {
                    const optLetter = getLetter(opt)
                    const correctLetter = getLetter(q.correct_answer)
                    const isCorrect = optLetter && correctLetter
                      ? optLetter === correctLetter
                      : opt.startsWith(q.correct_answer)
                    const isSelected = selected === opt
                    let cls = 'border-gray-200 text-gray-700 hover:border-primary'
                    if (revealed) {
                      if (isCorrect) cls = 'border-green-400 bg-green-50 text-green-800'
                      else if (isSelected) cls = 'border-red-400 bg-red-50 text-red-700'
                    } else if (isSelected) cls = 'border-primary bg-primary-soft text-primary'

                    return (
                      <button key={i} disabled={revealed}
                        onClick={() => setSelected(opt)}
                        className={`w-full text-left px-4 py-3 rounded-lg border text-sm transition-all ${cls} ${revealed ? '' : 'cursor-pointer'}`}>
                        <MathRenderer content={opt} />
                      </button>
                    )
                  })}
                </div>
              )}

              {/* Short/long answer */}
              {q.type !== 'mcq' && !revealed && (
                <textarea className="input mb-4 min-h-[80px] resize-none" placeholder="Write your answer here..." />
              )}

              {/* Solution reveal */}
              {revealed && (
                <div className="mt-4 border-t border-gray-100 pt-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Lightbulb size={14} className="text-amber-500" />
                    <span className="text-xs font-medium text-gray-700">Solution Steps</span>
                  </div>
                  <ol className="space-y-1.5">
                    {q.solution_steps.map((step, i) => (
                      <li key={i} className="text-sm text-gray-700 flex gap-2">
                        <span className="text-primary font-medium flex-shrink-0">{i + 1}.</span>
                        <MathRenderer content={step} />
                      </li>
                    ))}
                  </ol>
                </div>
              )}

              {/* Actions */}
              <div className="flex gap-2 mt-4">
                {!revealed ? (
                  <button onClick={checkAnswer} disabled={q.type === 'mcq' && !selected} className="btn-primary">
                    {q.type === 'mcq' ? 'Check Answer' : 'Reveal Solution'}
                  </button>
                ) : (
                  <button onClick={next} className="btn-primary flex items-center gap-1">
                    {current + 1 >= questions.length ? 'Finish' : 'Next Question'} <ChevronRight size={16} />
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
