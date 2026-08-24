from datetime import timedelta
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'eco-recycle-secret-key')
    database_url = os.getenv('DATABASE_URL', f'sqlite:///{BASE_DIR / "eco_recycle.db"}')
    SQLALCHEMY_DATABASE_URI = database_url.replace('postgres://', 'postgresql+psycopg://', 1) if database_url.startswith('postgres://') else database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'eco-recycle-jwt-secret')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    PAYSTACK_SECRET_KEY = os.getenv('PAYSTACK_SECRET_KEY', '')
    CORS_ORIGINS = ['*']
    DEMO_MODE = os.getenv('DEMO_MODE', 'true').lower() == 'true'
    DEMO_ADMIN_EMAIL = os.getenv('DEMO_ADMIN_EMAIL', 'admin@ecorecycle.local')
    DEMO_ADMIN_PASSWORD = os.getenv('DEMO_ADMIN_PASSWORD', 'ECO-ZAHRADDENSULEIMAN-2026')


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
