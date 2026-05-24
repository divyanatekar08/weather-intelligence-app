# Weather Intelligence App

This is a full-stack weather application built for the AI Engineer Intern Technical Assessment.

## Built By

Divya Natekar

## Tech Stack

Frontend:
- React
- Vite
- CSS

Backend:
- FastAPI
- SQLite
- SQLAlchemy
- Open-Meteo Weather API
- Open-Meteo Geocoding API

## Features

- Search weather by location
- Validate real locations using geocoding
- Fetch real current weather data
- Display 5-day forecast
- Store weather searches in SQLite
- Read saved records
- Update saved records
- Delete saved records
- Export records as CSV
- Export records as JSON
- Error handling for invalid locations, invalid dates, and API failures
- Responsive web layout

## Project Structure

```text
weather-app/
  backend/
    main.py
    database.py
    models.py
    requirements.txt
  frontend/
    src/
      App.jsx
      api.js
      style.css
    package.json
  README.md