from flask import Flask, render_template, request, redirect, url_for, flash
import click
from flask_login import login_user, logout_user, login_required, current_user
from config import Config
from extensions import db, migrate, login_manager


def create_app():
    app = Flask(__name__)
    
    app.config.from_object(Config)
    
    #set dtbse and login ext.
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    login_manager.login_view = 'login'
    
    from models import User, Attendant, Reservation, ParkingActivity
    
    #flask display login page
    
    @app.route('/login',  methods=['GET', 'POST'])
    def login():
        
        if request.method == 'POST':
            email = request.form.get('email').strip().lower()
            password = request.form.get('password')
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                login_user(user)
                
                if user.role == 'customer':
                    return redirect(url_for('customer_dashboard'))
                
                elif user.role == 'attendant':
                    return redirect(url_for('attendant_dashboard'))
                
                elif user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
            
            flash('Invalid email or password.')
            return redirect(url_for('login'))
        
        return render_template('login.html')
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        
        if request.method == 'POST':
            
            first_name = request.form.get('first_name').strip()
            last_name = request.form.get('last_name').strip()
            email = request.form.get('email').strip().lower()
            phone_number = request.form.get('phone_number').strip()
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if password != confirm_password:
                flash('Passwords do not match.')
                return redirect(url_for('register'))
            
            existing_user = User.query.filter_by(email=email).first()
            
            if existing_user:
                flash('An account with this email already exists.')
                return redirect(url_for('register'))
            
            new_user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone_number or None,
                role='customer'
                )
            
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('Account created successfully! Please log in.')
            return redirect(url_for('login'))

        
        return render_template('register.html')
    
    @app.route('/customer/dashboard')
    @login_required
    def customer_dashboard():
        
        if current_user.role != 'customer':
            return 'Access denied', 403
        
        return render_template('customer_dashboard.html')
    
    @app.route('/attendant/dashboard')
    @login_required
    def attendant_dashboard():
        
        if current_user.role != 'attendant':
            return 'Access denied', 403
        
        return render_template('attendant_dashboard.html')
    
    
    @app.route('/attendant/checkin', methods=['GET', 'POST'])
    @login_required
    def attendant_checkin():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        reservation = None

        if request.method == 'POST':

            ticket_reference = request.form.get('ticket_reference').strip()

            reservation = Reservation.query.filter_by(
                ticket_reference=ticket_reference
            ).first()

            if not reservation:
                flash('No reservation found with that ticket reference.')

            elif reservation.reservation_status != 'Confirmed':
                flash('This reservation is not confirmed and cannot be checked in.')

            elif not any(payment.payment_status == 'Successful' for payment in reservation.payments):
                flash('This reservation does not have a successful payment.')
                reservation = None

        return render_template(
            'attendant_checkin.html',
            reservation=reservation
            )
        
    @app.route('/attendant/reservation')
    @login_required
    def attendant_reservation():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        return render_template('attendant_reservation.html')
    
    @app.route('/admin/dashboard')
    @login_required
    def admin_dashboard():
        
        if current_user.role != 'admin':
            return 'Access denied', 403
        
        return render_template('admin_dashboard.html')
    
    @app.route('/admin/attendants/create', methods=['GET', 'POST'])
    @login_required
    def create_attendant():
        if current_user.role != 'admin':
            return 'Access denied', 403
        
        if request.method == 'POST':
            first_name = request.form.get('first_name').strip()
            last_name = request.form.get('last_name').strip()
            email = request.form.get('email').strip().lower()
            phone_number = request.form.get('phone_number').strip()
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if password != confirm_password:
                flash('Passwords do not match.')
                return redirect(url_for('create_attendant'))
            
            existing_user = User.query.filter_by(email=email).first()
            
            if existing_user:
                flash('An account with this email already exists.')
                return redirect(url_for('create_attendant'))
            
            new_user = User(
                first_name = first_name,
                last_name = last_name,
                email = email,
                phone_number = phone_number or None,
                role='attendant'
            )
            
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.flush()
            
            new_attendant = Attendant(user_id=new_user.id)
            
            db.session.add(new_attendant)
            db.session.commit()
            
            flash('Attendant account created successfully!')
            return redirect(url_for('create_attendant'))
        
        return render_template('create_attendant.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        
        logout_user()
        flash('You have been logged out successfully.')
        return redirect(url_for('login'))
    
    #load loggedin user
    
    
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
    
    register_commands(app)
    
    return app

def register_commands(app):
    @app.cli.command('create-admin')
    def create_admin():
        
        from models import User
        from extensions import db
        
        email = click.prompt('Admin email').strip().lower()
        first_name = click.prompt('First name')
        last_name = click.prompt('Last name')
        phone_number = click.prompt('Phone number', default='', show_default=False)
        password = click.prompt('Admin password', hide_input=True, confirmation_prompt=True)
        
        if not password.strip():
            click.echo('Password cannot be empty')
            return
        
        existing_user = User.query.filter_by(email=email).first()
        
        if existing_user:
            click.echo('A user with this email already exists.')
            return
        
        admin = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number or None,
            role='admin'
        )
        
        admin.set_password(password)
        
        db.session.add(admin)
        db.session.commit()
        
        click.echo('Admin account created successfully!')
          

app = create_app()


if __name__ == '__main__':
    app.run(debug=True)