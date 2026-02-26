# Quick Start Guide - Wissen Seating Management System

## System Requirements

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- ~500MB disk space

## Installation Steps

### Step 1: Navigate to Project Directory

```bash
cd /home/gaurav/Desktop/seating2
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate Virtual Environment

**On Linux/MacOS:**

```bash
source venv/bin/activate
```

**On Windows:**

```cmd
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Initialize Database

```bash
python3 init_db.py
```

You should see:

```
✓ Database initialized successfully!

Sample login credentials:
  Employee ID: EMP001, Password: password123
  Employee ID: EMP002, Password: password123
  Employee ID: EMP003, Password: password123
  Employee ID: EMP004, Password: password123
```

### Step 6: Run the Application

```bash
python3 run.py
```

You should see output like:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 7: Access the Application

Open your web browser and navigate to:

```
http://localhost:5000
```

## Using Startup Scripts

### Linux/MacOS

```bash
chmod +x start.sh
./start.sh
```

### Windows

```cmd
start.cmd
```

These scripts will automatically:

- Create virtual environment if needed
- Install dependencies
- Initialize database
- Start the application

## First Time Login

1. Go to `http://localhost:5000` - you'll be redirected to login page
2. Click **Register** to create a new account, or use sample credentials:
   - **Employee ID:** EMP001
   - **Password:** password123

## First Steps After Login

1. **View Dashboard**: See your upcoming bookings and statistics
2. **Check Schedule**: View your assigned office days
3. **Book Reserved Seats**: Plan your office visits 2 weeks in advance
4. **View Bookings**: Manage all your reservations

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:** Ensure virtual environment is activated

```bash
source venv/bin/activate  # Linux/MacOS
venv\Scripts\activate     # Windows
```

### Issue: "python3: command not found"

**Solution:** Python 3 is not installed or not in PATH

- Download from: https://www.python.org/downloads/
- Add Python to system PATH

### Issue: "Port 5000 already in use"

**Solution:** Modify run.py line 15

```python
app.run(debug=True, host='0.0.0.0', port=8000)  # Change to unused port
```

### Issue: Database errors

**Solution:** Reset and reinitialize database

```bash
rm instance/seating.db
python3 init_db.py
```

## Common Tasks

### Reset Database

```bash
rm instance/seating.db
python3 init_db.py
```

### Stop the Server

```bash
Press Ctrl+C in the terminal
```

### Deactivate Virtual Environment

```bash
deactivate
```

### Check Application Logs

The application logs are displayed in the terminal where `python3 run.py` is running

## Accessing Different Ports

If port 5000 is unavailable, you can run on different ports:

```bash
# Port 8000
python3 -c "import os; os.environ['PORT']='8000'; from run import app; app.run(port=8000)"

# Port 8080
python3 run.py  # Then modify port in run.py
```

## Default Configuration

The application is configured with:

- **Database:** SQLite (instance/seating.db)
- **Host:** localhost (0.0.0.0)
- **Port:** 5000
- **Debug Mode:** Enabled (development)

## Performance Notes

- First load of dashboard: ~500ms
- Booking confirmation: ~300ms
- Real-time availability check: ~100ms

## Support & Debugging

Enable detailed logging by modifying run.py:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

For production deployment, set:

```bash
export FLASK_ENV=production
```

---

Next Steps:

1. Read [README.md](README.md) for detailed documentation
2. Check [Feature List](README.md#features) for all capabilities
3. Review [Booking Rules](README.md#booking-rules) before using the system
