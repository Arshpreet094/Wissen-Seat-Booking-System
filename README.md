# Wissen Seating Management System

A full-stack web application for managing office seating arrangements across multiple teams and batches.

## Features

✨ **Core Features:**

- Employee authentication and profile management
- Two-week batch scheduling system
- Reserved seat booking (2 weeks in advance, mandatory full period)
- Floater seat booking (1 day in advance, after 3:00 PM)
- Real-time seat availability tracking
- Automatic conversion of vacant reserved seats to floater seats
- Booking cancellation and management
- Responsive, modern UI with real-time updates

📊 **System Specifications:**

- 50 total seats per day: 40 reserved + 10 floater
- 80 total employees across 10 squads
- 2 batches with alternating schedules
- Two-week booking cycle

## Project Structure

```
seating2/
├── app/
│   ├── models/
│   │   ├── employee.py         # Employee model
│   │   ├── booking.py          # Booking models (Booking, ReservedSeat, FloaterSeat)
│   │   ├── schedule.py         # Schedule management
│   │   └── system.py           # Batch and Squad models
│   ├── routes/
│   │   ├── auth.py             # Authentication routes
│   │   ├── dashboard.py        # Dashboard routes
│   │   ├── booking.py          # Booking routes
│   │   └── api.py              # API endpoints
│   ├── services/
│   │   └── booking_service.py  # Booking business logic
│   ├── templates/
│   │   ├── base.html           # Base template
│   │   ├── auth/               # Auth templates
│   │   ├── dashboard/          # Dashboard templates
│   │   └── booking/            # Booking templates
│   ├── static/
│   │   ├── css/style.css       # Main stylesheet
│   │   └── js/main.js          # Main JavaScript
│   └── __init__.py             # Flask app factory
├── config.py                   # Application configuration
├── run.py                      # Application entry point
├── init_db.py                  # Database initialization
├── requirements.txt            # Python dependencies
└── .env                        # Environment variables
```

## Installation

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Setup Instructions

1. **Clone/Navigate to project directory:**

   ```bash
   cd /home/gaurav/Desktop/seating2
   ```

2. **Create virtual environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database:**

   ```bash
   python init_db.py
   ```

5. **Run the application:**

   ```bash
   python run.py
   ```

6. **Access the application:**
   Open your browser and go to: `http://localhost:5000`

## Sample Login Credentials

After running `init_db.py`, you can use these credentials to login:

| Employee ID | Password    | Squad   | Batch   |
| ----------- | ----------- | ------- | ------- |
| EMP001      | password123 | Squad 1 | Batch 1 |
| EMP002      | password123 | Squad 2 | Batch 1 |
| EMP003      | password123 | Squad 6 | Batch 2 |
| EMP004      | password123 | Squad 7 | Batch 2 |

## Usage Guide

### For Employee Users

#### Viewing Schedule

1. Go to **Dashboard** → **Schedule**
2. View your assigned office days for the next 2 weeks
3. Days marked with ✓ are scheduled, days with ✗ are off

#### Booking Reserved Seats

1. Click **Book** → **Reserved Seats**
2. Select start date (minimum 2 weeks in advance)
3. Select end date
4. Review preview and confirm booking
5. Seats are automatically assigned from available reserved seats

#### Booking Floater Seat

1. Click **Book** → **Floater Seat**
2. Booking available after 3:00 PM each day
3. Can only book for the next day
4. Available if floater seats are not fully booked

#### Managing Bookings

1. Go to **My Bookings** to view all bookings
2. Filter by date range if needed
3. Cancel confirmed bookings if needed

### Schedule Information

**Batch 1 Schedule (2-Week Cycle):**

- Week 1: Monday, Tuesday, Wednesday
- Week 2: Thursday, Friday

**Batch 2 Schedule (2-Week Cycle):**

- Week 1: Thursday, Friday
- Week 2: Monday, Tuesday, Wednesday

## Booking Rules

### Reserved Seats

- ✅ Must be booked 2 weeks in advance
- ✅ Mandatory booking for full 2-week period
- ✅ Only for scheduled days
- ✅ 40 seats available per day
- ❌ Cannot be booked for single days

### Floater Seats

- ✅ Can be booked after 3:00 PM
- ✅ Only for next day (1 day in advance)
- ✅ Available even on off-schedule days
- ✅ Up to 10 seats available per day
- ✅ Includes vacant reserved seats

## API Endpoints

### Authentication

- `POST /auth/login` - Login
- `POST /auth/register` - Register
- `GET /auth/logout` - Logout

### Dashboard

- `GET /dashboard/` - Main dashboard
- `GET /dashboard/schedule` - View schedule
- `GET /dashboard/bookings` - View bookings

### Booking

- `GET/POST /booking/reserved` - Book reserved seats
- `GET/POST /booking/floater` - Book floater seat
- `POST /booking/cancel/<id>` - Cancel booking

### API

- `GET /api/availability/<date>` - Get seat availability
- `GET /api/schedule/<emp_id>` - Get employee schedule
- `GET /api/bookings/<emp_id>` - Get employee bookings
- `GET /api/check-floater-eligibility` - Check if can book floater
- `GET /api/stats` - Get booking statistics

## Database Schema

### Employees

- emp_id (unique)
- email (unique)
- name
- squad_id (FK)
- batch_id (FK)
- password_hash
- created_at, updated_at

### Bookings

- employee_id (FK)
- booking_date
- seat_type (reserved/floater)
- seat_number
- status (confirmed/cancelled/pending/no_show)
- created_at, updated_at

### Reserved Seats

- seat_number (1-40)
- booking_date
- employee_id (FK, nullable)
- is_available

### Floater Seats

- seat_number (41-50 + vacant reserved)
- booking_date
- employee_id (FK, nullable)
- is_available
- is_vacant_reserved

### Schedules

- batch_id (FK)
- week_number (1 or 2)
- day_of_week (0-6)

## Key Features Implementation

### Real-Time Seat Availability

- Seats are initialized daily for future dates
- API endpoints provide live seat counts
- UI updates availability dynamically

### Automatic Floater Conversion

- Vacant reserved seats are automatically converted to floater seats
- Available for off-schedule employees
- Happens automatically before floater booking time

### Double Booking Prevention

- Unique constraint on (employee_id, booking_date)
- Validation checks ensure seats are not double-booked
- Status tracking prevents accidental rebooking

### Schedule Management

- 2-week rotating schedule stored in database
- Automatic week calculation based on date
- Can be modified for different scheduling patterns

## Troubleshooting

### Port Already in Use

If port 5000 is already in use, modify `run.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)  # Change port
```

### Database Errors

Reset database and reinitialize:

```bash
rm instance/seating.db  # or delete the .db file
python init_db.py
```

### Module Not Found

Ensure you've activated the virtual environment:

```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Performance Notes

- Seats are pre-initialized for 30 days
- Real-time availability checks via API
- Database queries are optimized with indexes
- Response times typically < 200ms

## Future Enhancements

- [ ] Admin dashboard for seat management
- [ ] Email notifications for bookings
- [ ] SMS reminders before scheduled days
- [ ] Seat preferences and favorites
- [ ] Team-based booking
- [ ] Reporting and analytics
- [ ] Mobile app
- [ ] Integration with calendar systems

## Technical Stack

- **Backend:** Python Flask
- **Database:** SQLite (SQLAlchemy ORM)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Authentication:** Flask-Login with password hashing
- **Styling:** Custom CSS with modern design patterns

## License

Internal project for Wissen Tech Company

## Support

For issues or questions, please contact the development team.

---

**Version:** 1.0.0  
**Last Updated:** February 2026  
**Status:** Production Ready
#   W i s s e n - S e a t - B o o k i n g - S y s t e m  
 #   W i s s e n - S e a t - B o o k i n g - S y s t e m  
 