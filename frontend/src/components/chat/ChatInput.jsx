import { useState, useRef } from 'react'
import { Paperclip, Send, X, Image, Mic, MicOff } from 'lucide-react'
import { uploadImage } from '../../api/client'

export default function ChatInput({ onSend, sessionId, disabled = false, placeholder = 'Ask anything, or paste a problem...' }) {
  const [text, setText] = useState('')
  const [imageFile, setImageFile] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [uploading, setUploading] = useState(false)
  const fileRef = useRef(null)
  const [recognizing, setRecognizing] = useState(false)
  const recognitionRef = useRef(null)

  const toggleSpeechRecognition = () => {
    if (recognizing) {
      recognitionRef.current?.stop()
      setRecognizing(false)
      return
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      alert('Speech Recognition is not supported in this browser. Please try Chrome or Safari.')
      return
    }

    const recognition = new SpeechRecognition()
    recognition.continuous = false
    recognition.interimResults = false
    recognition.lang = 'en-US'

    recognition.onstart = () => {
      setRecognizing(true)
    }

    recognition.onerror = (e) => {
      console.error(e)
      setRecognizing(false)
    }

    recognition.onend = () => {
      setRecognizing(false)
    }

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript
      setText(prev => (prev ? prev + ' ' + transcript : transcript))
    }

    recognitionRef.current = recognition
    recognition.start()
  }

  const handleFile = (file) => {
    if (!file) return
    setImageFile(file)
    setImagePreview(URL.createObjectURL(file))
  }

  const removeImage = () => {
    setImageFile(null)
    setImagePreview(null)
    if (fileRef.current) fileRef.current.value = ''
  }

  const handleSubmit = async () => {
    const trimmed = text.trim()
    if (!trimmed && !imageFile) return
    if (disabled || uploading) return

    let imageId = null
    if (imageFile && sessionId) {
      setUploading(true)
      try {
        const result = await uploadImage(sessionId, imageFile)
        imageId = result.image_id
      } catch (e) {
        console.error('Upload failed', e)
      } finally {
        setUploading(false)
      }
    }

    onSend({ message: trimmed || 'Please help me with this image', imageId })
    setText('')
    removeImage()
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="border-t border-gray-100 bg-white px-4 py-3">
      {/* Image preview */}
      {imagePreview && (
        <div className="mb-2 relative inline-block">
          <img src={imagePreview} alt="Upload preview" className="h-20 rounded-lg border border-gray-200 object-cover" />
          <button
            onClick={removeImage}
            className="absolute -top-1.5 -right-1.5 w-5 h-5 bg-gray-700 text-white rounded-full flex items-center justify-center hover:bg-gray-900"
          >
            <X size={10} />
          </button>
        </div>
      )}

      <div className="flex gap-2 items-end">
        {/* Image upload button */}
        <button
          onClick={() => fileRef.current?.click()}
          disabled={disabled}
          className="flex-shrink-0 w-9 h-9 rounded-full flex items-center justify-center text-gray-400 hover:text-primary hover:bg-primary-soft transition-colors disabled:opacity-40"
          title="Upload image of problem"
        >
          <Image size={18} />
        </button>

        {/* Mic button */}
        <button
          type="button"
          onClick={toggleSpeechRecognition}
          disabled={disabled}
          className={`flex-shrink-0 w-9 h-9 rounded-full flex items-center justify-center transition-colors disabled:opacity-40 ${
            recognizing
              ? 'bg-red-500 text-white animate-pulse'
              : 'text-gray-400 hover:text-primary hover:bg-primary-soft'
          }`}
          title={recognizing ? 'Stop listening' : 'Dictate question'}
        >
          {recognizing ? <MicOff size={18} /> : <Mic size={18} />}
        </button>
        <input
          ref={fileRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={e => handleFile(e.target.files[0])}
        />

        {/* Text input */}
        <textarea
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled || uploading}
          rows={1}
          className="flex-1 resize-none rounded-2xl border border-gray-200 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary bg-gray-50 max-h-32 leading-relaxed disabled:opacity-50"
          style={{ minHeight: '42px' }}
          onInput={e => {
            e.target.style.height = 'auto'
            e.target.style.height = Math.min(e.target.scrollHeight, 128) + 'px'
          }}
        />

        {/* Send button */}
        <button
          onClick={handleSubmit}
          disabled={disabled || uploading || (!text.trim() && !imageFile)}
          className="flex-shrink-0 w-9 h-9 rounded-full bg-primary text-white flex items-center justify-center hover:bg-primary-dark transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
        >
          {uploading ? (
            <span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" />
          ) : (
            <Send size={15} />
          )}
        </button>
      </div>
      <p className="text-[11px] text-gray-400 mt-1.5 ml-1">
        Press Enter to send · Shift+Enter for new line · 📷 Upload handwritten problems
      </p>
    </div>
  )
}
