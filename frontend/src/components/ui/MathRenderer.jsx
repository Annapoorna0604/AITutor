import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import rehypeKatex from 'rehype-katex'
import mermaid from 'mermaid'

mermaid.initialize({
  startOnLoad: false,
  theme: 'neutral',
  securityLevel: 'loose',
})

function sanitizeMermaid(code) {
  if (!code) return '';
  let clean = code.trim();
  
  // 1. Strip nested markdown fences
  clean = clean.replace(/```mermaid\s*/g, '');
  clean = clean.replace(/```\s*$/g, '');
  
  // 2. Fix comment syntax (# or // -> %%)
  clean = clean.replace(/^\s*(#|\/\/)(?!\s*[a-fA-F0-9]{3,6}\b)\s*(.*)$/gm, '%% $2');
  
  // 3. Strip HTML tags
  clean = clean.replace(/<[^>]*>/g, '');
  
  // 4. Quote unquoted node labels containing spaces, parentheses, slashes, etc.
  // We match ID followed by bracket shape with inner content, and wrap with double quotes if not present.
  
  // Double parenthesis: ID((label))
  clean = clean.replace(/([A-Za-z0-9_-]+)\(\((.+?)\)\)/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '(("' + t.replace(/"/g, '\\"') + '"))';
  });

  // Stadium: ID([label])
  clean = clean.replace(/([A-Za-z0-9_-]+)\(\[(.+?)\]\)/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '(["' + t.replace(/"/g, '\\"') + '"])';
  });

  // Subroutine: ID[[label]]
  clean = clean.replace(/([A-Za-z0-9_-]+)\[\[(.+?)\]\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '([["' + t.replace(/"/g, '\\"') + '"]])';
  });

  // Cylindrical: ID[(label)]
  clean = clean.replace(/([A-Za-z0-9_-]+)\[\((.+?)\)\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '[("' + t.replace(/"/g, '\\"') + '")]';
  });

  // Hexagon: ID{{label}}
  clean = clean.replace(/([A-Za-z0-9_-]+)\{\{(.+?)\}\}/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '{{"' + t.replace(/"/g, '\\"') + '"}}';
  });

  // Rhombus/Decision: ID{label}
  clean = clean.replace(/([A-Za-z0-9_-]+)\{(.+?)\}/g, (m, id, label) => {
    let t = label.trim();
    if (t.includes(':') && !t.includes(' ')) return m; // Skip style rules
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '{"' + t.replace(/"/g, '\\"') + '"}';
  });

  // Asymmetric: ID>label]
  clean = clean.replace(/([A-Za-z0-9_-]+)>(.+?)\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '>["' + t.replace(/"/g, '\\"') + '"]';
  });

  // Parallelogram 1: ID[\label/]
  clean = clean.replace(/([A-Za-z0-9_-]+)\[\\(.+?)\/\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '[\\"' + t.replace(/"/g, '\\"') + '"/]';
  });

  // Parallelogram 2: ID[/label\]
  clean = clean.replace(/([A-Za-z0-9_-]+)\[\/(.+?)\\\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '[/"' + t.replace(/"/g, '\\"') + '"\\]';
  });

  // Square: ID[label]
  clean = clean.replace(/([A-Za-z0-9_-]+)\[(.+?)\]/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '["' + t.replace(/"/g, '\\"') + '"]';
  });

  // Single Parenthesis: ID(label)
  clean = clean.replace(/([A-Za-z0-9_-]+)\((.+?)\)/g, (m, id, label) => {
    let t = label.trim();
    if (t.startsWith('"') && t.endsWith('"')) return m;
    return id + '("' + t.replace(/"/g, '\\"') + '")';
  });
  
  // 5. Prepend diagram type if missing
  const firstLine = clean.split('\n')[0].trim().toLowerCase();
  const hasStarter = firstLine.startsWith('graph') || 
                     firstLine.startsWith('flowchart') || 
                     firstLine.startsWith('sequenceview') || 
                     firstLine.startsWith('sequencediagram') || 
                     firstLine.startsWith('classdiagram') || 
                     firstLine.startsWith('statediagram') || 
                     firstLine.startsWith('erdiagram') || 
                     firstLine.startsWith('gantt') || 
                     firstLine.startsWith('pie') || 
                     firstLine.startsWith('gitgraph') ||
                     firstLine.startsWith('journey');
                     
  if (!hasStarter) {
    clean = 'graph TD\n' + clean;
  }
  
  return clean;
}

function MermaidRenderer({ chart }) {
  const [svg, setSvg] = useState('')
  const [error, setError] = useState(false)

  useEffect(() => {
    let active = true
    const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`

    async function renderChart() {
      try {
        const cleanedChart = sanitizeMermaid(chart)
        const { svg: renderedSvg } = await mermaid.render(id, cleanedChart)
        if (active) {
          setSvg(renderedSvg)
          setError(false)
        }
      } catch (err) {
        console.error('Mermaid render error:', err)
        if (active) {
          setError(true)
        }
        // Reinitialize to clear syntax state error lock
        mermaid.initialize({
          startOnLoad: false,
          theme: 'neutral',
          securityLevel: 'loose',
        })
      }
    }

    renderChart()

    return () => {
      active = false
    }
  }, [chart])

  if (error) {
    return (
      <pre className="bg-red-50 text-red-600 p-3 rounded-lg text-xs font-mono overflow-x-auto border border-red-100 my-2">
        {chart}
      </pre>
    )
  }

  if (!svg) {
    return (
      <div className="flex items-center gap-2 text-xs text-gray-400 py-3 animate-pulse">
        <span className="w-3 h-3 border-2 border-gray-300 border-t-gray-500 rounded-full animate-spin" />
        Drawing diagram...
      </div>
    )
  }

  return (
    <div
      className="flex justify-center p-3 my-2 bg-white border border-gray-100 rounded-xl overflow-x-auto max-w-full"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  )
}

export default function MathRenderer({ content, className = '' }) {
  return (
    <div className={`prose prose-sm max-w-none ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkMath]}
        rehypePlugins={[rehypeKatex]}
        components={{
          // Code blocks
          code({ node, inline, className, children, ...props }) {
            const match = /language-(\w+)/.exec(className || '')
            const isMermaid = match && match[1] === 'mermaid'

            if (isMermaid) {
              const codeVal = String(children).replace(/\n$/, '')
              return <MermaidRenderer chart={codeVal} />
            }

            return inline ? (
              <code className="bg-gray-100 text-primary px-1 py-0.5 rounded text-xs font-mono" {...props}>
                {children}
              </code>
            ) : (
              <pre className="bg-gray-50 border border-gray-200 rounded-lg p-3 overflow-x-auto">
                <code className="text-xs font-mono text-gray-800" {...props}>{children}</code>
              </pre>
            )
          },
          // Tables
          table({ children }) {
            return (
              <div className="overflow-x-auto my-2">
                <table className="min-w-full border-collapse border border-gray-200 text-sm">{children}</table>
              </div>
            )
          },
          th({ children }) {
            return <th className="border border-gray-200 bg-gray-50 px-3 py-1.5 text-left font-medium">{children}</th>
          },
          td({ children }) {
            return <td className="border border-gray-200 px-3 py-1.5">{children}</td>
          },
          // Links open in new tab
          a({ href, children }) {
            return <a href={href} target="_blank" rel="noopener noreferrer" className="text-primary underline">{children}</a>
          },
          // Strong
          strong({ children }) {
            return <strong className="font-semibold text-gray-900">{children}</strong>
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  )
}
