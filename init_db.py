#!/usr/bin/env python
"""Initialize database with sample data"""
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from app import create_app, db
from app.models.employee import Employee
from app.models.system import Batch, Squad, initialize_system
from app.models.schedule import initialize_schedules
from app.services.booking_service import BookingService

load_dotenv()

def init_db():
    """Initialize database"""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Initialize batches and squads
        initialize_system()
        initialize_schedules()
        
        # Create sample employees
        sample_employees = [
            {
                'emp_id': 'EMP001',
                'email': 'john.doe@wissen.com',
                'name': 'John Doe',
                'squad_id': 1,
                'batch_id': 1,
                'password': 'password123'
            },
            {
                'emp_id': 'EMP002',
                'email': 'jane.smith@wissen.com',
                'name': 'Jane Smith',
                'squad_id': 2,
                'batch_id': 1,
                'password': 'password123'
            },
            {
                'emp_id': 'EMP003',
                'email': 'mike.johnson@wissen.com',
                'name': 'Mike Johnson',
                'squad_id': 6,
                'batch_id': 2,
                'password': 'password123'
            },
            {
                'emp_id': 'EMP004',
                'email': 'sarah.williams@wissen.com',
                'name': 'Sarah Williams',
                'squad_id': 7,
                'batch_id': 2,
                'password': 'password123'
            },
        ]
        
        for emp_data in sample_employees:
            if not Employee.query.filter_by(emp_id=emp_data['emp_id']).first():
                employee = Employee(
                    emp_id=emp_data['emp_id'],
                    email=emp_data['email'],
                    name=emp_data['name'],
                    squad_id=emp_data['squad_id'],
                    batch_id=emp_data['batch_id']
                )
                employee.set_password(emp_data['password'])
                db.session.add(employee)
        
        db.session.commit()
        
        # Initialize seats for next 30 days
        start_date = datetime.utcnow().date()
        for i in range(30):
            date = start_date + timedelta(days=i)
            BookingService.initialize_seats_for_date(date)
        
        print("✓ Database initialized successfully!")
        print("\nSample login credentials:")
        for emp in sample_employees:
            print(f"  Employee ID: {emp['emp_id']}, Password: {emp['password']}")

if __name__ == '__main__':
    init_db()
