import type { City } from '../api'

interface Props {
  cities: City[]
  selected: string | null
  onSelect: (key: string) => void
}

export function CityPicker({ cities, selected, onSelect }: Props) {
  return (
    <div className="flex flex-wrap gap-2">
      {cities.map((c) => (
        <button
          key={c.key}
          onClick={() => onSelect(c.key)}
          className={
            'px-3 py-1.5 rounded-full text-sm font-medium transition-colors ' +
            (selected === c.key
              ? 'bg-brand-600 text-white'
              : 'bg-white text-gray-700 border border-gray-300 hover:border-brand-500')
          }
        >
          {c.name}
        </button>
      ))}
    </div>
  )
}