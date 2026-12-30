import { useEffect, useState } from 'react'
import { fetchCalendar, fetchCities, type CalendarResponse, type City } from './api'
import { CityPicker } from './components/CityPicker'
import { UpcomingList } from './components/UpcomingList'

export default function App() {
  const [cities, setCities] = useState<City[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [calendar, setCalendar] = useState<CalendarResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchCities()
      .then((cs) => {
        setCities(cs)
        if (cs.length > 0) setSelected(cs[0].key)
      })
      .catch((e) => setError(String(e)))
  }, [])

  useEffect(() => {
    if (!selected) return
    setCalendar(null)
    fetchCalendar(selected)
      .then(setCalendar)
      .catch((e) => setError(String(e)))
  }, [selected])

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <h1 className="text-xl font-semibold text-gray-900">TithiNotify</h1>
          <p className="text-sm text-gray-500">Marathi calendar & vrat reminders</p>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-6 space-y-6">
        {error && (
          <div className="rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <section>
          <h2 className="text-sm font-medium text-gray-700 mb-2">City</h2>
          <CityPicker cities={cities} selected={selected} onSelect={setSelected} />
        </section>

        {calendar && (
          <section>
            <h2 className="text-sm font-medium text-gray-700 mb-2">
              Upcoming — {calendar.city.name} ({calendar.year})
            </h2>
            <UpcomingList calendar={calendar} />
          </section>
        )}

        {!calendar && selected && !error && (
          <p className="text-gray-500">Loading {selected}…</p>
        )}
      </main>
    </div>
  )
}