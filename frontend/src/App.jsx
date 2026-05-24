import React, {useEffect, useState} from "react";
import {CloudSun, Trash2, RefreshCcw, Download} from "lucide-react";
import {createWeather, getRecords, updateRecord, deleteRecord, exportCSV, exportJSON} from "./api";
import "./style.css";

export default function App() {
  const [location, setLocation] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [weather, setWeather] = useState(null);
  const [records, setRecords] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [editingId, setEditingId] = useState(null);

  async function loadRecords() {
    const data = await getRecords();
    setRecords(data);
  }

  useEffect(() => {
    loadRecords().catch(() => setError("Could not load saved records"));
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = {location, start_date: startDate, end_date: endDate};
      let result;
      if (editingId) {
        await updateRecord(editingId, data);
        result = await createWeather(data);
        setEditingId(null);
      } else {
        result = await createWeather(data);
      }
      setWeather(result);
      setLocation("");
      setStartDate("");
      setEndDate("");
      await loadRecords();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id) {
    setError("");
    try {
      await deleteRecord(id);
      await loadRecords();
    } catch (err) {
      setError(err.message);
    }
  }

  function startEdit(record) {
    setEditingId(record.id);
    setLocation(record.location.split(",")[0]);
    setStartDate(record.start_date);
    setEndDate(record.end_date);
    window.scrollTo({top: 0, behavior: "smooth"});
  }

  function getDailyForecast(data) {
    if (!data || !data.forecast || !data.forecast.daily) return [];
    const daily = data.forecast.daily;
    return daily.time.map((date, index) => ({
      date,
      max: daily.temperature_2m_max[index],
      min: daily.temperature_2m_min[index],
      rain: daily.precipitation_probability_max[index]
    }));
  }

  return (
    <div className="page">
      <header className="header">
        <div>
          <h1>Weather Intelligence App</h1>
          <p>Built by Divya Natekar for the AI Engineer Intern Technical Assessment</p>
        </div>
        <CloudSun size={46} />
      </header>

      <main className="layout">
        <section className="card">
          <h2>{editingId ? "Update Weather Record" : "Search Weather"}</h2>
          <form onSubmit={handleSubmit} className="form">
            <label>Location</label>
            <input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="New York, Jersey City, London" required />

            <label>Start Date</label>
            <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} required />

            <label>End Date</label>
            <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} required />

            <button type="submit" disabled={loading}>
              {loading ? "Loading..." : editingId ? "Update Record" : "Get Weather"}
            </button>
          </form>

          {error && <div className="error">{error}</div>}
        </section>

        {weather && (
          <section className="card">
            <h2>Current Weather</h2>
            <div className="current">
              <div>
                <h3>{weather.location}</h3>
                <p>{weather.weather_summary}</p>
              </div>
              <strong>{weather.current_temperature}°F</strong>
            </div>

            <h2>Forecast</h2>
            <div className="forecast">
              {getDailyForecast(weather).slice(0, 5).map((day) => (
                <div className="forecast-card" key={day.date}>
                  <h4>{day.date}</h4>
                  <p>High: {day.max}°F</p>
                  <p>Low: {day.min}°F</p>
                  <p>Rain: {day.rain ?? 0}%</p>
                </div>
              ))}
            </div>
          </section>
        )}

        <section className="card wide">
          <div className="section-head">
            <h2>Saved Weather Records</h2>
            <div className="actions">
              <button onClick={exportCSV}><Download size={16} /> CSV</button>
              <button onClick={exportJSON}><Download size={16} /> JSON</button>
            </div>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Location</th>
                  <th>Date Range</th>
                  <th>Temperature</th>
                  <th>Summary</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {records.map((record) => (
                  <tr key={record.id}>
                    <td>{record.id}</td>
                    <td>{record.location}</td>
                    <td>{record.start_date} to {record.end_date}</td>
                    <td>{record.current_temperature}°F</td>
                    <td>{record.weather_summary}</td>
                    <td className="row-actions">
                      <button onClick={() => startEdit(record)}><RefreshCcw size={16} /></button>
                      <button onClick={() => handleDelete(record.id)}><Trash2 size={16} /></button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card wide">
          <h2>About PM Accelerator</h2>
          <p>
            Product Manager Accelerator is a professional community and training platform focused on helping aspiring and current product managers develop practical skills, build real projects, and prepare for product management careers.
          </p>
        </section>
      </main>
    </div>
  );
}