from app import db
from datetime import datetime, timedelta
from enum import Enum

class DayOfWeek(Enum):
    """Days of week"""
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6

class Schedule(db.Model):
    """Schedule model - defines which batches work on which days"""
    __tablename__ = 'schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'), nullable=False)
    week_number = db.Column(db.Integer, nullable=False)  # 1 or 2 of the cycle
    day_of_week = db.Column(db.Integer, nullable=False)  # 0-6 (Monday-Sunday)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    batch = db.relationship('Batch', backref='schedules')
    
    __table_args__ = (db.UniqueConstraint('batch_id', 'week_number', 'day_of_week', name='uq_batch_week_day'),)
    
    def __repr__(self):
        return f'<Schedule Batch:{self.batch_id} Week:{self.week_number} Day:{self.day_of_week}>'

def initialize_schedules():
    """Initialize schedules for the 2-week cycle"""
    # Check if already initialized
    if Schedule.query.first() is not None:
        return
    
    # Batch 1 Schedule
    # Week 1: Monday(0), Tuesday(1), Wednesday(2)
    for day in [0, 1, 2]:
        schedule = Schedule(batch_id=1, week_number=1, day_of_week=day)
        db.session.add(schedule)
    
    # Week 2: Thursday(3), Friday(4)
    for day in [3, 4]:
        schedule = Schedule(batch_id=1, week_number=2, day_of_week=day)
        db.session.add(schedule)
    
    # Batch 2 Schedule
    # Week 1: Thursday(3), Friday(4)
    for day in [3, 4]:
        schedule = Schedule(batch_id=2, week_number=1, day_of_week=day)
        db.session.add(schedule)
    
    # Week 2: Monday(0), Tuesday(1), Wednesday(2)
    for day in [0, 1, 2]:
        schedule = Schedule(batch_id=2, week_number=2, day_of_week=day)
        db.session.add(schedule)
    
    db.session.commit()

def is_batch_scheduled(batch_id, date):
    """Check if a batch is scheduled for a given date"""
    day_of_week = date.weekday()
    
    # Get which week of the cycle we're in (simplified: assume week starts on Monday)
    # This is a simplified approach - in production, you'd track the actual cycle start date
    year_start = datetime(date.year, 1, 1).date()
    week_of_year = (date - year_start).days // 7
    cycle_week = ((week_of_year) % 2) + 1  # Alternates between 1 and 2
    
    schedule = Schedule.query.filter_by(
        batch_id=batch_id,
        week_number=cycle_week,
        day_of_week=day_of_week
    ).first()
    
    return schedule is not None

def get_scheduled_batches(date):
    """Get all batches scheduled for a given date"""
    scheduled_batches = []
    for batch_id in [1, 2]:
        if is_batch_scheduled(batch_id, date):
            scheduled_batches.append(batch_id)
    return scheduled_batches
