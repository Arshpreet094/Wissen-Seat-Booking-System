import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///seating.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Booking configuration
    RESERVED_SEATS_PER_DAY = 40
    FLOATER_SEATS_PER_DAY = 10
    RESERVED_BOOKING_DAYS = 14  # 2 weeks
    FLOATER_BOOKING_DAYS = 1
    FLOATER_BOOKING_HOUR = 15  # 3 PM
    
    # Squad and batch configuration
    TOTAL_EMPLOYEES = 80
    TOTAL_SQUADS = 10
    EMPLOYEES_PER_SQUAD = 8
    SQUADS_PER_BATCH = 5
    TOTAL_BATCHES = 2

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
