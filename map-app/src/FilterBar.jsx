import { useState, useEffect } from 'react'

export default function FilterBar({ options, onChange }) {
  const [tribe, setTribe] = useState('')
  const [force, setForce] = useState('')
  const [outcome, setOutcome] = useState('')
  const [yearMin, setYearMin] = useState(1820)
  const [yearMax, setYearMax] = useState(1890)

  useEffect(() => {
    onChange({
      tribe: tribe || undefined,
      force: force || undefined,
      outcome: outcome || undefined,
      yearMin,
      yearMax
    })
  }, [tribe, force, outcome, yearMin, yearMax, onChange])

  const resetFilters = () => {
    setTribe('')
    setForce('')
    setOutcome('')
    setYearMin(1820)
    setYearMax(1890)
  }

  return (
    <div className="bg-gray-50 border-b border-gray-200 px-4 py-2 flex flex-wrap items-center gap-3 text-sm flex-none">
      <label className="flex items-center gap-1">
        <span className="text-gray-600 font-medium">Tribe:</span>
        <select
          value={tribe}
          onChange={e => setTribe(e.target.value)}
          className="border border-gray-300 rounded px-2 py-1 bg-white"
        >
          <option value="">All</option>
          {options.tribes.map(t => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </label>

      <label className="flex items-center gap-1">
        <span className="text-gray-600 font-medium">Force:</span>
        <select
          value={force}
          onChange={e => setForce(e.target.value)}
          className="border border-gray-300 rounded px-2 py-1 bg-white"
        >
          <option value="">All</option>
          {options.forces.map(f => (
            <option key={f} value={f}>{f}</option>
          ))}
        </select>
      </label>

      <label className="flex items-center gap-1">
        <span className="text-gray-600 font-medium">Outcome:</span>
        <select
          value={outcome}
          onChange={e => setOutcome(e.target.value)}
          className="border border-gray-300 rounded px-2 py-1 bg-white"
        >
          <option value="">All</option>
          {options.outcomes.map(o => (
            <option key={o} value={o}>{o}</option>
          ))}
        </select>
      </label>

      <label className="flex items-center gap-1">
        <span className="text-gray-600 font-medium">Years:</span>
        <input
          type="number"
          min={1820}
          max={1890}
          value={yearMin}
          onChange={e => setYearMin(Number(e.target.value))}
          className="border border-gray-300 rounded px-2 py-1 w-20 bg-white"
        />
        <span className="text-gray-400">–</span>
        <input
          type="number"
          min={1820}
          max={1890}
          value={yearMax}
          onChange={e => setYearMax(Number(e.target.value))}
          className="border border-gray-300 rounded px-2 py-1 w-20 bg-white"
        />
      </label>

      <button
        onClick={resetFilters}
        className="text-gray-500 hover:text-gray-700 underline text-xs ml-auto"
      >
        Reset filters
      </button>
    </div>
  )
}
