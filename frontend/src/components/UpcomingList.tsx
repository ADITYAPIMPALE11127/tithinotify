import type { CalendarResponse } from '../api'

interface Props {
  calendar: CalendarResponse
  today?: string
}

interface Item {
  date: string
  display_name: string
  marathi_name: string
  kind: 'observance' | 'festival'
}

export function UpcomingList({ calendar, today }: Props) {
  const todayIso = today ?? new Date().toISOString().slice(0, 10)

  const items: Item[] = []
  for (const [key, entries] of Object.entries(calendar.city.observances)) {
    const meta = calendar.observance_meta[key]
    if (!meta) continue
    for (const e of entries) {
      if (e.date >= todayIso) {
        items.push({
          date: e.date,
          display_name: meta.display_name,
          marathi_name: meta.marathi_name,
          kind: 'observance',
        })
      }
    }
  }
  for (const f of calendar.city.festivals) {
    const meta = calendar.festival_meta[f.key]
    if (!meta) continue
    if (f.date >= todayIso) {
      items.push({
        date: f.date,
        display_name: meta.display_name,
        marathi_name: meta.marathi_name,
        kind: 'festival',
      })
    }
  }
  items.sort((a, b) => a.date.localeCompare(b.date))

  if (items.length === 0) {
    return <p className="text-gray-500">No upcoming observances in {calendar.year}.</p>
  }

  return (
    <ul className="divide-y divide-gray-200 bg-white rounded-lg shadow-sm">
      {items.slice(0, 12).map((it, i) => (
        <li key={`${it.date}-${it.display_name}-${i}`} className="px-4 py-3 flex items-baseline justify-between gap-4">
          <div>
            <div className="font-medium text-gray-900">{it.display_name}</div>
            <div className="text-sm text-gray-500">{it.marathi_name}</div>
          </div>
          <div className="text-right">
            <div className="text-sm font-mono text-gray-700">{it.date}</div>
            <div className="text-xs text-gray-400">{it.kind}</div>
          </div>
        </li>
      ))}
    </ul>
  )
}