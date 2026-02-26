from app import db
from datetime import datetime
from enum import Enum

class BookingStatus(Enum):
    """Booking status"""
    PENDING = 'pending'
    CONFIRMED = 'confirmed'
    CANCELLED = 'cancelled'
    NO_SHOW = 'no_show'

class SeatType(Enum):
    """Seat type"""
    RESERVED = 'reserved'
    FLOATER = 'floater'

class Booking(db.Model):
    """Main booking model"""
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False, index=True)
    booking_date = db.Column(db.Date, nullable=False, index=True)
    seat_type = db.Column(db.String(20), nullable=False)  # reserved, floater
    status = db.Column(db.String(20), default=BookingStatus.CONFIRMED.value)
    seat_number = db.Column(db.Integer)
    comments = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employee = db.relationship('Employee', backref='bookings')
    
    __table_args__ = (db.UniqueConstraint('employee_id', 'booking_date', name='uq_employee_date'),)
    
    def __repr__(self):
        return f'<Booking {self.employee_id} {self.booking_date} {self.seat_type}>'

class ReservedSeat(db.Model):
    """Reserved seats - for scheduled employees"""
    __tablename__ = 'reserved_seats'
    
    id = db.Column(db.Integer, primary_key=True)
    seat_number = db.Column(db.Integer, nullable=False)  # 1-40
    booking_date = db.Column(db.Date, nullable=False, index=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('seat_number', 'booking_date', name='uq_reserved_seat_date'),)
    
    def __repr__(self):
        return f'<ReservedSeat {self.seat_number} {self.booking_date}>'

class FloaterSeat(db.Model):
    """Floater seats - for non-scheduled employees"""
    __tablename__ = 'floater_seats'
    
    id = db.Column(db.Integer, primary_key=True)
    seat_number = db.Column(db.Integer, nullable=False)  # 41-50 by default, or from vacant reserved
    booking_date = db.Column(db.Date, nullable=False, index=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    is_available = db.Column(db.Boolean, default=True)
    is_vacant_reserved = db.Column(db.Boolean, default=False)  # Was this from a vacant reserved seat?
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('seat_number', 'booking_date', name='uq_floater_seat_date'),)
    
    def __repr__(self):
        return f'<FloaterSeat {self.seat_number} {self.booking_date}>'
