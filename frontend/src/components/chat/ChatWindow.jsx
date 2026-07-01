import { useState, useEffect, useRef } from 'react'
import { useAuth } from '../../context/AuthContext'
import { useSession } from '../../context/SessionContext'
import { useStream } from '../../hooks/useStream'
import { getSessionMessages } from '../../api/client'
import MessageBubble from './MessageBubble'
import ChatInput from './ChatInput'
import TutorAvatar from './TutorAvatar'

export default function ChatWindow({ mode = 'chat', sessionKey = 'chat', subject = null, topic = null, placeholder }) {
  const { student } = useAuth()
  const { activeSessions, startSession } = useSession()
  const { send, streaming } = useStream()

  const [messages, setMessages] = useState([])
  const [streamingContent, setStreamingContent] = useState('')
  const [sessionId, setSessionId] = useState(null)
  const [initializing, setInitializing] = useState(true)
  const containerRef = useRef(null)

  // Init session on mount
  useEffect(() => {
    async function init() {
      try {
        let session = activeSessions[sessionKey]
        if (!session || session.mode !== mode || session.subject !== subject || session.topic !== topic) {
          session = await startSession({ subject, topic, mode, key: sessionKey })
        }
        setSessionId(session.id)

        // Load existing messages
        const msgs = await getSessionMessages(session.id)
        setMessages(msgs)
      } catch (e) {
        console.error('Session init failed', e)
      } finally {
        setInitializing(false)
      }
    }
    init()
  }, [sessionKey, mode, subject, topic])

  // Auto-scroll on new content
  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    if (streaming) {
      container.scrollTop = container.scrollHeight
    } else {
      container.scrollTo({
        top: container.scrollHeight,
        behavior: 'smooth',
      })
    }
  }, [messages, streamingContent, streaming])

  const handleSend = ({ message, imageId }) => {
    if (!sessionId) return

    // Add user message optimistically
    const userMsg = { id: Date.now(), role: 'user', content: message, image_path: null }
    setMessages(prev => [...prev, userMsg])
    setStreamingContent('')

    // Add streaming placeholder
    const placeholderId = Date.now() + 1
    setMessages(prev => [...prev, { id: placeholderId, role: 'assistant', content: '' }])

    send({
      sessionId,
      message,
      subject,
      imageId,
      mode,
      onToken: (token) => {
        setStreamingContent(prev => prev + token)
        setMessages(prev =>
          prev.map(m => m.id === placeholderId ? { ...m, content: m.content + token } : m)
        )
      },
      onDone: () => setStreamingContent(''),
      onError: (err) => {
        setMessages(prev =>
          prev.map(m => m.id === placeholderId
            ? { ...m, content: `⚠️ Error: ${err}. Please try again.` }
            : m
          )
        )
        setStreamingContent('')
      },
    })
  }

  if (initializing) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-gray-400">
          <TutorAvatar thinking size="lg" />
          <p className="text-sm">Starting session...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div ref={containerRef} className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.length === 0 && (
          <WelcomeHint
            student={student}
            mode={mode}
            subject={subject}
            onSelect={(text) => handleSend({ message: text })}
          />
        )}
        {messages.map((msg, i) => (
          <MessageBubble
            key={msg.id || i}
            message={msg}
            isStreaming={streaming && msg.role === 'assistant' && i === messages.length - 1 && !msg.content}
          />
        ))}
      </div>

      {/* Input */}
      <ChatInput
        onSend={handleSend}
        sessionId={sessionId}
        disabled={streaming}
        placeholder={placeholder}
      />
    </div>
  )
}

function getGradeCategory(grade) {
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

const HINTS_BY_CATEGORY = {
  primary: {
    chat: [
      `Explain how plants make food in simple terms`,
      `Why do heavy things sink and light things float?`,
      `Help me practice 3-digit addition word problems`,
    ],
    solve: [
      `A farmer has 12 apples. He gives 4 to each child. How many children get apples?`,
      `Find the next number in the pattern: 2, 4, 8, 16, ...`,
      `Is ice turning into water a physical change or a chemical change?`,
    ],
    practice: [
      `Give me 5 easy practice problems on fractions`,
      `CBSE Class 4 practice on states of matter`,
      `Simple science problems on animal habitats`,
    ]
  },
  middle: {
    chat: [
      `Explain how an electric circuit works`,
      `What is the difference between an acid and a base?`,
      `Help me understand ratio and proportion`,
    ],
    solve: [
      `Solve for x: 3x + 5 = 20`,
      `Find the area of a triangle with base 8cm and height 5cm.`,
      `Balance the simple equation: H₂ + O₂ → H₂O`,
    ],
    practice: [
      `Give me 5 medium practice problems on simple equations`,
      `CBSE Class 7 practice on light and shadows`,
      `Science questions on cell structure`,
    ]
  },
  high: {
    chat: [
      `Explain Newton's third law with an example`,
      `What is photosynthesis?`,
      `Help me understand quadratic equations`,
    ],
    solve: [
      `A ball is thrown upward at 20 m/s. Find the time to reach maximum height.`,
      `Solve: 2x² - 5x + 3 = 0`,
      `Balance the equation: Fe + O₂ → Fe₂O₃`,
    ],
    practice: [
      `Give me 5 medium practice problems on gravitation`,
      `CBSE Class 10 practice on acids and bases`,
      `JEE level problems on integration`,
    ]
  },
  higher: {
    chat: [
      `Explain wave-particle duality in quantum mechanics`,
      `How does the mechanism of organic substitution (SN1 vs SN2) work?`,
      `Explain the fundamental theorem of calculus with applications`,
    ],
    solve: [
      `Find the derivative of f(x) = ln(x) * sin(x) with respect to x.`,
      `Compute the capacitance of a spherical capacitor with inner radius a and outer radius b.`,
      `Determine the limiting reagent when 10g of H₂ reacts with 30g of O₂ to form water.`,
    ],
    practice: [
      `JEE level practice questions on integration`,
      `NEET level questions on genetics and DNA replication`,
      `Practice problems on chemical kinetics and reaction rate`,
    ]
  }
}

function WelcomeHint({ student, mode, subject, onSelect }) {
  const category = getGradeCategory(student?.grade);
  const hints = HINTS_BY_CATEGORY[category] || HINTS_BY_CATEGORY.high;
  const suggestions = hints[mode] || hints.chat;

  return (
    <div className="flex flex-col items-center gap-4 py-6 text-center">
      <TutorAvatar size="lg" />
      <div>
        <p className="font-medium text-gray-800">
          Hi {student?.name?.split(' ')[0]}! 👋 I'm your AI tutor.
        </p>
        <p className="text-sm text-gray-500 mt-1">
          {mode === 'solve' ? 'Paste or type a problem — I\'ll guide you step by step.'
          : mode === 'practice' ? 'Tell me the topic and difficulty for practice problems.'
          : 'Ask me anything about your subjects, or upload a photo of a problem.'}
        </p>
      </div>
      <div className="flex flex-col gap-2 w-full max-w-md">
        {suggestions.map((s, i) => (
          <button
            key={i}
            onClick={() => onSelect?.(s)}
            className="text-left text-sm px-4 py-2.5 rounded-xl border border-gray-200 hover:border-primary hover:bg-primary-soft text-gray-600 hover:text-primary transition-all"
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  )
}
