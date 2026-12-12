import { useState } from 'react'
import { Search, RotateCcw } from 'lucide-react'
import FormInput from '../common/FormInput'
import ErrorMessage from '../common/ErrorMessage'

const initialFilters = {
  name: '',
  venue: '',
  category: '',
  start_date: '',
  end_date: '',
  min_price: '',
  max_price: '',
}

export default function EventFilters({
  onSearch,
  onReset,
  loading,
}) {
  const [filters, setFilters] = useState(initialFilters)
  const [error, setError] = useState('')

  function handleChange(event) {
    const { name, value } = event.target

    setFilters((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setError('Start date cannot be after end date.')
      return
    }

    if (
      filters.min_price !== '' &&
      filters.max_price !== '' &&
      Number(filters.min_price) > Number(filters.max_price)
    ) {
      setError('Minimum price cannot exceed maximum price.')
      return
    }

    onSearch({
      ...filters,
      name: filters.name.trim(),
      venue: filters.venue.trim(),
      category: filters.category.trim(),

      start_date: filters.start_date
        ? new Date(
            `${filters.start_date}T00:00:00`
          ).toISOString()
        : '',

      end_date: filters.end_date
        ? new Date(
            `${filters.end_date}T23:59:59.999`
          ).toISOString()
        : '',
    })
  }

  function handleReset() {
    setFilters(initialFilters)
    setError('')
    onReset()
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <h2 className="text-lg font-semibold">
        Find your next event
      </h2>

      <ErrorMessage message={error} />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">

        <FormInput
          id="filter-name"
          name="name"
          label="Event name"
          placeholder="Search events"
          value={filters.name}
          onChange={handleChange}
        />

        <FormInput
          id="filter-venue"
          name="venue"
          label="Venue"
          placeholder="Enter venue"
          value={filters.venue}
          onChange={handleChange}
        />

        <FormInput
          id="filter-category"
          name="category"
          label="Category"
          placeholder="Music, Sports, Technology"
          value={filters.category}
          onChange={handleChange}
        />

      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">

        <FormInput
          id="filter-start-date"
          name="start_date"
          label="Start date"
          type="date"
          value={filters.start_date}
          onChange={handleChange}
        />

        <FormInput
          id="filter-end-date"
          name="end_date"
          label="End date"
          type="date"
          value={filters.end_date}
          onChange={handleChange}
        />

        <FormInput
          id="filter-min-price"
          name="min_price"
          label="Minimum price"
          type="number"
          min="0"
          step="0.01"
          placeholder="0"
          value={filters.min_price}
          onChange={handleChange}
        />

        <FormInput
          id="filter-max-price"
          name="max_price"
          label="Maximum price"
          type="number"
          min="0"
          step="0.01"
          placeholder="Any price"
          value={filters.max_price}
          onChange={handleChange}
        />

      </div>

      <div className="flex flex-wrap gap-3">

        <button
          type="submit"
          disabled={loading}
          className="flex items-center gap-2 rounded-lg bg-violet-600 px-6 py-3 font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
        >
          <Search size={18} />
          Search
        </button>

        <button
          type="button"
          disabled={loading}
          onClick={handleReset}
          className="flex items-center gap-2 rounded-lg border border-slate-300 px-6 py-3 font-medium text-slate-700 hover:bg-slate-100 disabled:opacity-50"
        >
          <RotateCcw size={17} />
          Reset
        </button>

      </div>
    </form>
  )
}