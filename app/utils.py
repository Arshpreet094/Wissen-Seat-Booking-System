"""Utility functions and helpers for the seating application"""
from datetime import datetime, timedelta
from flask import current_app
from app.models.schedule import is_batch_scheduled

def get_current_week_cycle():
    """
    Get current week cycle (1 or 2) based on a simplified assumption.
    In production, this should be based on an actual cycle start date.
    """
    # Assuming the week cycle starts on January 1, 2026
    cycle_start = datetime(2026, 1, 1)
    weeks_since_start = (datetime.utcnow() - cycle_start).days // 7
    return (weeks_since_start % 2) + 1

def is_floater_booking_window():
    """Check if we're in floater booking window (after 3 PM)"""
    now = datetime.utcnow()
    floater_hour = current_app.config['FLOATER_BOOKING_HOUR']
    return now.hour >= floater_hour

def get_next_floater_booking_time():
    """Get the next time floater booking becomes available"""
    now = datetime.utcnow()
    floater_hour = current_app.config['FLOATER_BOOKING_HOUR']
    
    # Today's floater time
    today_floater = now.replace(hour=floater_hour, minute=0, second=0, microsecond=0)
    
    if now < today_floater:
        return today_floater
    else:
        # Tomorrow's floater time
        return today_floater + timedelta(days=1)

def can_book_reserved_for_date(employee, date):
    """Check if employee is scheduled for a specific date"""
    return is_batch_scheduled(employee.batch_id, date)

def get_employee_scheduled_dates(employee, start_date, end_date):
    """Get all scheduled dates for an employee in a date range"""
    scheduled_dates = []
    current = start_date
    
    while current <= end_date:
        if is_batch_scheduled(employee.batch_id, current):
            scheduled_dates.append(current)
        current += timedelta(days=1)
    
    return scheduled_dates

def validate_date_range(start_date, end_date, min_days_ahead=14):
    """
    Validate a date range for booking.
    
    Args:
        start_date: Start date
        end_date: End date
        min_days_ahead: Minimum days in the future
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    today = datetime.utcnow().date()
    
    # Check date order
    if start_date > end_date:
        return False, "Start date must be before or equal to end date"
    
    # Check minimum days ahead
    if start_date < today + timedelta(days=min_days_ahead):
        return False, f"Dates must be at least {min_days_ahead} days in advance"
    
    # Check booking duration
    duration = (end_date - start_date).days + 1
    if duration < 1:
        return False, "Booking must be for at least 1 day"
    
    return True, "Valid date range"

def format_booking_status(status):
    """Format booking status for display"""
    status_display = {
        'confirmed': '✓ Confirmed',
        'pending': '⏱ Pending',
        'cancelled': '✗ Cancelled',
        'no_show': '✗ No Show'
    }
    return status_display.get(status, status.title())

def get_seat_availability_percentage(available, total):
    """Calculate seat availability percentage"""
    if total == 0:
        return 0
    return round((available / total) * 100, 1)

def format_date_for_display(date):
    """Format date for display"""
    return date.strftime('%d %b %Y')

def get_day_name(date):
    """Get day name for a date"""
    return date.strftime('%A')

def get_batch_schedule_display(batch_id):
    """Get human-readable schedule for a batch"""
    schedules = {
        1: {
            'name': 'Batch 1',
            'week1': 'Monday, Tuesday, Wednesday',
            'week2': 'Thursday, Friday'
        },
        2: {
            'name': 'Batch 2',
            'week1': 'Thursday, Friday',
            'week2': 'Monday, Tuesday, Wednesday'
        }
    }
    return schedules.get(batch_id, {})

def validate_email(email):
    """Basic email validation"""
    return '@' in email and '.' in email.split('@')[1]

def validate_password(password):
    """
    Validate password strength.
    Returns (is_valid, error_message)
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, "Password is valid"

def calculate_booking_duration(start_date, end_date):
    """Calculate number of days in booking period"""
    return (end_date - start_date).days + 1

def get_working_days_in_range(start_date, end_date):
    """Get count of working days (Mon-Fri) in date range"""
    count = 0
    current = start_date
    
    while current <= end_date:
        # 0=Monday, 1=Tuesday, 2=Wednesday, 3=Thursday, 4=Friday
        if current.weekday() < 5:
            count += 1
        current += timedelta(days=1)
    
    return count

def is_weekend(date):
    """Check if date is a weekend"""
    return date.weekday() >= 5

def get_next_business_day(date):
    """Get next business day (skips weekends)"""
    next_day = date + timedelta(days=1)
    while next_day.weekday() >= 5:
        next_day += timedelta(days=1)
    return next_day
