const outcomeBadge = {
  'US Victory': 'bg-blue-100 text-blue-800 border-blue-200',
  'Native Victory': 'bg-red-100 text-red-800 border-red-200',
  'Inconclusive': 'bg-yellow-100 text-yellow-800 border-yellow-200',
  'Unknown': 'bg-gray-100 text-gray-800 border-gray-200'
}

const outcomeIcon = {
  'US Victory': '\u2694\uFE0F',
  'Native Victory': '\uD83C\uDFF9',
  'Inconclusive': '\u2696\uFE0F',
  'Unknown': '\u2753'
}

function Field({ label, children }) {
  if (!children) return null
  return (
    <div>
      <div className="text-gray-500 text-xs uppercase tracking-wide font-medium mb-0.5">{label}</div>
      <div className="text-gray-900">{children}</div>
    </div>
  )
}

export default function ConflictDetail({ conflict, onClose, homeAddress }) {
  if (!conflict) return null
  const c = conflict

  const lat = c.latitude != null ? parseFloat(c.latitude) : null
  const lon = c.longitude != null ? parseFloat(c.longitude) : null
  const tribes = c.tribes || ''
  const tribeList = tribes.split(';').map(t => t.trim()).filter(Boolean)
  const forceList = (c.us_force_type || '').split(';').map(f => f.trim()).filter(Boolean)

  return (
    <div className="w-[420px] bg-white border-l border-gray-200 overflow-y-auto flex-none shadow-lg">
      {/* Header */}
      <div className="bg-amber-800 text-white px-5 py-4">
        <div className="flex justify-between items-start">
          <h2 className="text-lg font-bold pr-3 leading-tight">{c.name}</h2>
          <button
            onClick={onClose}
            className="text-amber-200 hover:text-white text-2xl leading-none flex-none mt-[-2px]"
          >
            &times;
          </button>
        </div>
        <div className="flex items-center gap-2 mt-2">
          <span className={`px-2 py-0.5 rounded text-xs font-semibold border ${outcomeBadge[c.outcome] || outcomeBadge['Unknown']}`}>
            {outcomeIcon[c.outcome] || ''} {c.outcome || 'Unknown'}
          </span>
          {c.year && <span className="text-amber-200 text-sm">{c.year}</span>}
          {c.decade && <span className="text-amber-300 text-xs">({c.decade}s)</span>}
        </div>
      </div>

      <div className="p-5 space-y-4 text-sm">
        {/* Date & Year */}
        <div className="grid grid-cols-2 gap-3">
          <Field label="Date">
            {c.date_text || 'Unknown'}
          </Field>
          <Field label="Year">
            {c.year}
          </Field>
        </div>

        {/* Location */}
        <div className="bg-gray-50 rounded-lg p-3 space-y-2">
          <div className="text-gray-500 text-xs uppercase tracking-wide font-medium">Location</div>
          {c.county && (
            <div className="text-gray-900 font-medium">{c.county} County, Texas</div>
          )}
          {c.region && c.region !== 'Unknown' && (
            <div className="text-gray-600 text-xs">Region: {c.region}</div>
          )}
          {lat != null && lon != null && (
            <div className="text-gray-400 text-xs font-mono">
              {lat.toFixed(4)}°N, {Math.abs(lon).toFixed(4)}°W
            </div>
          )}
        </div>

        {/* Tribes */}
        {tribeList.length > 0 && (
          <div>
            <div className="text-gray-500 text-xs uppercase tracking-wide font-medium mb-1.5">
              Tribes Involved ({tribeList.length})
            </div>
            <div className="flex flex-wrap gap-1.5">
              {tribeList.map(t => (
                <span key={t} className="bg-orange-50 text-orange-800 border border-orange-200 px-2.5 py-1 rounded-full text-xs font-medium">
                  {t}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* US Forces */}
        {forceList.length > 0 && (
          <div>
            <div className="text-gray-500 text-xs uppercase tracking-wide font-medium mb-1.5">
              US / Texan Forces
            </div>
            <div className="flex flex-wrap gap-1.5">
              {forceList.map(f => (
                <span key={f} className="bg-blue-50 text-blue-800 border border-blue-200 px-2.5 py-1 rounded-full text-xs font-medium">
                  {f}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Commanders */}
        {(c.us_commander || c.native_leader) && (
          <div className="grid grid-cols-2 gap-3">
            {c.us_commander && <Field label="US Commander">{c.us_commander}</Field>}
            {c.native_leader && <Field label="Native Leader">{c.native_leader}</Field>}
          </div>
        )}

        {/* Casualties */}
        {(c.us_casualties != null || c.native_casualties != null) && (
          <div className="bg-red-50 rounded-lg p-3">
            <div className="text-gray-500 text-xs uppercase tracking-wide font-medium mb-2">Casualties</div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <div className="text-xs text-gray-500">US / Texan</div>
                <div className="text-lg font-bold text-gray-900">
                  {c.us_casualties != null ? c.us_casualties : '—'}
                </div>
              </div>
              <div>
                <div className="text-xs text-gray-500">Native</div>
                <div className="text-lg font-bold text-gray-900">
                  {c.native_casualties != null ? c.native_casualties : '—'}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Description */}
        {c.description && (
          <div>
            <div className="text-gray-500 text-xs uppercase tracking-wide font-medium mb-1.5">Description</div>
            <p className="text-gray-700 leading-relaxed">{c.description}</p>
          </div>
        )}

        {/* Travel & Hotels */}
        {lat != null && lon != null && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-3 space-y-3">
            <div className="text-green-800 text-xs uppercase tracking-wide font-medium">Plan a Visit</div>

            {homeAddress ? (
              <a
                href={`https://www.google.com/maps/dir/${encodeURIComponent(homeAddress)}/${lat},${lon}`}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2 bg-white border border-green-300 rounded-lg px-3 py-2 hover:bg-green-100 transition-colors"
              >
                <span className="text-lg">🚗</span>
                <div>
                  <div className="text-green-900 text-sm font-medium">Driving Directions</div>
                  <div className="text-green-600 text-xs">From {homeAddress}</div>
                </div>
              </a>
            ) : (
              <div className="text-green-700 text-xs italic">
                Enter your address above to get driving directions
              </div>
            )}

            <a
              href={`https://www.google.com/maps/search/hotels+near+${lat},${lon}`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 bg-white border border-green-300 rounded-lg px-3 py-2 hover:bg-green-100 transition-colors"
            >
              <span className="text-lg">🏨</span>
              <div>
                <div className="text-green-900 text-sm font-medium">Nearby Hotels</div>
                <div className="text-green-600 text-xs">
                  {c.county ? `Hotels near ${c.county} County` : 'Search nearby accommodations'}
                </div>
              </div>
            </a>

            <a
              href={`https://www.google.com/maps/search/restaurants+near+${lat},${lon}`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 bg-white border border-green-300 rounded-lg px-3 py-2 hover:bg-green-100 transition-colors"
            >
              <span className="text-lg">🍽️</span>
              <div>
                <div className="text-green-900 text-sm font-medium">Nearby Restaurants</div>
                <div className="text-green-600 text-xs">
                  {c.county ? `Dining near ${c.county} County` : 'Search nearby dining'}
                </div>
              </div>
            </a>
          </div>
        )}

        {/* Source */}
        {c.source_url && (
          <div className="pt-2 border-t border-gray-100">
            <a
              href={c.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-blue-600 hover:text-blue-800 text-xs font-medium"
            >
              View Source &rarr;
            </a>
          </div>
        )}

        {/* Metadata */}
        <div className="text-gray-300 text-xs pt-1 border-t border-gray-100">
          Conflict ID: {c.conflict_id}
        </div>
      </div>
    </div>
  )
}
