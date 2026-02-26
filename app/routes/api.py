from flask import Blueprint, jsonify, request, current_app
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from app import db
from app.models.booking import Booking, ReservedSeat, FloaterSeat
from app.models.schedule import is_batch_scheduled
from app.services.booking_service import BookingService

api_bp = Blueprint('api', __name__)

@api_bp.route('/availability/<date_str>')
def get_availability(date_str):
    """Get seat availability for a specific date"""
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except:
        return jsonify({'error': 'Invalid date format'}), 400
    
    # Initialize seats if not already done
    BookingService.initialize_seats_for_date(date)
    
    # Convert vacant reserved to floater
    BookingService.convert_vacant_reserved_to_floater(date)
    
    availability = BookingService.get_available_seats(date)
    
    return jsonify({
        'date': str(date),
        'reserved_available': availability['reserved'],
        'floater_available': availability['floater'],
        'total_available': availability['total']
    })

@api_bp.route('/schedule/<int:employee_id>')
def get_employee_schedule(employee_id):
    """Get employee schedule for next 14 days"""
    if current_user.id != employee_id and not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    from app.models.employee import Employee
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({'error': 'Employee not found'}), 404
    
    start_date = datetime.utcnow().date()
    schedule = {}
    
    for i in range(14):
        date = start_date + timedelta(days=i)
        is_scheduled = is_batch_scheduled(employee.batch_id, date)
        day_name = date.strftime('%A')
        
        schedule[str(date)] = {
            'date': str(date),
            'day': day_name,
            'scheduled': is_scheduled
        }
    
    return jsonify(schedule)

@api_bp.route('/bookings/<int:employee_id>')
@login_required
def get_employee_bookings(employee_id):
    """Get employee bookings"""
    if current_user.id != employee_id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    bookings = BookingService.get_employee_bookings(employee_id, start_date, end_date)
    
    return jsonify({
        'bookings': [{
            'id': b.id,
            'date': str(b.booking_date),
            'seat_type': b.seat_type,
            'seat_number': b.seat_number,
            'status': b.status
        } for b in bookings]
    })

@api_bp.route('/check-floater-eligibility')
@login_required
def check_floater_eligibility():
    """Check if user can book floater seat today"""
    now = datetime.utcnow()
    floater_hour = current_app.config['FLOATER_BOOKING_HOUR']
    
    can_book = now.hour >= floater_hour
    next_eligible_time = None
    
    if not can_book:
        next_eligible = now.replace(hour=floater_hour, minute=0, second=0, microsecond=0)
        if next_eligible <= now:
            next_eligible = next_eligible + timedelta(days=1)
        next_eligible_time = next_eligible.isoformat()
    
    return jsonify({
        'can_book': can_book,
        'current_time': now.isoformat(),
        'floater_booking_hour': floater_hour,
        'next_eligible_time': next_eligible_time
    })

@api_bp.route('/stats')
@login_required
def get_stats():
    """Get booking statistics"""
    start_date = datetime.utcnow().date()
    end_date = start_date + timedelta(days=14)
    
    total_bookings = Booking.query.filter(
        Booking.employee_id == current_user.id,
        Booking.booking_date >= start_date,
        Booking.booking_date <= end_date
    ).count()
    
    reserved_bookings = Booking.query.filter(
        Booking.employee_id == current_user.id,
        Booking.seat_type == 'reserved',
        Booking.booking_date >= start_date,
        Booking.booking_date <= end_date
    ).count()
    
    floater_bookings = total_bookings - reserved_bookings
    
    return jsonify({
        'total_bookings': total_bookings,
        'reserved_bookings': reserved_bookings,
        'floater_bookings': floater_bookings,
        'period_start': str(start_date),
        'period_end': str(end_date)
    })
