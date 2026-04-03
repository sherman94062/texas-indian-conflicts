import { useState, useEffect, useCallback } from 'react'
import MapView from './MapView'
import ConflictDetail from './ConflictDetail'
import FilterBar from './FilterBar'
import QueryBox from './QueryBox'
import ErrorBoundary from './ErrorBoundary'
import { fetchConflicts, fetchFilterOptions } from './api'
import './App.css'

function App() {
  const [conflicts, setConflicts] = useState([])
  const [selectedConflict, setSelectedConflict] = useState(null)
  const [highlightedIds, setHighlightedIds] = useState(new Set())
  const [filters, setFilters] = useState({})
  const [filterOptions, setFilterOptions] = useState({ tribes: [], forces: [], outcomes: [], decades: [] })
  const [loading, setLoading] = useState(true)
  const [homeAddress, setHomeAddress] = useState(() => localStorage.getItem('homeAddress') || '')

  useEffect(() => {
    fetchFilterOptions()
      .then(setFilterOptions)
      .catch(console.error)
  }, [])

  useEffect(() => {
    setLoading(true)
    fetchConflicts(filters)
      .then(data => {
        setConflicts(data)
        setLoading(false)
      })
      .catch(err => {
        console.error(err)
        setLoading(false)
      })
  }, [filters])

  const handleFilterChange = useCallback((newFilters) => {
    setFilters(newFilters)
    setHighlightedIds(new Set())
  }, [])

  const handleQueryResults = useCallback((results) => {
    if (results && results.length > 0) {
      setConflicts(results)
      setHighlightedIds(new Set(results.map(r => r.conflict_id)))
    }
  }, [])

  const handleClearQuery = useCallback(() => {
    setHighlightedIds(new Set())
    fetchConflicts(filters).then(setConflicts).catch(console.error)
  }, [filters])

  return (
    <div className="flex flex-col h-screen">
      <header className="bg-amber-900 text-white px-4 py-3 shadow-lg flex-none">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold">Texas Indian Conflicts (1820–1890)</h1>
            <p className="text-amber-200 text-sm">Interactive map of armed conflicts between American Indians and settlers/soldiers</p>
          </div>
          <div className="flex items-center gap-2">
            <label className="text-amber-200 text-xs whitespace-nowrap">Your address:</label>
            <input
              type="text"
              value={homeAddress}
              onChange={e => {
                setHomeAddress(e.target.value)
                localStorage.setItem('homeAddress', e.target.value)
              }}
              placeholder="e.g. 123 Main St, Austin, TX"
              className="bg-amber-800 border border-amber-600 text-white placeholder-amber-400 rounded px-2 py-1 text-sm w-64 focus:outline-none focus:ring-2 focus:ring-amber-400"
            />
          </div>
        </div>
      </header>

      <QueryBox onResults={handleQueryResults} onClear={handleClearQuery} />
      <FilterBar options={filterOptions} onChange={handleFilterChange} />

      <ErrorBoundary>
        <div className="flex flex-1 min-h-0">
          <div className="flex-1 relative">
            {loading && (
              <div className="absolute inset-0 bg-white/50 flex items-center justify-center z-[1000]">
                <div className="text-lg text-gray-600">Loading conflicts...</div>
              </div>
            )}
            <MapView
              conflicts={conflicts}
              highlightedIds={highlightedIds}
              onSelectConflict={setSelectedConflict}
              selectedConflict={selectedConflict}
            />
          </div>

          {selectedConflict && (
            <ConflictDetail
              conflict={selectedConflict}
              onClose={() => setSelectedConflict(null)}
              homeAddress={homeAddress}
            />
          )}
        </div>
      </ErrorBoundary>
    </div>
  )
}

export default App
