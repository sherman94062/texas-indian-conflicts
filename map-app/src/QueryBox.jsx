import { useState } from 'react'
import { queryNL } from './api'

export default function QueryBox({ onResults, onClear }) {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [lastQuery, setLastQuery] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!question.trim()) return

    setLoading(true)
    setError(null)
    try {
      const data = await queryNL(question.trim())
      if (data.error) {
        setError(data.error)
      } else {
        onResults(data.results)
        setLastQuery(question.trim())
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setQuestion('')
    setLastQuery(null)
    setError(null)
    onClear()
  }

  return (
    <div className="bg-amber-50 border-b border-amber-200 px-4 py-2 flex-none">
      <form onSubmit={handleSubmit} className="flex items-center gap-2">
        <span className="text-amber-700 text-sm font-medium whitespace-nowrap">Ask:</span>
        <input
          type="text"
          value={question}
          onChange={e => setQuestion(e.target.value)}
          placeholder='e.g. "Show me all Comanche raids in the 1860s"'
          className="flex-1 border border-amber-300 rounded px-3 py-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="bg-amber-700 text-white px-4 py-1.5 rounded text-sm font-medium hover:bg-amber-800 disabled:opacity-50"
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
        {lastQuery && (
          <button
            type="button"
            onClick={handleClear}
            className="text-amber-600 hover:text-amber-800 text-sm underline"
          >
            Clear
          </button>
        )}
      </form>
      {error && <p className="text-red-600 text-xs mt-1">{error}</p>}
      {lastQuery && !error && (
        <p className="text-amber-600 text-xs mt-1">Showing results for: "{lastQuery}"</p>
      )}
    </div>
  )
}
