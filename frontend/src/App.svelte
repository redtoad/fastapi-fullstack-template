<script>
  import { onMount } from 'svelte';

  const API_BASE = import.meta.env.BACKEND_URL;

  let phase = 'locating'; // 'locating' | 'fetching' | 'data' | 'error'
  let weather = null;
  let errorMsg = '';
  let history = [];

  function formatTime(unix) {
    return new Date(unix * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  function formatDate(iso) {
    return new Date(iso).toLocaleString([], {
      month: 'short', day: 'numeric',
      hour: '2-digit', minute: '2-digit',
    });
  }

  async function loadHistory() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/weather/history`);
      if (res.ok) history = await res.json();
    } catch {
      // history is best-effort — don't surface errors
    }
  }

  async function load() {
    phase = 'locating';
    weather = null;
    errorMsg = '';

    let position;
    try {
      position = await new Promise((resolve, reject) =>
        navigator.geolocation.getCurrentPosition(resolve, reject)
      );
    } catch {
      errorMsg = 'Location access was denied. Please allow it in your browser and try again.';
      phase = 'error';
      return;
    }

    phase = 'fetching';
    const { latitude: lat, longitude: lon } = position.coords;

    try {
      const res = await fetch(`${API_BASE}/api/v1/weather?lat=${lat}&lon=${lon}`);
      if (!res.ok) throw new Error('bad response');
      weather = await res.json();
      phase = 'data';
      await loadHistory();
    } catch {
      errorMsg = "Couldn't fetch weather data. Please check your connection and try again.";
      phase = 'error';
    }
  }

  onMount(async () => {
    await loadHistory();
    load();
  });
</script>

<div class="layout">
  <div class="card">
    {#if phase === 'locating' || phase === 'fetching'}
      <div class="center">
        <div class="spinner"></div>
        <span>{phase === 'locating' ? 'Fetching your location…' : 'Getting weather…'}</span>
      </div>

    {:else if phase === 'data' && weather}
      <div class="card-header">
        <span class="location">{weather.city}, {weather.country}</span>
        <button class="refresh-btn" onclick={load}>↺</button>
      </div>
      <div class="temp">{Math.round(weather.temp_c)}°C</div>
      <div class="condition">
        <img
          src={`https://openweathermap.org/img/wn/${weather.icon}@2x.png`}
          alt={weather.condition}
        />
        {weather.condition} · Feels like {Math.round(weather.feels_like_c)}°C
      </div>
      <hr class="divider" />
      <div class="detail-row">
        <span>💧 {weather.humidity}%</span>
        <span>💨 {weather.wind_kph} km/h</span>
        <span>↓{Math.round(weather.temp_min_c)}° ↑{Math.round(weather.temp_max_c)}°</span>
      </div>
      <div class="detail-row">
        <span>🌅 Sunrise {formatTime(weather.sunrise)}</span>
        <span>🌇 Sunset {formatTime(weather.sunset)}</span>
      </div>

    {:else if phase === 'error'}
      <div class="error-state">
        <div class="error-icon">⚠️</div>
        <p class="error-msg">{errorMsg}</p>
        <button class="retry-btn" onclick={load}>Try again</button>
      </div>
    {/if}
  </div>

  {#if history.length > 0}
    <div class="history">
      <h2 class="history-title">Previously fetched</h2>
      <ul class="history-list">
        {#each history as entry (entry.city + entry.country)}
          <li class="history-item">
            <img
              src={`https://openweathermap.org/img/wn/${entry.icon}.png`}
              alt={entry.condition}
              class="history-icon"
            />
            <span class="history-location">{entry.city}, {entry.country}</span>
            <span class="history-temp">{Math.round(entry.temp_c)}°C</span>
            <span class="history-condition">{entry.condition}</span>
            <span class="history-time">{formatDate(entry.fetched_at)}</span>
          </li>
        {/each}
      </ul>
    </div>
  {/if}
</div>
