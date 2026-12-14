from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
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
    
    from models import (
    User, Attendant, Reservation, ParkingActivity,
    Garage, GarageFloor, ParkingSpot, Payment, Refund
    )
    
    #flask display login page
    
    @app.route('/login',  methods=['GET', 'POST'])
    def login():
        
        if request.method == 'POST':
            email = request.form.get('email').strip().lower()
            password = request.form.get('password')
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.is_active and user.check_password(password):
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
    
    @app.route('/customer/booking')
    @login_required
    def customer_booking():

        if current_user.role != 'customer':
            return 'Access denied', 403

        garages = Garage.query.order_by(Garage.garage_name).all()

        return render_template(
            'customer_booking.html',
            garages=garages
        )
        
    @app.route('/customer/booking/floors/<int:garage_id>')
    @login_required
    def get_customer_garage_floors(garage_id):

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied'}), 403

        garage = db.session.get(Garage, garage_id)

        if not garage:
            return jsonify({'error': 'Garage not found'}), 404

        floors = GarageFloor.query.filter_by(
            garage_id=garage_id
        ).order_by(GarageFloor.floor_number).all()

        return jsonify([
            {
                'floor_id': floor.floor_id,
                'floor_name': floor.floor_name
            }
            for floor in floors
        ])
    
    
    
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
    
    @app.route('/admin/garages', methods=['GET', 'POST'])
    @login_required
    def admin_garages():
        
        if current_user.role != 'admin':
            return 'Access denied', 403
        
        if request.method == 'POST':
            garage_name = request.form.get('garage_name', '').strip()
            
            if not garage_name:
                flash('Please enter a garage name.')
                return redirect(url_for('admin_garages'))
            
            floor_count = request.form.get('garage_level', '').strip()
            
            if not floor_count.isdigit() or int(floor_count) < 1:
                flash('Please enter a valid number of floors.')
                return redirect(url_for('admin_garages'))

            floor_names = request.form.getlist('floor_names[]')
            floor_spots = request.form.getlist('floor_spots[]')
            
            if len(floor_names) != int(floor_count) or len(floor_spots) != int(floor_count):
                flash('Please provide details for every floor.')
                return redirect(url_for('admin_garages'))
            
            if any(not name.strip() for name in floor_names):
                flash('Please enter a name for every floor.')
                return redirect(url_for('admin_garages'))
            
            if any(not spots.isdigit() or int(spots) < 1 for spots in floor_spots):
                flash('Please enter a valid number of parking spots for every floor.')
                return redirect(url_for('admin_garages'))
            
            total_spots = sum(int(spots) for spots in floor_spots)
            
            new_garage = Garage(
                garage_name=garage_name,
                garage_level=int(floor_count),
                number_of_parking_spots=total_spots
            )
            
            db.session.add(new_garage)
            db.session.flush()
            
            for index in range(int(floor_count)):
                new_floor = GarageFloor(
                    garage_id=new_garage.id,
                    floor_number=index + 1,
                    floor_name=floor_names[index].strip()
                )

                db.session.add(new_floor)
                db.session.flush()
                
                for spot_number in range(1, int(floor_spots[index]) + 1):
                    new_spot = ParkingSpot(
                        floor_id=new_floor.floor_id,
                        spot_number=f'{spot_number:03d}',
                        vehicle_type='Regular Cars',
                        status='Available'
                    )

                    db.session.add(new_spot)
                    
            db.session.commit()

            flash('Garage created successfully!')
            return redirect(url_for('admin_garages'))
            
        
        garages = Garage.query.all()
        
        return render_template('admin_garages.html', garages=garages)
    
  
    @app.route('/admin/parking-spots')
    @login_required
    def admin_parking_spots():

        if current_user.role != 'admin':
            return 'Access denied', 403

        garages = Garage.query.all()

        return render_template(
            'admin_parking_spots.html',
            garages=garages
        )
        
    @app.route('/admin/parking-spots/<int:floor_id>')
    @login_required
    def get_parking_spots(floor_id):

        if current_user.role != 'admin':
            return jsonify({'error': 'Access denied'}), 403
        
        floor = db.session.get(GarageFloor, floor_id)

        if not floor:
            return jsonify({'error': 'Floor not found'}), 404

        spots = ParkingSpot.query.filter_by(floor_id=floor_id).order_by(ParkingSpot.spot_number).all()

        return jsonify([
            {
                'id': spot.id,
                'spot_number': spot.spot_number,
                'vehicle_type': spot.vehicle_type,
                'status': spot.status
            }
            for spot in spots
        ])
  
    @app.route('/admin/parking-spots/save', methods=['POST'])
    @login_required
    def save_parking_spots():

        if current_user.role != 'admin':
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data received.'}), 400

        floor_id = data.get('floor_id')
        changes = data.get('changes')
        
        try:
            floor_id = int(floor_id)
        except (TypeError, ValueError):
            return jsonify({'error': 'Invalid floor selected.'}), 400

        floor = db.session.get(GarageFloor, floor_id)

        if not floor:
            return jsonify({'error': 'Floor not found.'}), 404

        if not isinstance(changes, list) or not changes:
            return jsonify({'error': 'No parking spot changes received.'}), 400
        
        allowed_vehicle_types = [
            'Regular Cars',
            'Motorcycles',
            'Large Cars'
        ]
        
        updated_spots = []
        seen_spot_ids = set()
        
        for change in changes:

            if not isinstance(change, dict):
                return jsonify({'error': 'Invalid parking spot data.'}), 400

            spot_id = change.get('id')
            vehicle_type = change.get('vehicle_type')

            try:
                spot_id = int(spot_id)
            except (TypeError, ValueError):
                return jsonify({'error': 'Invalid parking spot ID.'}), 400
            
            if spot_id in seen_spot_ids:
                return jsonify({'error': 'Duplicate parking spot submitted.'}), 400

            seen_spot_ids.add(spot_id)
            
            if vehicle_type not in allowed_vehicle_types:
                return jsonify({'error': 'Invalid vehicle type.'}), 400
            
            spot = db.session.get(ParkingSpot, spot_id)

            if not spot or spot.floor_id != floor_id:
                return jsonify({'error': 'Parking spot not found in this floor.'}), 404
            
            status = change.get('status')

            if status is not None:

                if status not in ['Available', 'Unavailable']:
                    return jsonify({'error': 'Invalid parking spot status.'}), 400

                if spot.status not in ['Available', 'Unavailable']:
                    return jsonify({
                        'error': 'Reserved or occupied spots cannot be manually changed.'
                    }), 400
            
            updated_spots.append({
                'spot': spot,
                'vehicle_type': vehicle_type,
                'status': status
            })
        
        for item in updated_spots:

            spot = item['spot']
            spot.vehicle_type = item['vehicle_type']

            if item['status'] is not None:
                spot.status = item['status']
                
        try:
            db.session.commit()
            return jsonify({'message': 'Parking spots updated successfully.'}), 200

        except Exception:
            db.session.rollback()
            return jsonify({'error': 'An error occurred while saving parking spot changes.'}), 500
        

    
    @app.route('/admin/garages/<int:garage_id>/edit', methods=['POST'])
    @login_required
    def edit_garage(garage_id):

        if current_user.role != 'admin':
            return 'Access denied', 403

        garage = db.session.get(Garage, garage_id)

        if not garage:
            flash('Garage not found.')
            return redirect(url_for('admin_garages'))
        
        garage_name = request.form.get('garage_name', '').strip()

        if not garage_name:
            flash('Please enter a garage name.')
            return redirect(url_for('admin_garages'))
        
        floor_ids = request.form.getlist('floor_ids[]')
        floor_names = request.form.getlist('floor_names[]')
        floor_spots = request.form.getlist('floor_spots[]')
        
        if (
            len(floor_ids) != len(garage.floors)
            or len(floor_names) != len(garage.floors)
            or len(floor_spots) != len(garage.floors)
        ):
            flash('Please provide details for every floor.')
            return redirect(url_for('admin_garages'))
        
        if any(not name.strip() for name in floor_names):
            flash('Please enter a name for every floor.')
            return redirect(url_for('admin_garages'))
        
        if any(not spots.isdigit() or int(spots) < 1 for spots in floor_spots):
            flash('Please enter a valid number of parking spots for every floor.')
            return redirect(url_for('admin_garages'))
        
        garage_floor_ids = {str(floor.floor_id) for floor in garage.floors}

        if set(floor_ids) != garage_floor_ids:
            flash('Invalid floor details submitted.')
            return redirect(url_for('admin_garages'))
        
        total_spots = sum(int(spots) for spots in floor_spots)
        
        garage.garage_name = garage_name
        garage.number_of_parking_spots = total_spots
        
        for index, floor in enumerate(garage.floors):
            floor.floor_name = floor_names[index].strip()
            
        for index, floor in enumerate(garage.floors):
            target_spots = int(floor_spots[index])
            current_spots = len(floor.parking_spots)

            if target_spots < current_spots:

                spots_to_remove = current_spots - target_spots

                removable_spots = [
                    spot for spot in sorted(
                        floor.parking_spots,
                        key=lambda spot: int(spot.spot_number),
                        reverse=True
                    )
                    if spot.status == 'Available' and not spot.reservations
                ]

                if len(removable_spots) < spots_to_remove:
                    db.session.rollback()
                    flash('Cannot reduce capacity because some parking spots are in use or linked to reservations.')
                    return redirect(url_for('admin_garages'))

                for spot in removable_spots[:spots_to_remove]:
                    db.session.delete(spot)
        
        db.session.flush()

        for index, floor in enumerate(garage.floors):

            target_spots = int(floor_spots[index])

            current_spots = ParkingSpot.query.filter_by(
                floor_id=floor.floor_id
            ).count()

            if target_spots > current_spots:

                existing_numbers = [
                    int(spot.spot_number)
                    for spot in ParkingSpot.query.filter_by(
                        floor_id=floor.floor_id
                    ).all()
                ]

                next_number = max(existing_numbers, default=0) + 1

                for spot_number in range(next_number, next_number + (target_spots - current_spots)):

                    new_spot = ParkingSpot(
                        floor_id=floor.floor_id,
                        spot_number=f'{spot_number:03d}',
                        vehicle_type='Regular Cars',
                        status='Available'
                    )

                    db.session.add(new_spot)
                    
        db.session.commit()

        flash('Garage updated successfully!')
        return redirect(url_for('admin_garages'))    
                            
   
    @app.route('/admin/garages/<int:garage_id>/delete', methods=['POST'])
    @login_required
    def delete_garage(garage_id):

        if current_user.role != 'admin':
            return 'Access denied', 403

        garage = db.session.get(Garage, garage_id)

        if not garage:
            flash('Garage not found.')
            return redirect(url_for('admin_garages'))

        for floor in garage.floors:
            for spot in floor.parking_spots:

                for reservation in spot.reservations:

                    for payment in reservation.payments:

                        for refund in payment.refunds:
                            db.session.delete(refund)

                        db.session.delete(payment)

                    if reservation.parking_activity:
                        db.session.delete(reservation.parking_activity)

                    db.session.delete(reservation)

                db.session.delete(spot)

            db.session.delete(floor)

        db.session.delete(garage)
        db.session.commit()

        flash('Garage deleted successfully!')
        return redirect(url_for('admin_garages'))             
                            
                    
    
    @app.route('/admin/attendants/create', methods=['GET', 'POST'])
    @login_required
    def create_attendant():

        if current_user.role != 'admin':
            return 'Access denied', 403

        if request.method == 'POST':

            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            email = request.form.get('email', '').strip().lower()
            phone_number = request.form.get('phone_number', '').strip()
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')

            role = request.form.get('role', 'attendant')

            if role not in ['admin', 'attendant', 'customer']:
                flash('Please select a valid account role.')
                return redirect(url_for('create_attendant'))

            if not all([first_name, last_name, email, password, confirm_password]):
                flash('Please complete all required fields.')
                return redirect(url_for('create_attendant'))

            if password != confirm_password:
                flash('Passwords do not match.')
                return redirect(url_for('create_attendant'))

            existing_user = User.query.filter_by(email=email).first()

            if existing_user:
                flash('An account with this email already exists.')
                return redirect(url_for('create_attendant'))

            new_user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone_number or None,
                role=role
            )

            new_user.set_password(password)

            db.session.add(new_user)
            db.session.flush()

            if role == 'attendant':
                new_attendant = Attendant(user_id=new_user.id)
                db.session.add(new_attendant)

            db.session.commit()

            flash('Account created successfully!')
            return redirect(url_for('create_attendant'))

        admins = User.query.filter_by(role='admin').all()
        
        attendants = User.query.filter_by(role='attendant').all()
        
        customers = User.query.filter_by(role='customer').all()

        return render_template(
            'create_attendant.html',
            admins=admins,
            attendants=attendants,
            customers=customers
        )
    
    
    @app.route('/admin/users/<int:user_id>/edit', methods=['POST'])
    @login_required
    def edit_user(user_id):

        if current_user.role != 'admin':
            return jsonify({'error': 'Access denied.'}), 403

        user = db.session.get(User, user_id)

        if not user:
            return jsonify({'error': 'User not found.'}), 404

        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data received.'}), 400

        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        phone_number = data.get('phone_number', '').strip()

        if not all([first_name, last_name, email]):
            return jsonify({'error': 'Please complete all required fields.'}), 400

        existing_user = User.query.filter(
            User.email == email,
            User.id != user_id
        ).first()

        if existing_user:
            return jsonify({'error': 'This email is already in use.'}), 400

        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.phone_number = phone_number or None

        try:
            db.session.commit()
            return jsonify({'message': 'User updated successfully.'}), 200

        except Exception:
            db.session.rollback()
            return jsonify({'error': 'An error occurred while updating the user.'}), 500
    
    
    @app.route('/admin/users/<int:user_id>/status', methods=['POST'])
    @login_required
    def update_user_status(user_id):

        if current_user.role != 'admin':
            return jsonify({'error': 'Access denied.'}), 403

        user = db.session.get(User, user_id)

        if not user:
            return jsonify({'error': 'User not found.'}), 404

        if user.id == current_user.id:
            return jsonify({
                'error': 'You cannot deactivate your own account.'
            }), 400

        data = request.get_json()

        if not data or data.get('action') not in ['deactivate', 'reactivate']:
            return jsonify({'error': 'Invalid account action.'}), 400

        action = data.get('action')

        user.is_active = action == 'reactivate'

        try:
            db.session.commit()

            return jsonify({
                'message': f'Account {action}d successfully.',
                'is_active': user.is_active
            }), 200

        except Exception:
            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while updating the account.'
            }), 500
    
    
    
    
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