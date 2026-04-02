import { useEffect, useRef } from 'react'
import L from 'leaflet'
import 'leaflet.markercluster'

const TEXAS_CENTER = [31.5, -99.5]
const TEXAS_BOUNDS = [[25.8, -106.6], [36.5, -93.5]]

const outcomeColor = {
  'US Victory': '#3b82f6',
  'Native Victory': '#ef4444',
  'Inconclusive': '#f59e0b',
  'Unknown': '#6b7280'
}

const decadeColor = {
  1820: '#6366f1',
  1830: '#8b5cf6',
  1840: '#a855f7',
  1850: '#d946ef',
  1860: '#ec4899',
  1870: '#f43f5e',
  1880: '#ef4444',
}

function createMarkerIcon(conflict, isHighlighted) {
  const color = outcomeColor[conflict.outcome] || '#6b7280'
  const size = isHighlighted ? 20 : 16
  const border = isHighlighted ? '3px solid #10b981' : '2px solid white'
  const shadow = isHighlighted ? '0 0 12px rgba(16,185,129,0.6)' : '0 2px 6px rgba(0,0,0,0.4)'
  const total = size + 6

  return L.divIcon({
    className: 'conflict-marker-icon',
    html: `<div style="
      width:${size}px;height:${size}px;
      background:${color};
      border-radius:50%;
      border:${border};
      box-shadow:${shadow};
      cursor:pointer;
    "></div>`,
    iconSize: [total, total],
    iconAnchor: [total / 2, total / 2]
  })
}

export default function MapView({ conflicts, highlightedIds, onSelectConflict, selectedConflict }) {
  const mapRef = useRef(null)
  const mapInstanceRef = useRef(null)
  const clusterRef = useRef(null)
  const markersRef = useRef(new Map())

  // Initialize map
  useEffect(() => {
    if (mapInstanceRef.current) return

    const map = L.map(mapRef.current, {
      center: TEXAS_CENTER,
      zoom: 6,
      maxBounds: TEXAS_BOUNDS,
      minZoom: 5
    })

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map)

    mapInstanceRef.current = map

    return () => {
      map.remove()
      mapInstanceRef.current = null
    }
  }, [])

  // Update markers when conflicts change
  useEffect(() => {
    const map = mapInstanceRef.current
    if (!map) return

    // Remove old cluster group
    if (clusterRef.current) {
      map.removeLayer(clusterRef.current)
    }

    const cluster = L.markerClusterGroup({
      maxClusterRadius: 40,
      spiderfyOnMaxZoom: true,
      showCoverageOnHover: false,
      iconCreateFunction: (clstr) => {
        const count = clstr.getChildCount()
        let size = 'small'
        if (count > 20) size = 'large'
        else if (count > 5) size = 'medium'
        return L.divIcon({
          html: `<div><span>${count}</span></div>`,
          className: `marker-cluster marker-cluster-${size}`,
          iconSize: L.point(40, 40)
        })
      }
    })

    markersRef.current.clear()

    conflicts.forEach(c => {
      if (!c.latitude || !c.longitude) return

      const isHighlighted = highlightedIds.has(c.conflict_id)
      const icon = createMarkerIcon(c, isHighlighted)
      const marker = L.marker([c.latitude, c.longitude], { icon })

      marker.bindTooltip(c.name, { direction: 'top', offset: [0, -8] })
      marker.on('click', () => onSelectConflict(c))

      markersRef.current.set(c.conflict_id, marker)
      cluster.addLayer(marker)
    })

    map.addLayer(cluster)
    clusterRef.current = cluster
  }, [conflicts, highlightedIds, onSelectConflict])

  // Pan to selected conflict
  useEffect(() => {
    if (selectedConflict?.latitude && mapInstanceRef.current) {
      mapInstanceRef.current.flyTo(
        [selectedConflict.latitude, selectedConflict.longitude],
        10,
        { duration: 0.5 }
      )
    }
  }, [selectedConflict])

  return <div ref={mapRef} className="h-full w-full" />
}
