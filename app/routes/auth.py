from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from app import db
from app.models.employee import Employee
from app.models.system import Batch, Squad

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        emp_id = request.form.get('emp_id')
        password = request.form.get('password')
        
        employee = Employee.query.filter_by(emp_id=emp_id).first()
        
        if employee and employee.check_password(password):
            login_user(employee, remember=request.form.get('remember'))
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid employee ID or password', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register page - simplified for demo"""
    if request.method == 'POST':
        emp_id = request.form.get('emp_id')
        email = request.form.get('email')
        name = request.form.get('name')
        squad_id = request.form.get('squad_id')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        
        # Validation
        if not emp_id or not email or not name or not password:
            flash('All fields are required', 'error')
            return redirect(url_for('auth.register'))
        
        if password != password_confirm:
            flash('Passwords do not match', 'error')
            return redirect(url_for('auth.register'))
        
        # Check if employee already exists
        if Employee.query.filter_by(emp_id=emp_id).first():
            flash('Employee ID already exists', 'error')
            return redirect(url_for('auth.register'))
        
        # Get squad
        squad = Squad.query.get(squad_id)
        if not squad:
            flash('Invalid squad', 'error')
            return redirect(url_for('auth.register'))
        
        # Create employee
        try:
            employee = Employee(
                emp_id=emp_id,
                email=email,
                name=name,
                squad_id=squad.id,
                batch_id=squad.batch_id
            )
            employee.set_password(password)
            db.session.add(employee)
            db.session.commit()
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
    
    squads = Squad.query.all()
    return render_template('auth/register.html', squads=squads)

@auth_bp.route('/logout')
def logout():
    """Logout"""
    logout_user()
    flash('You have been logged out', 'success')
    return redirect(url_for('auth.login'))
