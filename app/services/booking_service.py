from datetime import datetime, timedelta
from flask import current_app
from app import db
from app.models.booking import Booking, ReservedSeat, FloaterSeat, BookingStatus
from app.models.schedule import is_batch_scheduled, get_scheduled_batches
from app.models.employee import Employee

class BookingService:
    """Service for handling booking logic"""
    
    @staticmethod
    def can_book_reserved_seats(employee, start_date, end_date):
        """Check if employee can book reserved seats"""
        # Must be scheduled for that period
        for date in BookingService.get_date_range(start_date, end_date):
            if not is_batch_scheduled(employee.batch_id, date):
                return False, "Not scheduled for all days in the booking period"
        
        # Check if seats are available
        for date in BookingService.get_date_range(start_date, end_date):
            existing = Booking.query.filter_by(
                employee_id=employee.id,
                booking_date=date
            ).first()
            if existing:
                return False, f"Already booked for {date}"
        
        return True, "Can book reserved seats"
    
    @staticmethod
    def can_book_floater_seat(employee, booking_date):
        """Check if employee can book floater seat"""
        now = datetime.utcnow()
        
        # Must be after 3 PM
        if now.hour < current_app.config['FLOATER_BOOKING_HOUR']:
            return False, f"Floater seats can only be booked after {current_app.config['FLOATER_BOOKING_HOUR']}:00 PM"
        
        # Must be for tomorrow (1 day in advance)
        earliest_booking = now + timedelta(days=1)
        earliest_booking = earliest_booking.replace(hour=0, minute=0, second=0, microsecond=0)
        
        latest_booking = earliest_booking + timedelta(days=1)
        
        if booking_date < earliest_booking.date() or booking_date >= latest_booking.date():
            return False, "Floater seats can only be booked for the next day"
        
        # Check if already booked
        existing = Booking.query.filter_by(
            employee_id=employee.id,
            booking_date=booking_date
        ).first()
        if existing:
            return False, f"Already booked for {booking_date}"
        
        return True, "Can book floater seat"
    
    @staticmethod
    def book_reserved_seats(employee, start_date, end_date):
        """Book reserved seats for an employee"""
        can_book, message = BookingService.can_book_reserved_seats(employee, start_date, end_date)
        if not can_book:
            return False, message
        
        bookings = []
        for date in BookingService.get_date_range(start_date, end_date):
            # Find available reserved seat
            seat = ReservedSeat.query.filter_by(
                booking_date=date,
                is_available=True
            ).first()
            
            if not seat:
                # Rollback and return error
                db.session.rollback()
                return False, f"No available reserved seats for {date}"
            
            # Create booking
            booking = Booking(
                employee_id=employee.id,
                booking_date=date,
                seat_type='reserved',
                status=BookingStatus.CONFIRMED.value,
                seat_number=seat.seat_number
            )
            seat.employee_id = employee.id
            seat.is_available = False
            
            db.session.add(booking)
            bookings.append(booking)
        
        try:
            db.session.commit()
            return True, f"Successfully booked reserved seats for {len(bookings)} days"
        except Exception as e:
            db.session.rollback()
            return False, f"Booking failed: {str(e)}"
    
    @staticmethod
    def book_floater_seat(employee, booking_date):
        """Book a floater seat for an employee"""
        can_book, message = BookingService.can_book_floater_seat(employee, booking_date)
        if not can_book:
            return False, message
        
        # Find available floater seat
        seat = FloaterSeat.query.filter_by(
            booking_date=booking_date,
            is_available=True
        ).first()
        
        if not seat:
            return False, "No available floater seats for this date"
        
        try:
            booking = Booking(
                employee_id=employee.id,
                booking_date=booking_date,
                seat_type='floater',
                status=BookingStatus.CONFIRMED.value,
                seat_number=seat.seat_number
            )
            seat.employee_id = employee.id
            seat.is_available = False
            
            db.session.add(booking)
            db.session.commit()
            return True, f"Successfully booked floater seat {seat.seat_number} for {booking_date}"
        except Exception as e:
            db.session.rollback()
            return False, f"Booking failed: {str(e)}"
    
    @staticmethod
    def cancel_booking(booking_id, employee_id):
        """Cancel a booking"""
        booking = Booking.query.filter_by(id=booking_id, employee_id=employee_id).first()
        if not booking:
            return False, "Booking not found"
        
        try:
            # Return seat to available
            if booking.seat_type == 'reserved':
                seat = ReservedSeat.query.filter_by(
                    seat_number=booking.seat_number,
                    booking_date=booking.booking_date
                ).first()
            else:
                seat = FloaterSeat.query.filter_by(
                    seat_number=booking.seat_number,
                    booking_date=booking.booking_date
                ).first()
            
            if seat:
                seat.employee_id = None
                seat.is_available = True
            
            booking.status = BookingStatus.CANCELLED.value
            db.session.commit()
            return True, "Booking cancelled successfully"
        except Exception as e:
            db.session.rollback()
            return False, f"Cancellation failed: {str(e)}"
    
    @staticmethod
    def get_employee_bookings(employee_id, start_date=None, end_date=None):
        """Get all bookings for an employee"""
        query = Booking.query.filter_by(employee_id=employee_id)
        
        if start_date:
            query = query.filter(Booking.booking_date >= start_date)
        if end_date:
            query = query.filter(Booking.booking_date <= end_date)
        
        return query.order_by(Booking.booking_date).all()
    
    @staticmethod
    def get_date_range(start_date, end_date):
        """Get all dates between start and end (inclusive)"""
        dates = []
        current = start_date
        while current <= end_date:
            dates.append(current)
            current += timedelta(days=1)
        return dates
    
    @staticmethod
    def initialize_seats_for_date(date):
        """Initialize seats for a specific date"""
        # Check if already initialized
        if ReservedSeat.query.filter_by(booking_date=date).first():
            return
        
        # Get scheduled batches for this date
        scheduled_batches = get_scheduled_batches(date)
        
        # Create reserved seats (1-40 for each scheduled batch)
        reserved_count = 40
        for i in range(1, reserved_count + 1):
            seat = ReservedSeat(
                seat_number=i,
                booking_date=date,
                is_available=True
            )
            db.session.add(seat)
        
        # Create floater seats (41-50)
        floater_count = 10
        for i in range(41, 41 + floater_count):
            seat = FloaterSeat(
                seat_number=i,
                booking_date=date,
                is_available=True
            )
            db.session.add(seat)
        
        db.session.commit()
    
    @staticmethod
    def convert_vacant_reserved_to_floater(date):
        """Convert vacant reserved seats to floater seats"""
        vacant_reserved = ReservedSeat.query.filter_by(
            booking_date=date,
            is_available=True
        ).all()
        
        for reserved_seat in vacant_reserved:
            # Check if floater seat with same number exists
            floater = FloaterSeat.query.filter_by(
                seat_number=reserved_seat.seat_number,
                booking_date=date
            ).first()
            
            if not floater:
                # Create floater seat from vacant reserved
                floater = FloaterSeat(
                    seat_number=reserved_seat.seat_number,
                    booking_date=date,
                    is_available=True,
                    is_vacant_reserved=True
                )
                db.session.add(floater)
        
        db.session.commit()
    
    @staticmethod
    def get_available_seats(date):
        """Get available seats for a date"""
        reserved_available = ReservedSeat.query.filter_by(
            booking_date=date,
            is_available=True
        ).count()
        
        floater_available = FloaterSeat.query.filter_by(
            booking_date=date,
            is_available=True
        ).count()
        
        return {
            'reserved': reserved_available,
            'floater': floater_available,
            'total': reserved_available + floater_available
        }
