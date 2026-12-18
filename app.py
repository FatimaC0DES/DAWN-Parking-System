from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from datetime import datetime
import math
import secrets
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
    Garage, GarageFloor, ParkingSpot, Vehicle, Payment, Refund,
    ParkingRate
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
    
    @app.route('/customer/vehicles')
    @login_required
    def customer_vehicles():

        if current_user.role != 'customer':
            return 'Access denied', 403

        vehicles = Vehicle.query.filter_by(
            user_id=current_user.id,
            is_active=True
        ).order_by(Vehicle.vehicle_id.desc()).all()

        return render_template(
            'customer_vehicles.html',
            vehicles=vehicles
        )
        
    @app.route('/customer/reservations')
    @login_required
    def customer_reservations():

        if current_user.role != 'customer':
            return 'Access denied', 403

        reservations = Reservation.query.filter_by(
            user_id=current_user.id
        ).order_by(Reservation.reserv_id.desc()).all()

        return render_template(
            'customer_reservations.html',
            reservations=reservations,
            now=datetime.now()
        )
        
    @app.route('/customer/reservations/<int:reservation_id>/receipt')
    @login_required
    def get_customer_reservation_receipt(reservation_id):

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied.'}), 403

        reservation = Reservation.query.filter_by(
            reserv_id=reservation_id,
            user_id=current_user.id
        ).first()

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404
        
        payment = Payment.query.filter_by(
            reserv_id=reservation.reserv_id
        ).first()

        return jsonify({
            'ticket_reference': reservation.ticket_reference,
            'created_at': reservation.created_at.strftime('%d %B %Y, %I:%M %p'),
            'garage': reservation.spot.floor.garage.garage_name,
            'floor': reservation.spot.floor.floor_name,
            'spot': reservation.spot.spot_number,
            'vehicle': reservation.vehicle.license,
            'vehicle_type': reservation.vehicle.vehicle_type,
            'start': reservation.start.strftime('%d %B %Y, %I:%M %p'),
            'end': reservation.end.strftime('%d %B %Y, %I:%M %p'),
            'parking_fee': float(reservation.parking_fee),
            'payment_type': payment.payment_type if payment else 'N/A'
        })
        
    
    
    @app.route('/attendant/reservations/<int:reservation_id>/receipt')
    @login_required
    def get_attendant_reservation_receipt(reservation_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        attendant = Attendant.query.filter_by(
            user_id=current_user.id
        ).first()

        if not attendant:
            return jsonify({'error': 'Attendant record not found.'}), 404

        reservation = Reservation.query.filter(
            Reservation.reserv_id == reservation_id,
            db.or_(
                Reservation.created_by == current_user.id,
                Reservation.reserv_id.in_(
                    db.session.query(ParkingActivity.reserv_id).filter(
                        db.or_(
                            ParkingActivity.checked_in_by == attendant.att_id,
                            ParkingActivity.checked_out_by == attendant.att_id
                        )
                    )
                )
            )
        ).first()

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404

        payment = Payment.query.filter_by(
            reserv_id=reservation.reserv_id
        ).first()

        return jsonify({
            'ticket_reference': reservation.ticket_reference,
            'created_at': reservation.created_at.strftime('%d %B %Y, %I:%M %p'),
            'garage': reservation.spot.floor.garage.garage_name,
            'floor': reservation.spot.floor.floor_name,
            'spot': reservation.spot.spot_number,
            'vehicle': reservation.vehicle.license,
            'vehicle_type': reservation.vehicle.vehicle_type,
            'start': reservation.start.strftime('%d %B %Y, %I:%M %p'),
            'end': reservation.end.strftime('%d %B %Y, %I:%M %p'),
            'parking_fee': float(reservation.parking_fee),
            'payment_type': payment.payment_type if payment else 'N/A'
        })
        
        
    
    @app.route('/attendant/reservations/<int:reservation_id>/cancel', methods=['POST'])
    @login_required
    def cancel_attendant_reservation(reservation_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        reservation = Reservation.query.filter_by(
            reserv_id=reservation_id,
            created_by=current_user.id
        ).first()

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404

        if reservation.reservation_status != 'Confirmed':
            return jsonify({
                'error': 'This reservation cannot be cancelled.'
            }), 400

        if reservation.parking_activity:
            return jsonify({
                'error': 'A reservation that has been checked in cannot be cancelled.'
            }), 400

        if reservation.start <= datetime.now():
            return jsonify({
                'error': 'Reservations can only be cancelled before their start time.'
            }), 400

        refund_created = False

        try:

            for payment in reservation.payments:

                if (
                    payment.payment_status == 'Successful'
                    and payment.amount > 0
                    and not payment.refunds
                ):
                    refund = Refund(
                        payment_id=payment.payment_id,
                        amount=payment.amount,
                        refund_reason='Attendant cancelled reservation',
                        refund_date=datetime.now(),
                        refund_status='Pending',
                        processed_by=None,
                        refund_reference='REF-' + secrets.token_hex(6).upper()
                    )

                    db.session.add(refund)
                    refund_created = True

            reservation.reservation_status = 'Cancelled'

            other_reservation = Reservation.query.filter(
                Reservation.spot_id == reservation.spot_id,
                Reservation.reserv_id != reservation.reserv_id,
                Reservation.reservation_status == 'Confirmed',
                Reservation.end > datetime.now(),
                ~Reservation.reserv_id.in_(
                    db.session.query(ParkingActivity.reserv_id).filter(
                        ParkingActivity.check_out_time.isnot(None)
                    )
                )
            ).first()

            if other_reservation:

                if (
                    other_reservation.parking_activity
                    and not other_reservation.parking_activity.check_out_time
                ):
                    reservation.spot.status = 'Occupied'
                else:
                    reservation.spot.status = 'Reserved'

            else:
                reservation.spot.status = 'Available'

            db.session.commit()

            return jsonify({
                'message': 'Reservation cancelled successfully.',
                'refund_created': refund_created
            }), 200

        except Exception:
            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while cancelling the reservation. Please try again.'
            }), 500
    
    
    # Undo Attendant Check-In

    @app.route('/attendant/reservations/<int:reservation_id>/undo-checkin', methods=['POST'])
    @login_required
    def undo_attendant_checkin(reservation_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        reservation = Reservation.query.get(reservation_id)

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404

        activity = reservation.parking_activity
        
        if reservation.reservation_status != 'Confirmed':
            return jsonify({
                'error': 'Only confirmed reservations can have their check-in undone.'
            }), 400

        if not activity:
            return jsonify({
                'error': 'This reservation has not been checked in.'
            }), 400

        if activity.check_out_time:
            return jsonify({
                'error': 'A checked-out reservation cannot have its check-in undone.'
            }), 400

        try:

            reservation.reservation_status = 'Confirmed'

            reservation.spot.status = 'Reserved'

            db.session.delete(activity)

            db.session.commit()

            return jsonify({
                'message': 'Check-in successfully undone.'
            }), 200

        except Exception:

            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while undoing check-in. Please try again.'
            }), 500
    
        
        
    @app.route('/customer/reservations/<int:reservation_id>/cancel', methods=['POST'])
    @login_required
    def cancel_customer_reservation(reservation_id):

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied.'}), 403

        reservation = Reservation.query.filter_by(
            reserv_id=reservation_id,
            user_id=current_user.id
        ).first()

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404

        if reservation.reservation_status != 'Confirmed':
            return jsonify({
                'error': 'This reservation cannot be cancelled.'
            }), 400

        if reservation.parking_activity:
            return jsonify({
                'error': 'A reservation that has been checked in cannot be cancelled.'
            }), 400

        if reservation.start <= datetime.now():
            return jsonify({
                'error': 'Reservations can only be cancelled before their start time.'
            }), 400
            
        refund_created = False

        try:
            for payment in reservation.payments:

                if (
                    payment.payment_status == 'Successful'
                    and payment.amount > 0
                    and not payment.refunds
                ):
                    refund = Refund(
                        payment_id=payment.payment_id,
                        amount=payment.amount,
                        refund_reason='Customer cancelled reservation',
                        refund_date=datetime.now(),
                        refund_status='Pending',
                        processed_by=None,
                        refund_reference='REF-' + secrets.token_hex(6).upper()
                    )

                    db.session.add(refund)
                    refund_created = True
            reservation.reservation_status = 'Cancelled'

            other_reservation = Reservation.query.filter(
                Reservation.spot_id == reservation.spot_id,
                Reservation.reserv_id != reservation.reserv_id,
                Reservation.reservation_status == 'Confirmed',
                Reservation.end > datetime.now(),
                ~Reservation.reserv_id.in_(
                    db.session.query(ParkingActivity.reserv_id).filter(
                        ParkingActivity.check_out_time.isnot(None)
                    )
                )
            ).first()

            if other_reservation:
                
                if (
                    other_reservation.parking_activity
                    and not other_reservation.parking_activity.check_out_time
                ):
                    reservation.spot.status = 'Occupied'
                else:
                    reservation.spot.status = 'Reserved'
            else:
                    
                reservation.spot.status = 'Available'

            db.session.commit()

            return jsonify({
                'message': 'Reservation cancelled successfully.',
                'refund_created': refund_created
            }), 200

        except Exception:
            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while cancelling the reservation. Please try again.'
            }), 500
            
    
    # Undo Attendant Check-Out

    @app.route('/attendant/reservations/<int:reservation_id>/undo-checkout', methods=['POST'])
    @login_required
    def undo_attendant_checkout(reservation_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        reservation = db.session.get(Reservation, reservation_id)

        if not reservation:
            return jsonify({'error': 'Reservation not found.'}), 404

        activity = reservation.parking_activity

        if reservation.reservation_status != 'Completed':
            return jsonify({
                'error': 'Only completed reservations can have their check-out undone.'
            }), 400

        if not activity or not activity.check_out_time:
            return jsonify({
                'error': 'This reservation has not been checked out.'
            }), 400

        try:

            reservation.reservation_status = 'Confirmed'

            activity.check_out_time = None
            activity.checked_out_by = None

            reservation.spot.status = 'Occupied'

            db.session.commit()

            return jsonify({
                'message': 'Check-out successfully undone.'
            }), 200

        except Exception:

            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while undoing check-out. Please try again.'
            }), 500
            
        
    
    
    
    @app.route('/customer/vehicles/add', methods=['GET', 'POST'])
    @login_required
    def customer_add_vehicle():

        if current_user.role != 'customer':
            return 'Access denied', 403

        if request.method == 'POST':

            license_number = request.form.get('license', '').strip().upper()
            vehicle_type = request.form.get('vehicle_type', '').strip()

            allowed_vehicle_types = [
                'Regular Car',
                'Motorcycle',
                'Large Car'
            ]

            if not license_number:
                flash('Please enter the vehicle License Plate.')
                return redirect(url_for('customer_add_vehicle'))

            if vehicle_type not in allowed_vehicle_types:
                flash('Please select a valid vehicle type.')
                return redirect(url_for('customer_add_vehicle'))

            existing_vehicle = Vehicle.query.filter_by(
                license=license_number
            ).first()

            if existing_vehicle:
                flash('This vehicle License Plate is already registered.')
                return redirect(url_for('customer_add_vehicle'))

            new_vehicle = Vehicle(
                user_id=current_user.id,
                license=license_number,
                vehicle_type=vehicle_type
            )

            db.session.add(new_vehicle)

            try:
                db.session.commit()
                flash('Vehicle added successfully!')
                return redirect(url_for('customer_vehicles'))

            except Exception:
                db.session.rollback()
                flash('An error occurred while saving your vehicle.')
                return redirect(url_for('customer_add_vehicle'))

        return render_template('customer_add_vehicle.html')
    
    
    @app.route('/customer/vehicles/<int:vehicle_id>/delete', methods=['POST'])
    @login_required
    def delete_customer_vehicle(vehicle_id):

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied.'}), 403

        vehicle = db.session.get(Vehicle, vehicle_id)

        if not vehicle or vehicle.user_id != current_user.id:
            return jsonify({'error': 'Vehicle not found.'}), 404

        try:
            if vehicle.reservations:
                vehicle.is_active = False
                message = 'Vehicle removed successfully.'
            else:
                db.session.delete(vehicle)
                message = 'Vehicle deleted successfully.'

            db.session.commit()

            return jsonify({'message': message}), 200

        except Exception:
            db.session.rollback()
            return jsonify({
                'error': 'An error occurred while removing the vehicle.'
            }), 500

    
    
    
    @app.route('/customer/booking')
    @login_required
    def customer_booking():

        if current_user.role != 'customer':
            return 'Access denied', 403

        garages = Garage.query.order_by(Garage.garage_name).all()

        vehicles = Vehicle.query.filter_by(
            user_id=current_user.id,
            is_active=True
        ).order_by(Vehicle.vehicle_id.desc()).all()

        return render_template(
            'customer_booking.html',
            garages=garages,
            vehicles=vehicles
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
    
    
    @app.route('/customer/booking/spots/<int:floor_id>')
    @login_required
    def get_customer_available_spots(floor_id):

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied'}), 403

        vehicle_id = request.args.get('vehicle_id', type=int)
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')

        if not vehicle_id:
            return jsonify({'error': 'Please select a vehicle.'}), 400

        if not start_time or not end_time:
            return jsonify({'error': 'Please select a reservation period.'}), 400

        try:
            start_time = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
            end_time = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')

        except ValueError:
            return jsonify({'error': 'Invalid reservation date or time.'}), 400

        if start_time < datetime.now():
            return jsonify({'error': 'The start date and time cannot be in the past.'}), 400

        if end_time <= start_time:
            return jsonify({'error': 'End date and time must be later than the start date and time.'}), 400

        vehicle = Vehicle.query.filter_by(
            vehicle_id=vehicle_id,
            user_id=current_user.id,
            is_active=True
        ).first()

        if not vehicle:
            return jsonify({'error': 'Vehicle not found.'}), 404

        floor = db.session.get(GarageFloor, floor_id)

        if not floor:
            return jsonify({'error': 'Floor not found.'}), 404

        conflicting_spot_ids = db.session.query(
            Reservation.spot_id
        ).filter(
            Reservation.reservation_status == 'Confirmed',
            Reservation.start < end_time,
            Reservation.end > start_time
        ).subquery()

        spots = ParkingSpot.query.filter(
            ParkingSpot.floor_id == floor_id,
            ParkingSpot.vehicle_type == vehicle.vehicle_type,
            ParkingSpot.status.in_(['Available', 'Reserved']),
            ~ParkingSpot.id.in_(conflicting_spot_ids)
        ).order_by(
            ParkingSpot.spot_number
        ).all()

        return jsonify([
            {
                'id': spot.id,
                'spot_number': spot.spot_number
            }
            for spot in spots
        ])
        
    
    @app.route('/customer/booking/confirm', methods=['POST'])
    @login_required
    def confirm_customer_booking():

        if current_user.role != 'customer':
            return jsonify({'error': 'Access denied.'}), 403
        
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No booking details received.'}), 400

        garage_id = data.get('garage_id')
        floor_id = data.get('floor_id')
        vehicle_id = data.get('vehicle_id')
        spot_id = data.get('spot_id')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        payment_type = data.get('payment_type')
        
        try:
            garage_id = int(garage_id)
            floor_id = int(floor_id)
            vehicle_id = int(vehicle_id)
            spot_id = int(spot_id)

        except (TypeError, ValueError):
            return jsonify({'error': 'Invalid garage, floor, vehicle or parking spot.'}), 400

        if not start_time or not end_time:
            return jsonify({'error': 'Please select a reservation period.'}), 400

        try:
            start_time = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
            end_time = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')

        except ValueError:
            return jsonify({'error': 'Invalid reservation date or time.'}), 400

        if start_time < datetime.now():
            return jsonify({'error': 'The start date and time cannot be in the past.'}), 400

        if end_time <= start_time:
            return jsonify({'error': 'End date and time must be later than the start date and time.'}), 400

        if payment_type not in ['Card', 'Bank Transfer']:
            return jsonify({'error': 'Please select a valid payment type.'}), 400
        
        garage = db.session.get(Garage, garage_id)

        if not garage:
            return jsonify({'error': 'Garage not found.'}), 404

        floor = db.session.get(GarageFloor, floor_id)

        if not floor or floor.garage_id != garage.id:
            return jsonify({'error': 'Invalid floor selected for this garage.'}), 400
    
        
        vehicle = Vehicle.query.filter_by(
            vehicle_id=vehicle_id,
            user_id=current_user.id,
            is_active=True
        ).first()

        if not vehicle:
            return jsonify({'error': 'Vehicle not found.'}), 404
        
        spot = db.session.get(ParkingSpot, spot_id)

        if not spot or spot.floor_id != floor.floor_id:
            return jsonify({'error': 'Invalid parking spot selected.'}), 400

        if spot.vehicle_type != vehicle.vehicle_type:
            return jsonify({'error': 'This parking spot is not suitable for the selected vehicle.'}), 400

        if spot.status not in ['Available', 'Reserved']:
            return jsonify({'error': 'This parking spot is not available.'}), 400
        
        
        conflict = Reservation.query.filter(
            Reservation.spot_id == spot_id,
            Reservation.reservation_status == 'Confirmed',
            Reservation.start < end_time,
            Reservation.end > start_time
        ).first()

        if conflict:
            return jsonify({
                'error': 'This parking spot is no longer available for the selected period. Please choose another spot.'
            }), 409
            
        
        now = datetime.now()

        parking_rate = ParkingRate.query.filter(
            ParkingRate.effective_from <= now,
            (ParkingRate.effective_to.is_(None)) |
            (ParkingRate.effective_to > now)
        ).order_by(
            ParkingRate.effective_from.desc()
        ).first()
        
        if not parking_rate:
            return jsonify({
                'error': 'No active parking rate is currently available.'
            }), 400
            
        duration_seconds = (end_time - start_time).total_seconds()
        days = math.ceil(duration_seconds / 86400)

        if vehicle.vehicle_type == 'Motorcycle':
            daily_rate = parking_rate.rate_motorcycle
        elif vehicle.vehicle_type == 'Regular Car':
            daily_rate = parking_rate.rate_small
        else:
            daily_rate = parking_rate.rate_large

        parking_fee = daily_rate * days
        
        
        ticket_reference = 'DAWN-' + secrets.token_hex(6).upper()

        while Reservation.query.filter_by(
            ticket_reference=ticket_reference
        ).first():
            ticket_reference = 'DAWN-' + secrets.token_hex(6).upper()
            
        reservation = Reservation(
            ticket_reference=ticket_reference,
            user_id=current_user.id,
            spot_id=spot_id,
            vehicle_id=vehicle_id,
            rate_id=parking_rate.id,
            created_by=current_user.id,
            start=start_time,
            end=end_time,
            reservation_status='Confirmed',
            parking_fee=parking_fee
        )

        db.session.add(reservation)

        try:
            db.session.flush()

            payment = Payment(
                reserv_id=reservation.reserv_id,
                amount=parking_fee,
                payment_method='Online',
                payment_type=payment_type,
                payment_status='Pending',
                payment_date=None,
                recorded_by=None,
                transaction_reference=None
            )

            db.session.add(payment)

            spot.status = 'Reserved'

            db.session.commit()

            return jsonify({
                'message': 'Reservation created successfully.',
                'ticket_reference': ticket_reference,
                'parking_fee': float(parking_fee),
                'created_at': reservation.created_at.strftime('%d %B %Y, %I:%M %p')
            }), 201

        except Exception:
            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while saving your reservation. Please try again.'
            }), 500
         
        
        
        
    
    @app.route('/attendant/dashboard')
    @login_required
    def attendant_dashboard():
        
        if current_user.role != 'attendant':
            return 'Access denied', 403
        
        return render_template('attendant_dashboard.html')
    
    
    @app.route('/attendant/activity')
    @login_required
    def attendant_activity():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        attendant = Attendant.query.filter_by(
            user_id=current_user.id
        ).first()

        if not attendant:
            return 'Attendant record not found', 404

        created_reservations = Reservation.query.filter_by(
            created_by=current_user.id
        ).order_by(
            Reservation.created_at.desc()
        ).all()

        check_ins = ParkingActivity.query.filter_by(
            checked_in_by=attendant.att_id
        ).order_by(
            ParkingActivity.check_in_time.desc()
        ).all()

        check_outs = ParkingActivity.query.filter_by(
            checked_out_by=attendant.att_id
        ).order_by(
            ParkingActivity.check_out_time.desc()
        ).all()

        return render_template(
            'attendant_activity.html',
            attendant=attendant,
            created_reservations=created_reservations,
            check_ins=check_ins,
            check_outs=check_outs,
            now=datetime.now()
        )
    
    
    
    @app.route('/attendant/checkin', methods=['GET', 'POST'])
    @login_required
    def attendant_checkin():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        if request.method == 'POST':

            ticket_reference = request.form.get('ticket_reference', '').strip()
            action = request.form.get('action')

            reservation = Reservation.query.filter_by(
                ticket_reference=ticket_reference
            ).first()

            if not reservation:
                flash('No reservation found with that ticket reference.')
                return redirect(url_for('attendant_checkin'))

            

            if action == 'checkin':

                if reservation.reservation_status != 'Confirmed':
                    flash('This reservation is not confirmed and cannot be checked in.')
                    return redirect(url_for('attendant_checkin'))

                if reservation.parking_activity:
                    
                    flash('This reservation has already been checked in.')
                    return redirect(url_for('attendant_checkin'))

                attendant = Attendant.query.filter_by(
                    user_id=current_user.id
                ).first()

                if not attendant:
                    flash('Your attendant account could not be found.')
                    return redirect(url_for('attendant_checkin'))

                try:
                    activity = ParkingActivity(
                        reserv_id=reservation.reserv_id,
                        checked_in_by=attendant.att_id,
                        check_in_time=datetime.now()
                    )

                    db.session.add(activity)
                    reservation.spot.status = 'Occupied'
                    db.session.commit()

                    session['checkin_success'] = True
                    return redirect(url_for('attendant_checkin'))

                except Exception:
                    db.session.rollback()
                    flash('An error occurred while checking in the customer.')
                    return redirect(url_for('attendant_checkin'))

            session['checkin_reservation_id'] = reservation.reserv_id
            return redirect(url_for('attendant_checkin'))

        reservation_id = session.pop('checkin_reservation_id', None)
        checkin_success = session.pop('checkin_success', False)

        reservation = None

        if reservation_id:
            reservation = db.session.get(Reservation, reservation_id)

        return render_template(
            'attendant_checkin.html',
            reservation=reservation,
            checkin_success=checkin_success
        )

        
    @app.route('/attendant/reservation')
    @login_required
    def attendant_reservation():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        customers = User.query.filter_by(
            role='customer',
            is_active=True
        ).order_by(User.first_name, User.last_name).all()

        garages = Garage.query.order_by(
            Garage.garage_name
        ).all()

        return render_template(
            'attendant_reservation.html',
            customers=customers,
            garages=garages
        )
    
    @app.route('/attendant/reservation/floors/<int:garage_id>')
    @login_required
    def get_attendant_garage_floors(garage_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        garage = db.session.get(Garage, garage_id)

        if not garage:
            return jsonify({'error': 'Garage not found.'}), 404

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
        
    @app.route('/attendant/reservation/vehicles/<int:customer_id>')
    @login_required
    def get_attendant_customer_vehicles(customer_id):

        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied.'}), 403

        customer = User.query.filter_by(
            id=customer_id,
            role='customer',
            is_active=True
        ).first()

        if not customer:
            return jsonify({'error': 'Customer not found.'}), 404

        vehicles = Vehicle.query.filter_by(
            user_id=customer_id,
            is_active=True
        ).order_by(Vehicle.vehicle_id.desc()).all()

        return jsonify([
            {
                'vehicle_id': vehicle.vehicle_id,
                'license': vehicle.license,
                'vehicle_type': vehicle.vehicle_type
            }
            for vehicle in vehicles
        ])
    
    
    
    @app.route('/attendant/reservation/spots/<int:floor_id>')
    @login_required
    def get_attendant_available_spots(floor_id):
        if current_user.role != 'attendant':
            return jsonify({'error': 'Access denied'}), 403
        
        floor = db.session.get(GarageFloor, floor_id)

        if not floor:
            return jsonify({'error': 'Floor not found.'}), 404

        vehicle_type = request.args.get('vehicle_type')
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')

        if not vehicle_type or not start_time or not end_time:
            return jsonify({'error': 'Missing reservation details'}), 400

        try:
            start = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
            end = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')
        except ValueError:
            return jsonify({'error': 'Invalid date or time'}), 400

        if start <= datetime.now():
            return jsonify({'error': 'Start time must be in the future'}), 400

        if end <= start:
            return jsonify({'error': 'End time must be after start time'}), 400

        
        conflicting_spot_ids = db.session.query(
            Reservation.spot_id
        ).filter(
            Reservation.reservation_status == 'Confirmed',
            Reservation.start < end,
            Reservation.end > start
        ).subquery()

        available_spots = ParkingSpot.query.filter(
            ParkingSpot.floor_id == floor_id,
            ParkingSpot.vehicle_type == vehicle_type,
            ParkingSpot.status.in_(['Available', 'Reserved']),
            ~ParkingSpot.id.in_(conflicting_spot_ids)
        ).order_by(ParkingSpot.spot_number).all()
        
           

        return jsonify([
            {
                'id': spot.id,
                'spot_number': spot.spot_number
            }
            for spot in available_spots
        ])
        
        
    @app.route('/attendant/reservation/confirm', methods=['POST'])
    @login_required
    def confirm_attendant_reservation():

        if current_user.role != 'attendant':
            return jsonify({
                'success': False,
                'message': 'Unauthorized access.'
            }), 403

        attendant = Attendant.query.filter_by(
            user_id=current_user.id
        ).first()

        if not attendant:
            return jsonify({
                'success': False,
                'message': 'Attendant record not found.'
            }), 404
            
        data = request.get_json()

        if not data:
            return jsonify({
                'error': 'No reservation details received.'
            }), 400

        customer_type = data.get('customer_type')

        garage_id = data.get('garage_id')
        floor_id = data.get('floor_id')
        spot_id = data.get('spot_id')

        start_time = data.get('start_time')
        end_time = data.get('end_time')

        payment_method = data.get('payment_method')
        payment_type = data.get('payment_type')
        
        customer_id = data.get('customer_id')
        vehicle_id = data.get('vehicle_id')

        walk_in_name = data.get('walk_in_name', '').strip()
        walk_in_phone = data.get('walk_in_phone', '').strip()
        vehicle_license = data.get('vehicle_license', '').strip().upper()
        vehicle_type = data.get('vehicle_type')
        
        if customer_type not in ['registered', 'walk_in']:
            return jsonify({
                'error': 'Please select a valid customer type.'
            }), 400
            
        try:
            garage_id = int(garage_id)
            floor_id = int(floor_id)
            spot_id = int(spot_id)

        except (TypeError, ValueError):
            return jsonify({
                'error': 'Please select a valid garage, floor and parking spot.'
            }), 400
            
        if not start_time or not end_time:
            return jsonify({
                'error': 'Please select a reservation period.'
            }), 400

        try:
            start_time = datetime.strptime(
                start_time, '%Y-%m-%dT%H:%M'
            )
            end_time = datetime.strptime(
                end_time, '%Y-%m-%dT%H:%M'
            )

        except ValueError:
            return jsonify({
                'error': 'Invalid reservation date or time.'
            }), 400

        if start_time < datetime.now():
            return jsonify({
                'error': 'The start date and time cannot be in the past.'
            }), 400

        if end_time <= start_time:
            return jsonify({
                'error': 'End date and time must be later than the start date and time.'
            }), 400
            
        if payment_method not in ['Online', 'At Parking Lot']:
            return jsonify({
                'error': 'Please select a valid payment method.'
            }), 400

        if payment_method == 'Online':
            allowed_payment_types = ['Card', 'Bank Transfer']
        else:
            allowed_payment_types = [
                'Card',
                'Cash',
                'POS',
                'Bank Transfer'
            ]

        if payment_type not in allowed_payment_types:
            return jsonify({
                'error': 'Please select a valid payment type.'
            }), 400
            
        if customer_type == 'registered':

            try:
                customer_id = int(customer_id)
                vehicle_id = int(vehicle_id)

            except (TypeError, ValueError):
                return jsonify({
                    'error': 'Please select a valid customer and vehicle.'
                }), 400

            customer = User.query.filter_by(
                id=customer_id,
                role='customer',
                is_active=True
            ).first()

            if not customer:
                return jsonify({
                    'error': 'Selected customer not found.'
                }), 404

            vehicle = Vehicle.query.filter_by(
                vehicle_id=vehicle_id,
                user_id=customer_id,
                is_active=True
            ).first()

            if not vehicle:
                return jsonify({
                    'error': 'Selected vehicle does not belong to this customer.'
                }), 404
                
        else:

            if not walk_in_name or not walk_in_phone:
                return jsonify({
                    'error': 'Please enter the walk-in customer name and phone number.'
                }), 400

            if not vehicle_license:
                return jsonify({
                    'error': 'Please enter the vehicle license plate.'
                }), 400

            allowed_vehicle_types = [
                'Regular Car',
                'Motorcycle',
                'Large Car'
            ]

            if vehicle_type not in allowed_vehicle_types:
                return jsonify({
                    'error': 'Please select a valid vehicle type.'
                }), 400

            existing_vehicle = Vehicle.query.filter_by(
                license=vehicle_license
            ).first()

            if existing_vehicle:
                return jsonify({
                    'error': 'This vehicle license plate is already registered.'
                }), 400 
                
        garage = db.session.get(Garage, garage_id)

        if not garage:
            return jsonify({
                'error': 'Garage not found.'
            }), 404

        floor = db.session.get(GarageFloor, floor_id)

        if not floor or floor.garage_id != garage.id:
            return jsonify({
                'error': 'Invalid floor selected for this garage.'
            }), 400 
            
        spot = db.session.get(ParkingSpot, spot_id)

        if not spot or spot.floor_id != floor.floor_id:
            return jsonify({
                'error': 'Invalid parking spot selected.'
            }), 400

        if spot.status not in ['Available', 'Reserved']:
            return jsonify({
                'error': 'This parking spot is not available.'
            }), 400
            
        selected_vehicle_type = (
            vehicle.vehicle_type
            if customer_type == 'registered'
            else vehicle_type
        )

        if spot.vehicle_type != selected_vehicle_type:
            return jsonify({
                'error': 'This parking spot is not suitable for the selected vehicle.'
            }), 400
            
        conflict = Reservation.query.filter(
            Reservation.spot_id == spot_id,
            Reservation.reservation_status == 'Confirmed',
            Reservation.start < end_time,
            Reservation.end > start_time
        ).first()

        if conflict:
            return jsonify({
                'error': 'This parking spot is no longer available for the selected period. Please choose another spot.'
            }), 409
            
        now = datetime.now()

        parking_rate = ParkingRate.query.filter(
            ParkingRate.effective_from <= now,
            (ParkingRate.effective_to.is_(None)) |
            (ParkingRate.effective_to > now)
        ).order_by(
            ParkingRate.effective_from.desc()
        ).first()

        if not parking_rate:
            return jsonify({
                'error': 'No active parking rate is currently available.'
            }), 400
            
        duration_seconds = (end_time - start_time).total_seconds()
        days = math.ceil(duration_seconds / 86400)

        if selected_vehicle_type == 'Motorcycle':
            daily_rate = parking_rate.rate_motorcycle
        elif selected_vehicle_type == 'Regular Car':
            daily_rate = parking_rate.rate_small
        else:
            daily_rate = parking_rate.rate_large

        parking_fee = daily_rate * days
        
        ticket_reference = 'DAWN-' + secrets.token_hex(6).upper()

        while Reservation.query.filter_by(
            ticket_reference=ticket_reference
        ).first():
            ticket_reference = 'DAWN-' + secrets.token_hex(6).upper()
    

        try:
            if customer_type == 'walk_in':
                vehicle = Vehicle(
                    user_id=None,
                    license=vehicle_license,
                    vehicle_type=vehicle_type
                )

                db.session.add(vehicle)
                db.session.flush()
                
            reservation = Reservation(
                ticket_reference=ticket_reference,
                user_id=customer.id if customer_type == 'registered' else None,
                spot_id=spot_id,
                vehicle_id=vehicle.vehicle_id,
                rate_id=parking_rate.id,
                created_by=current_user.id,
                start=start_time,
                end=end_time,
                walk_in_name=walk_in_name if customer_type == 'walk_in' else None,
                walk_in_phone=walk_in_phone if customer_type == 'walk_in' else None,
                reservation_status='Confirmed',
                parking_fee=parking_fee
            )

            db.session.add(reservation)
            db.session.flush()
            
            payment = Payment(
                reserv_id=reservation.reserv_id,
                amount=parking_fee,
                payment_method=payment_method,
                payment_type=payment_type,
                payment_status='Pending',
                payment_date=None,
                recorded_by=None,
                transaction_reference=None
            )

            db.session.add(payment)
            
            if customer_type == 'walk_in':
                activity = ParkingActivity(
                    reserv_id=reservation.reserv_id,
                    checked_in_by=attendant.att_id,
                    check_in_time=datetime.now()
                )

                db.session.add(activity)
                spot.status = 'Occupied'

            else:
                spot.status = 'Reserved'
                
            db.session.commit()

            return jsonify({
                'message': 'Reservation created successfully.',
                'ticket_reference': ticket_reference,
                'parking_fee': float(parking_fee),
                'created_at': reservation.created_at.strftime('%d %B %Y, %I:%M %p'),
                'customer_type': customer_type
            }), 201

        except Exception:
            db.session.rollback()

            return jsonify({
                'error': 'An error occurred while saving the reservation. Please try again.'
            }), 500
                
                
    
    
    
    
        
    @app.route('/attendant/checkout', methods=['GET', 'POST'])
    @login_required
    def attendant_checkout():

        if current_user.role != 'attendant':
            return 'Access denied', 403

        if request.method == 'POST':

            ticket_reference = request.form.get(
                'ticket_reference', ''
            ).strip()

            action = request.form.get('action')

            reservation = Reservation.query.filter_by(
                ticket_reference=ticket_reference
            ).first()

            if not reservation:
                flash('No reservation found with that ticket reference.')
                return redirect(url_for('attendant_checkout'))

            if action == 'checkout':

                activity = reservation.parking_activity

                if not activity:
                    flash('This reservation has not been checked in.')
                    return redirect(url_for('attendant_checkout'))

                if activity.check_out_time:
                    flash('This reservation has already been checked out.')
                    return redirect(url_for('attendant_checkout'))

                attendant = Attendant.query.filter_by(
                    user_id=current_user.id
                ).first()

                if not attendant:
                    flash('Your attendant account could not be found.')
                    return redirect(url_for('attendant_checkout'))
                
                try:
                    activity.checked_out_by = attendant.att_id
                    activity.check_out_time = datetime.now()

                    reservation.reservation_status = 'Completed'

                    # Check whether another active reservation uses this spot
                    other_reservation = Reservation.query.filter(
                        Reservation.spot_id == reservation.spot_id,
                        Reservation.reserv_id != reservation.reserv_id,
                        Reservation.reservation_status == 'Confirmed',
                        Reservation.end > datetime.now(),
                        ~Reservation.reserv_id.in_(
                            db.session.query(ParkingActivity.reserv_id).filter(
                                ParkingActivity.check_out_time.isnot(None)
                            )
                        )
                    ).first()

                    if other_reservation:
                        reservation.spot.status = 'Reserved'
                    else:
                        reservation.spot.status = 'Available'

                    db.session.commit()

                    session['checkout_success'] = True
                    return redirect(url_for('attendant_checkout'))

                except Exception:
                    db.session.rollback()
                    flash('An error occurred while checking out the customer.')
                    return redirect(url_for('attendant_checkout'))
        

            session['checkout_reservation_id'] = reservation.reserv_id

            return redirect(url_for('attendant_checkout'))

        reservation_id = session.pop('checkout_reservation_id', None)
        checkout_success = session.pop('checkout_success', False)

        reservation = None

        if reservation_id:
            reservation = db.session.get(Reservation, reservation_id)

        return render_template(
            'attendant_checkout.html',
            reservation=reservation,
            checkout_success=checkout_success
        )
    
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
                        vehicle_type='Regular Car',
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
            'Regular Car',
            'Motorcycle',
            'Large Car'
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
                        vehicle_type='Regular Car',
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