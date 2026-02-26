from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from app import db
from app.models.booking import Booking, ReservedSeat, FloaterSeat
from app.services.booking_service import BookingService
from app.models.schedule import is_batch_scheduled, get_scheduled_batches

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    """Dashboard home"""
    # Get employee's upcoming bookings
    start_date = datetime.utcnow().date()
    end_date = start_date + timedelta(days=14)
    
    bookings = BookingService.get_employee_bookings(
        current_user.id,
        start_date=start_date,
        end_date=end_date
    )
    
    # Get seat availability for next 14 days
    availability = {}
    for i in range(14):
        date = start_date + timedelta(days=i)
        availability[str(date)] = BookingService.get_available_seats(date)
    
    return render_template('dashboard/index.html',
                         bookings=bookings,
                         availability=availability,
                         current_user=current_user)

@dashboard_bp.route('/schedule')
@login_required
def schedule():
    """View schedule"""
    start_date = datetime.utcnow().date()
    schedule_info = {}
    
    for i in range(14):
        date = start_date + timedelta(days=i)
        is_scheduled = is_batch_scheduled(current_user.batch_id, date)
        day_name = date.strftime('%A')
        schedule_info[str(date)] = {
            'date': str(date),
            'day': day_name,
            'scheduled': is_scheduled
        }
    
    return render_template('dashboard/schedule.html', schedule=schedule_info)

@dashboard_bp.route('/bookings')
@login_required
def bookings():
    """View all bookings"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    else:
        start_date = datetime.utcnow().date()
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    else:
        end_date = start_date + timedelta(days=30)
    
    bookings = BookingService.get_employee_bookings(
        current_user.id,
        start_date=start_date,
        end_date=end_date
    )
    
    return render_template('dashboard/bookings.html',
                         bookings=bookings,
                         start_date=start_date,
                         end_date=end_date)
