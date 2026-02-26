# Testing Guide

## Types of Tests

### 1. Unit Tests

Test individual functions and components.

**Example: Test booking service**

```python
import unittest
from app import create_app, db
from app.models.employee import Employee
from app.services.booking_service import BookingService
from datetime import datetime, timedelta

class TestBookingService(unittest.TestCase):

    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_can_book_reserved_seats(self):
        """Test reserved seat booking eligibility"""
        # Create test employee
        from app.models.system import Batch, Squad
        batch = Batch(name='Batch 1')
        db.session.add(batch)
        db.session.commit()

        squad = Squad(name='Squad 1', batch_id=batch.id)
        db.session.add(squad)
        db.session.commit()

        employee = Employee(
            emp_id='TEST001',
            email='test@test.com',
            name='Test User',
            squad_id=squad.id,
            batch_id=batch.id
        )
        employee.set_password('testpass')
        db.session.add(employee)
        db.session.commit()

        # Test booking 14 days from now
        start_date = datetime.utcnow().date() + timedelta(days=14)
        end_date = start_date + timedelta(days=3)

        can_book, msg = BookingService.can_book_reserved_seats(employee, start_date, end_date)
        self.assertTrue(can_book)

    def test_cannot_book_reserved_seats_too_soon(self):
        """Test that booking reserved seats <14 days away fails"""
        from app.models.system import Batch, Squad
        batch = Batch(name='Batch 1')
        db.session.add(batch)
        db.session.commit()

        squad = Squad(name='Squad 1', batch_id=batch.id)
        db.session.add(squad)
        db.session.commit()

        employee = Employee(
            emp_id='TEST001',
            email='test@test.com',
            name='Test User',
            squad_id=squad.id,
            batch_id=batch.id
        )
        employee.set_password('testpass')
        db.session.add(employee)
        db.session.commit()

        # Try to book 10 days from now
        start_date = datetime.utcnow().date() + timedelta(days=10)
        end_date = start_date + timedelta(days=3)

        can_book, msg = BookingService.can_book_reserved_seats(employee, start_date, end_date)
        self.assertFalse(can_book)

if __name__ == '__main__':
    unittest.main()
```

### 2. Integration Tests

Test interaction between components.

```python
def test_full_booking_flow(client):
    """Test complete booking workflow"""
    # Register user
    response = client.post('/auth/register', data={
        'emp_id': 'TEST001',
        'email': 'test@test.com',
        'name': 'Test User',
        'squad_id': '1',
        'password': 'testpass123',
        'password_confirm': 'testpass123'
    })
    assert response.status_code == 302  # Redirect after registration

    # Login
    response = client.post('/auth/login', data={
        'emp_id': 'TEST001',
        'password': 'testpass123'
    })
    assert response.status_code == 302  # Redirect to dashboard

    # View dashboard
    response = client.get('/dashboard/')
    assert response.status_code == 200
    assert 'Dashboard' in response.get_data(as_text=True)
```

### 3. Functional Tests

Test user workflows and features.

## Manual Testing Checklists

### Authentication Flow

- [ ] User can register with valid data
- [ ] User cannot register with duplicate email
- [ ] User cannot register without filling required fields
- [ ] User can login with correct credentials
- [ ] User cannot login with incorrect password
- [ ] User can logout
- [ ] Login required pages redirect to login

### Dashboard Features

- [ ] Dashboard loads successfully
- [ ] Statistics display correctly
- [ ] Recent bookings show correctly
- [ ] Schedule preview is accurate
- [ ] Can navigate to all sections from dashboard

### Booking - Reserved Seats

- [ ] Can view reserved booking page
- [ ] Date validation works (14 days minimum)
- [ ] Preview updates when dates change
- [ ] Can successfully book reserved seats
- [ ] Confirmation message shows
- [ ] Booking appears in "My Bookings"

### Booking - Floater Seats

- [ ] Cannot book before 3 PM
- [ ] Can book after 3 PM
- [ ] Can only book for next day
- [ ] Availability updates in real-time
- [ ] Can successfully book floater seat
- [ ] Seats become unavailable after booking

### Schedule View

- [ ] Schedule shows correct assignment
- [ ] Days are correctly marked scheduled/off
- [ ] Legend is clear and helpful
- [ ] Information is accurate

### Booking Management

- [ ] Can view all bookings
- [ ] Can filter bookings by date
- [ ] Can cancel confirmed bookings
- [ ] Cancelled bookings are marked
- [ ] Seat becomes available after cancellation

### Responsive Design

- [ ] Works on desktop (1920x1080)
- [ ] Works on tablet (768x1024)
- [ ] Works on mobile (375x667)
- [ ] Navigation adapts to screen size
- [ ] Forms are usable on all devices

## API Testing

Using curl or Postman:

```bash
# Get availability
curl http://localhost:5000/api/availability/2026-02-26

# Get employee schedule
curl http://localhost:5000/api/schedule/1

# Check floater eligibility
curl http://localhost:5000/api/check-floater-eligibility

# Get statistics
curl http://localhost:5000/api/stats
```

## Performance Testing

### Load Test with Apache Bench

```bash
# Single page load time
ab -n 100 -c 10 http://localhost:5000/dashboard/

# API endpoint
ab -n 1000 -c 50 http://localhost:5000/api/availability/2026-02-26
```

### Expected Response Times

- Dashboard: < 500ms
- API calls: < 200ms
- Booking confirmation: < 300ms

## Security Testing

### Checklist

- [ ] No SQL injection vulnerabilities
- [ ] No XSS vulnerabilities
- [ ] CSRF protection enabled
- [ ] Password hashing is secure
- [ ] Session management is secure
- [ ] Invalid input is rejected
- [ ] Authentication is required for protected routes
- [ ] Users can only access their own data

### Test Cases

```python
def test_sql_injection_protection(client):
    """Test that SQL injection is prevented"""
    response = client.post('/auth/login', data={
        'emp_id': "' OR '1'='1",
        'password': "' OR '1'='1"
    })
    assert response.status_code == 200  # Not logged in
    assert 'Invalid' in response.get_data(as_text=True)

def test_xss_protection(client):
    """Test that XSS is prevented"""
    client.post('/auth/register', data={
        'emp_id': '<script>alert("xss")</script>',
        'email': 'test@test.com',
        'name': 'Test',
        'squad_id': '1',
        'password': 'test123',
        'password_confirm': 'test123'
    })
    # Should not execute script
```

## Browser Compatibility

Test on:

- [ ] Chrome 100+
- [ ] Firefox 100+
- [ ] Safari 15+
- [ ] Edge 100+

## Accessibility Testing

- [ ] Keyboard navigation works
- [ ] Color contrast is sufficient
- [ ] Form labels are present
- [ ] Alt text for images
- [ ] Error messages are clear

## Deployment Testing

Before pushing to production:

1. [ ] All tests pass locally
2. [ ] No console errors
3. [ ] No broken links
4. [ ] All features work on production database
5. [ ] Performance acceptable
6. [ ] Logs are clean

## Test Automation

Run tests before committing:

```bash
pytest tests/
# or
python -m unittest discover tests/
```

---

Last Updated: February 2026
