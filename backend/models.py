from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime
from database import Base

class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, index=True)
    latitude = Column(Float)
    longitude = Column(Float)
    start_date = Column(String)
    end_date = Column(String)
    current_temperature = Column(Float)
    weather_summary = Column(String)
    forecast_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)