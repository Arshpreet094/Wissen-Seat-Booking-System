#!/usr/bin/env python
"""Application entry point"""
import os
from dotenv import load_dotenv
from app import create_app, db
from app.models.employee import Employee
from app.models.booking import Booking
from app.models.system import Batch, Squad

# Load environment variables
load_dotenv()

# Create Flask app
app = create_app(os.environ.get('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    """Create shell context"""
    return {
        'db': db,
        'Employee': Employee,
        'Booking': Booking,
        'Batch': Batch,
        'Squad': Squad,
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
