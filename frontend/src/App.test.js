import { render, screen, waitFor } from '@testing-library/svelte'
import userEvent from '@testing-library/user-event'
import { vi, describe, it, expect, beforeEach } from 'vitest'
import App from './App.svelte'

const WEATHER = {
  city: 'Berlin',
  country: 'DE',
  condition: 'Scattered Clouds',
  icon: '03d',
  temp_c: 14.2,
  feels_like_c: 13.1,
  temp_min_c: 11.0,
  temp_max_c: 16.5,
  humidity: 72,
  wind_kph: 18.0,
  sunrise: 1716864240,
  sunset: 1716921660,
}

function mockGeolocationSuccess() {
  vi.stubGlobal('navigator', {
    geolocation: {
      getCurrentPosition: (resolve) =>
        resolve({ coords: { latitude: 52.52, longitude: 13.41 } }),
    },
  })
}

function mockGeolocationDenied() {
  vi.stubGlobal('navigator', {
    geolocation: {
      getCurrentPosition: (_, reject) => reject(new Error('denied')),
    },
  })
}

beforeEach(() => {
  vi.restoreAllMocks()
})

describe('loading state', () => {
  it('shows locating spinner on mount', () => {
    mockGeolocationSuccess()
    vi.stubGlobal('fetch', () => new Promise(() => {})) // never resolves

    render(App)

    expect(screen.getByText('Fetching your location…')).toBeInTheDocument()
    expect(document.querySelector('.spinner')).toBeInTheDocument()
  })
})

describe('data state', () => {
  it('renders weather card after successful fetch', async () => {
    mockGeolocationSuccess()
    vi.stubGlobal('fetch', () =>
      Promise.resolve({ ok: true, json: () => Promise.resolve(WEATHER) })
    )

    render(App)

    await waitFor(() => screen.getByText('Berlin, DE'))

    expect(screen.getByText('14°C')).toBeInTheDocument()
    expect(screen.getByText(/Scattered Clouds/)).toBeInTheDocument()
    expect(screen.getByText(/Feels like 13°C/)).toBeInTheDocument()
    expect(screen.getByText('💧 72%')).toBeInTheDocument()
    expect(screen.getByText('💨 18 km/h')).toBeInTheDocument()
    expect(screen.getByText('↓11° ↑17°')).toBeInTheDocument()
    expect(screen.getByRole('img', { name: 'Scattered Clouds' })).toHaveAttribute(
      'src',
      'https://openweathermap.org/img/wn/03d@2x.png'
    )
  })

  it('calls fetch with correct lat/lon', async () => {
    mockGeolocationSuccess()
    const fetchMock = vi.fn(() =>
      Promise.resolve({ ok: true, json: () => Promise.resolve(WEATHER) })
    )
    vi.stubGlobal('fetch', fetchMock)

    render(App)

    await waitFor(() => screen.getByText('Berlin, DE'))
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('lat=52.52')
    )
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('lon=13.41')
    )
  })
})

describe('error state', () => {
  it('shows location denied message when geolocation is refused', async () => {
    mockGeolocationDenied()
    vi.stubGlobal('fetch', vi.fn())

    render(App)

    await waitFor(() =>
      screen.getByText('Location access was denied. Please allow it in your browser and try again.')
    )
    expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument()
  })

  it('shows network error message when fetch fails', async () => {
    mockGeolocationSuccess()
    vi.stubGlobal('fetch', () =>
      Promise.resolve({ ok: false })
    )

    render(App)

    await waitFor(() =>
      screen.getByText("Couldn't fetch weather data. Please check your connection and try again.")
    )
    expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument()
  })
})

describe('refresh', () => {
  it('re-fetches when refresh button is clicked', async () => {
    mockGeolocationSuccess()
    const fetchMock = vi.fn(() =>
      Promise.resolve({ ok: true, json: () => Promise.resolve(WEATHER) })
    )
    vi.stubGlobal('fetch', fetchMock)

    render(App)
    await waitFor(() => screen.getByText('Berlin, DE'))

    expect(fetchMock).toHaveBeenCalledTimes(1)
    await userEvent.click(screen.getByRole('button', { name: '↺' }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2))
  })

  it('re-fetches when Try again is clicked after error', async () => {
    mockGeolocationDenied()
    vi.stubGlobal('fetch', vi.fn())

    render(App)
    await waitFor(() => screen.getByRole('button', { name: 'Try again' }))

    // Now let it succeed on retry
    mockGeolocationSuccess()
    vi.stubGlobal('fetch', () =>
      Promise.resolve({ ok: true, json: () => Promise.resolve(WEATHER) })
    )

    await userEvent.click(screen.getByRole('button', { name: 'Try again' }))
    await waitFor(() => screen.getByText('Berlin, DE'))
  })
})
