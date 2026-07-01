import { useState, useEffect, useRef } from 'react'
import { Volume2, VolumeX } from 'lucide-react'
import TutorAvatar from './TutorAvatar'
import MathRenderer from '../ui/MathRenderer'

export default function MessageBubble({ message, isStreaming = false }) {
  const isUser = message.role === 'user'
  const [speaking, setSpeaking] = useState(false)
  const synthRef = useRef(null)
  const utteranceRef = useRef(null)

  useEffect(() => {
    synthRef.current = window.speechSynthesis
    return () => {
      synthRef.current?.cancel()
    }
  }, [])

  const toggleSpeak = () => {
    if (speaking) {
      synthRef.current?.cancel()
      setSpeaking(false)
      return
    }

    if (!message.content) return

    // Strip LaTeX and Markdown syntax for natural text-to-speech reading
    const cleanText = message.content
      .replace(/\\\[([\s\S]*?)\\\]/g, '$1')   // display math
      .replace(/\\\(([\s\S]*?)\\\)/g, '$1')   // inline math
      .replace(/\$\$([\s\S]*?)\$\$/g, '$1')   // block math
      .replace(/\$([\s\S]*?)\$/g, '$1')       // inline math
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1') // links
      .replace(/[*_`#\-+*]/g, '')             // markdown tags

    const utterance = new SpeechSynthesisUtterance(cleanText)
    utterance.lang = 'en-US'

    utterance.onend = () => {
      setSpeaking(false)
    }
    utterance.onerror = () => {
      setSpeaking(false)
    }

    utteranceRef.current = utterance
    setSpeaking(true)
    synthRef.current?.speak(utterance)
  }

  if (isUser) {
    return (
      <div className="flex justify-end gap-2 items-start">
        <div className="max-w-[75%]">
          {message.image_path && (
            <img
              src={`/api${message.preview_url || ''}`}
              alt="Uploaded"
              className="rounded-lg mb-1 max-w-full max-h-48 object-contain border border-gray-200"
            />
          )}
          <div className="bg-primary text-white rounded-2xl rounded-tr-sm px-4 py-2.5 text-sm leading-relaxed">
            {message.content}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex gap-2.5 items-start">
      <TutorAvatar thinking={isStreaming} />
      <div className="max-w-[85%] flex-1">
        <div className="bg-gray-50 border border-gray-100 rounded-2xl rounded-tl-sm px-4 py-3 relative group/bubble">
          {message.content ? (
            <MathRenderer content={message.content} />
          ) : isStreaming ? (
            <div className="flex gap-1 items-center h-5">
              <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce [animation-delay:0ms]" />
              <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce [animation-delay:150ms]" />
              <span className="w-1.5 h-1.5 bg-primary/40 rounded-full animate-bounce [animation-delay:300ms]" />
            </div>
          ) : null}

          {/* TTS Speaker Button */}
          {message.content && !isStreaming && (
            <button
              onClick={toggleSpeak}
              className={`absolute right-2 bottom-2 p-1.5 rounded-full bg-white border border-gray-100 text-gray-400 hover:text-primary hover:shadow-sm opacity-0 group-hover/bubble:opacity-100 transition-all ${
                speaking ? 'text-primary opacity-100 scale-105' : ''
              }`}
              title={speaking ? 'Stop speaking' : 'Read aloud'}
            >
              {speaking ? <VolumeX size={12} className="animate-pulse" /> : <Volume2 size={12} />}
            </button>
          )}
        </div>
        {message.agent_type && message.agent_type !== 'chat' && (
          <div className="mt-1 ml-1">
            <AgentBadge type={message.agent_type} />
          </div>
        )}
      </div>
    </div>
  )
}

function AgentBadge({ type }) {
  const labels = {
    concept_tutor: { label: 'Concept Tutor', color: 'bg-teal-50 text-teal-700' },
    socratic_solver: { label: 'Problem Guide', color: 'bg-indigo-50 text-indigo-700' },
    practice_generator: { label: 'Practice', color: 'bg-amber-50 text-amber-700' },
  }
  const info = labels[type] || { label: type, color: 'bg-gray-100 text-gray-600' }
  return (
    <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${info.color}`}>
      {info.label}
    </span>
  )
}
