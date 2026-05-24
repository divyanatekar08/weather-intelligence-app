from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
import requests
import json
import csv
import io
from database import Base, engine, SessionLocal
from models import WeatherRecord

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Weather Intelligence App")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WeatherRequest(BaseModel):
    location: str
    start_date: str
    end_date: str

class WeatherUpdate(BaseModel):
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def validate_dates(start_date, end_date):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Dates must be in YYYY-MM-DD format")
    if start > end:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date")

def geocode_location(location):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": location, "count": 1, "language": "en", "format": "json"}
    response = requests.get(url, params=params, timeout=10)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Geocoding API request failed")
    data = response.json()
    if "results" not in data or len(data["results"]) == 0:
        raise HTTPException(status_code=404, detail="Location not found")
    result = data["results"][0]
    return {
        "name": result.get("name"),
        "country": result.get("country", ""),
        "latitude": result["latitude"],
        "longitude": result["longitude"]
    }

def fetch_weather(latitude, longitude, start_date, end_date):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current_weather": "true",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weathercode",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",
        "start_date": start_date,
        "end_date": end_date
    }
    response = requests.get(url, params=params, timeout=10)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Weather API request failed")
    return response.json()

def weather_summary_from_code(code):
    codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm"
    }
    return codes.get(code, "Weather data available")

@app.get("/")
def root():
    return {"message": "Weather Intelligence App API"}

@app.post("/weather")
def create_weather_record(request: WeatherRequest, db: Session = Depends(get_db)):
    validate_dates(request.start_date, request.end_date)
    geo = geocode_location(request.location)
    weather = fetch_weather(geo["latitude"], geo["longitude"], request.start_date, request.end_date)
    current = weather.get("current_weather", {})
    summary = weather_summary_from_code(current.get("weathercode"))

    record = WeatherRecord(
        location=f"{geo['name']}, {geo['country']}",
        latitude=geo["latitude"],
        longitude=geo["longitude"],
        start_date=request.start_date,
        end_date=request.end_date,
        current_temperature=current.get("temperature"),
        weather_summary=summary,
        forecast_json=json.dumps(weather)
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "location": record.location,
        "latitude": record.latitude,
        "longitude": record.longitude,
        "start_date": record.start_date,
        "end_date": record.end_date,
        "current_temperature": record.current_temperature,
        "weather_summary": record.weather_summary,
        "forecast": weather
    }

@app.get("/records")
def read_records(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).order_by(WeatherRecord.id.desc()).all()
    return [
        {
            "id": r.id,
            "location": r.location,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "start_date": r.start_date,
            "end_date": r.end_date,
            "current_temperature": r.current_temperature,
            "weather_summary": r.weather_summary,
            "forecast": json.loads(r.forecast_json),
            "created_at": r.created_at
        }
        for r in records
    ]

@app.get("/records/{record_id}")
def read_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return {
        "id": record.id,
        "location": record.location,
        "latitude": record.latitude,
        "longitude": record.longitude,
        "start_date": record.start_date,
        "end_date": record.end_date,
        "current_temperature": record.current_temperature,
        "weather_summary": record.weather_summary,
        "forecast": json.loads(record.forecast_json),
        "created_at": record.created_at
    }

@app.put("/records/{record_id}")
def update_record(record_id: int, request: WeatherUpdate, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    location = request.location if request.location else record.location
    start_date = request.start_date if request.start_date else record.start_date
    end_date = request.end_date if request.end_date else record.end_date

    validate_dates(start_date, end_date)
    geo = geocode_location(location)
    weather = fetch_weather(geo["latitude"], geo["longitude"], start_date, end_date)
    current = weather.get("current_weather", {})
    summary = weather_summary_from_code(current.get("weathercode"))

    record.location = f"{geo['name']}, {geo['country']}"
    record.latitude = geo["latitude"]
    record.longitude = geo["longitude"]
    record.start_date = start_date
    record.end_date = end_date
    record.current_temperature = current.get("temperature")
    record.weather_summary = summary
    record.forecast_json = json.dumps(weather)

    db.commit()
    db.refresh(record)

    return {"message": "Record updated successfully", "id": record.id}

@app.delete("/records/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
    return {"message": "Record deleted successfully"}

@app.get("/export/json")
def export_json(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()
    data = [
        {
            "id": r.id,
            "location": r.location,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "start_date": r.start_date,
            "end_date": r.end_date,
            "current_temperature": r.current_temperature,
            "weather_summary": r.weather_summary,
            "created_at": str(r.created_at)
        }
        for r in records
    ]
    return data

@app.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "location", "latitude", "longitude", "start_date", "end_date", "current_temperature", "weather_summary", "created_at"])
    for r in records:
        writer.writerow([r.id, r.location, r.latitude, r.longitude, r.start_date, r.end_date, r.current_temperature, r.weather_summary, r.created_at])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=weather_records.csv"}
    )