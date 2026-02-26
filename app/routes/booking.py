from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from app import db
from app.models.booking import Booking
from app.models.schedule import is_batch_scheduled
from app.services.booking_service import BookingService

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/reserved', methods=['GET', 'POST'])
@login_required
def book_reserved():
    """Book reserved seats"""
    if request.method == 'POST':
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except:
            flash('Invalid date format', 'error')
            return redirect(url_for('booking.book_reserved'))
        
        # Validate dates
        if start_date > end_date:
            flash('Start date must be before end date', 'error')
            return redirect(url_for('booking.book_reserved'))
        
        # Check if at least 2 weeks ahead
        min_date = datetime.utcnow().date() + timedelta(days=14)
        if start_date < min_date:
            flash('Reserved seats must be booked at least 2 weeks in advance', 'error')
            return redirect(url_for('booking.book_reserved'))
        
        success, message = BookingService.book_reserved_seats(current_user, start_date, end_date)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('dashboard.bookings'))
        else:
            flash(message, 'error')
    
    # Get next available dates
    today = datetime.utcnow().date()
    min_date = today + timedelta(days=14)
    max_date = min_date + timedelta(days=14)
    
    return render_template('booking/reserved.html',
                         min_date=min_date,
                         max_date=max_date)

@booking_bp.route('/floater', methods=['GET', 'POST'])
@login_required
def book_floater():
    """Book floater seat"""
    if request.method == 'POST':
        booking_date_str = request.form.get('booking_date')
        
        try:
            booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date()
        except:
            flash('Invalid date format', 'error')
            return redirect(url_for('booking.book_floater'))
        
        success, message = BookingService.book_floater_seat(current_user, booking_date)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('dashboard.bookings'))
        else:
            flash(message, 'error')
            return redirect(url_for('booking.book_floater'))
    
    return render_template('booking/floater.html')

@booking_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel(booking_id):
    """Cancel a booking"""
    success, message = BookingService.cancel_booking(booking_id, current_user.id)
    
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    
    return redirect(request.referrer or url_for('dashboard.bookings'))
