// LearnPage.jsx
import ChatWindow from '../components/chat/ChatWindow'
import { BookOpen } from 'lucide-react'

export function LearnPage() {
  return (
    <div className="flex flex-col h-full">
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-2">
        <BookOpen size={18} className="text-teal-600" />
        <h1 className="font-semibold text-gray-900">Learn a Concept</h1>
        <span className="text-xs bg-teal-50 text-teal-700 px-2 py-0.5 rounded-full ml-1">Concept Tutor</span>
      </div>
      <div className="flex-1 overflow-hidden">
        <ChatWindow mode="chat" sessionKey="learn" placeholder="Ask me to explain any concept — e.g. 'What is osmosis?'" />
      </div>
    </div>
  )
}

// SolvePage.jsx
import { PenLine } from 'lucide-react'

export function SolvePage() {
  return (
    <div className="flex flex-col h-full">
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-2">
        <PenLine size={18} className="text-indigo-600" />
        <h1 className="font-semibold text-gray-900">Solve a Problem</h1>
        <span className="text-xs bg-indigo-50 text-indigo-700 px-2 py-0.5 rounded-full ml-1">Socratic Guide</span>
      </div>
      <div className="flex-1 overflow-hidden">
        <ChatWindow
          mode="solve"
          sessionKey="solve"
          placeholder="Paste your problem or upload a photo. I'll guide you step by step without giving away the answer."
        />
      </div>
    </div>
  )
}

// ChatPage.jsx
import { MessageCircle } from 'lucide-react'

export function ChatPage() {
  return (
    <div className="flex flex-col h-full">
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-2">
        <MessageCircle size={18} className="text-rose-600" />
        <h1 className="font-semibold text-gray-900">Chat with Tutor</h1>
        <span className="text-xs bg-rose-50 text-rose-700 px-2 py-0.5 rounded-full ml-1">Free chat</span>
      </div>
      <div className="flex-1 overflow-hidden">
        <ChatWindow mode="chat" sessionKey="chat" placeholder="Ask me anything — doubts, concepts, exam tips..." />
      </div>
    </div>
  )
}
