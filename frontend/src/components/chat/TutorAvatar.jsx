export default function TutorAvatar({ thinking = false, size = 'md' }) {
  const sizes = { sm: 'w-7 h-7 text-xs', md: 'w-9 h-9 text-sm', lg: 'w-12 h-12 text-base' }

  return (
    <div
      className={`
        ${sizes[size]} rounded-full bg-primary-soft flex items-center justify-center
        font-semibold text-primary flex-shrink-0 select-none
        ${thinking ? 'thinking-pulse' : ''}
      `}
      aria-label={thinking ? 'Tutor is thinking' : 'AI Tutor'}
    >
      AI
    </div>
  )
}
