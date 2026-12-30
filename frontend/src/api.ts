const API_BASE = import.meta.env.VITE_API_BASE ?? ''

export interface City {
  key: string
  name: string
  lat: number
  lon: number
}

export interface ObservanceEntry {
  date: string
  rule: string
}

export interface FestivalEntry {
  key: string
  date: string
  base_observance: string
  day_offset: number
}

export interface CityCalendar {
  name: string
  lat: number
  lon: number
  observances: Record<string, ObservanceEntry[]>
  festivals: FestivalEntry[]
}

export interface ObservanceMeta {
  display_name: string
  marathi_name: string
  tithi: number
  paksha: string
  anchor: string
  confidence: string
  verified_against: string
}

export interface FestivalMeta {
  display_name: string
  marathi_name: string
  base_observance: string
  lunar_month: string
  confidence: string
  convention_note: string
}

export interface CalendarResponse {
  schema_version: number
  year: number
  timezone: string
  city_key: string
  city: CityCalendar
  observance_meta: Record<string, ObservanceMeta>
  festival_meta: Record<string, FestivalMeta>
}

export async function fetchCities(): Promise<City[]> {
  const res = await fetch(`${API_BASE}/api/cities`)
  if (!res.ok) throw new Error(`cities: ${res.status}`)
  const data = await res.json()
  return data.cities as City[]
}

export async function fetchCalendar(cityKey: string): Promise<CalendarResponse> {
  const res = await fetch(`${API_BASE}/api/calendar?city=${encodeURIComponent(cityKey)}`)
  if (!res.ok) throw new Error(`calendar: ${res.status}`)
  return (await res.json()) as CalendarResponse
}