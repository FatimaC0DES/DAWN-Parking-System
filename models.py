from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model, UserMixin):
     __tablename__ = 'users'
     
     id = db.Column(db.Integer, primary_key=True)
     email = db.Column(db.String(120), unique=True, nullable=False)
     password = db.Column(db.String(255), nullable=False)
     first_name = db.Column(db.String(100), nullable=False)
     last_name = db.Column(db.String(100), nullable=False)
     phone_number = db.Column(db.String(20), nullable=True)
     role =db.Column(db.String(20), nullable=False, default='customer')
     
     is_active = db.Column(db.Boolean, nullable=False, default=True)
     
     #securely save and verify passwords
     def set_password(self, password):
         self.password = generate_password_hash(password)
    
     def check_password(self, password):
         return check_password_hash(self.password, password)
     
     #flask recognize user relationships
     vehicles =db.relationship('Vehicle', backref='owner', lazy=True)
     
     reservations = db.relationship(
    'Reservation',
    foreign_keys='Reservation.user_id',
    backref='customer',
    lazy=True
    )
     
     created_reservations = db.relationship(
    'Reservation',
    foreign_keys='Reservation.created_by',
    backref='creator',
    lazy=True
    )
     
     attendant = db.relationship(
    'Attendant',
    backref='user',
    uselist=False,
    lazy=True
    )
     
     recorded_payments = db.relationship(
    'Payment',
    foreign_keys='Payment.recorded_by',
    backref='recorder',
    lazy=True
    )
     
     processed_refunds = db.relationship(
    'Refund',
    foreign_keys='Refund.processed_by',
    backref='processor',
    lazy=True
    )
     
     
     
class Garage(db.Model):
    __tablename__ = 'garages'
    
    id = db.Column(db.Integer, primary_key=True)
    garage_name = db.Column(db.String(100), nullable=False)
    garage_level = db.Column(db.Integer, nullable=False)
    number_of_parking_spots = db.Column(db.Integer, nullable=False)
    
    #flask recognize garage relationships
    floors = db.relationship(
    'GarageFloor',
    backref='garage',
    lazy=True
    )
    
    
    
class ParkingRate(db.Model):
    __tablename__ = 'parking_rates'
    
    __table_args__ = (
    db.CheckConstraint('rate_motorcycle >= 0', name='check_motorcycle_rate_nonnegative'),
    db.CheckConstraint('rate_small >= 0', name='check_small_rate_nonnegative'),
    db.CheckConstraint('rate_large >= 0', name='check_large_rate_nonnegative'),
    db.CheckConstraint(
        'effective_to IS NULL OR effective_to > effective_from',
        name='check_rate_effective_dates'
    ),
    )

    id = db.Column(db.Integer, primary_key=True)

    rate_motorcycle = db.Column(db.Numeric(10, 2), nullable=False)
    rate_small = db.Column(db.Numeric(10, 2), nullable=False)
    rate_large = db.Column(db.Numeric(10, 2), nullable=False)
    
    effective_from = db.Column(db.DateTime, nullable=False)
    effective_to = db.Column(db.DateTime, nullable=True)
    
    #flask recognize parkingrate relationships
    reservations = db.relationship(
    'Reservation',
    backref='parking_rate',
    lazy=True
    )
    
        
class GarageFloor(db.Model):
    __tablename__ = 'garage_floors'
    
    __table_args__ = (
    db.UniqueConstraint('garage_id', 'floor_number', name='uq_garage_floor_number'),
    )
    
    floor_id = db.Column(db.Integer, primary_key=True)
    garage_id = db.Column(db.Integer, db.ForeignKey('garages.id'), nullable=False)
    floor_number = db.Column(db.Integer, nullable=False)
    floor_name = db.Column(db.String(100), nullable=False)
    
    #flask recognize GarageFloor relationships
    parking_spots = db.relationship(
    'ParkingSpot',
    backref='floor',
    lazy=True
    )
    
    
    
class ParkingSpot(db.Model):
    __tablename__ = 'parking_spots'
    
    __table_args__ = (
    db.UniqueConstraint('floor_id', 'spot_number', name='uq_parking_spot_floor_number'),
    )
    
    id = db.Column(db.Integer, primary_key=True)
    floor_id = db.Column(db.Integer, db.ForeignKey('garage_floors.floor_id'), nullable=False)
    spot_number = db.Column(db.String(20), nullable=False)
    
    vehicle_type = db.Column(
        db.Enum('Regular Car', 'Motorcycle', 'Large Car', name='vehicle_type'),
        nullable=False
    )
    
    
    status = db.Column(
        db.Enum('Available', 'Reserved','Occupied','Unavailable', name= 'parking_spot_status'),
        nullable = False,
        default ='Available'
    )
    
    #flask recognize Parkingspot relationships
    reservations = db.relationship(
    'Reservation',
    backref='spot',
    lazy=True
    )
    
    
class Vehicle(db.Model):
    __tablename__= 'vehicles'
    
    vehicle_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    license = db.Column(db.String(20), unique=True, nullable=False)
    
    vehicle_type = db.Column(
        db.Enum('Regular Car', 'Motorcycle', 'Large Car', name='vehicle_type'),
        nullable = False                             
    )
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    
    #flask recognize vehicle relationships
    reservations = db.relationship(
    'Reservation',
    backref='vehicle',
    lazy=True
    )
     

class Attendant(db.Model):
     __tablename__ = 'attendants'
     
     att_id = db.Column(db.Integer, primary_key=True)
     user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
     
     #flask recognize attendant relationships
     check_ins = db.relationship(
    'ParkingActivity',
    foreign_keys='ParkingActivity.checked_in_by',
    backref='check_in_attendant',
    lazy=True
    )
     
     check_outs = db.relationship(
    'ParkingActivity',
    foreign_keys='ParkingActivity.checked_out_by',
    backref='check_out_attendant',
    lazy=True
    )
   
     
class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    __table_args__ = (
    db.CheckConstraint('end > start', name='check_reservation_end_after_start'),
    db.CheckConstraint('parking_fee >= 0', name='check_reservation_fee_nonnegative'),
    )
    
    reserv_id = db.Column(db.Integer, primary_key=True)
    ticket_reference = db.Column(db.String(30), unique=True, nullable=False)
    
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spots.id'), nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.vehicle_id'), nullable=False)
    rate_id = db.Column(db.Integer, db.ForeignKey('parking_rates.id'), nullable=False)
    
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    start = db.Column(db.DateTime, nullable=False)
    end = db.Column(db.DateTime, nullable=False)
    
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())
    
    walk_in_name = db.Column(db.String(100), nullable=True)
    walk_in_phone = db.Column(db.String(20), nullable=True)
    
    reservation_status = db.Column(
        db.Enum('Pending Payment', 'Confirmed', 'Cancelled', 'Completed',
                name='reservation_status'),
        nullable=False,
        default='Pending Payment'
    )
    
    parking_fee = db.Column(db.Numeric(10, 2), nullable=False)
    
    #flask recognize reservations relationships
    payments = db.relationship(
    'Payment',
    backref='reservation',
    lazy=True
    )
    
    parking_activity = db.relationship(
    'ParkingActivity',
    backref='reservation',
    uselist=False,
    lazy=True
    )
    

class Payment(db.Model):
    __tablename__ = 'payments'
    
    __table_args__ = (
    db.CheckConstraint('amount > 0', name='check_payment_amount_positive'),
    )    
    
    payment_id = db.Column(db.Integer, primary_key=True)
    reserv_id = db.Column(db.Integer, db.ForeignKey('reservations.reserv_id'), nullable=False)
    
    amount = db.Column(db.Numeric(10,2), nullable=False)
    payment_date = db.Column(db.DateTime, nullable=True)
    
    payment_method = db.Column(
        db.Enum('Online', 'At Parking Lot', name='payment_method'), 
        nullable=False                     
    )
    
    payment_type = db.Column(
    db.Enum('Cash', 'POS', 'Bank Transfer', 'Card', name='payment_type'),
    nullable=False
    )
    
    payment_status = db.Column(
        db.Enum('Pending', 'Successful', 'Failed', name='payment_status'), 
        nullable=False,
        default = 'Pending'
    )
    
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    transaction_reference = db.Column(db.String(100), unique=True, nullable=True)
    
    #flask recognize payment relationships
    refunds = db.relationship(
    'Refund',
    backref='payment',
    lazy=True
    )
    
class ParkingActivity(db.Model):
    __tablename__ = 'parking_activity'
    
    activity_id = db.Column(db.Integer, primary_key=True)
    
    reserv_id = db.Column(
        db.Integer, db.ForeignKey('reservations.reserv_id'),
        unique=True,
        nullable=False
        )
    
    checked_in_by = db.Column(
        db.Integer,
        db.ForeignKey('attendants.att_id'),
        nullable=False
    )

    checked_out_by = db.Column(
        db.Integer,
        db.ForeignKey('attendants.att_id'),
        nullable=True
    )
    
    check_in_time = db.Column(db.DateTime, nullable=False)
    check_out_time = db.Column(db.DateTime, nullable=True)
    
class Refund(db.Model):
    __tablename__ = 'refunds'
    
    __table_args__ = (
    db.CheckConstraint('amount > 0', name='check_refund_amount_positive'),
    )
     
    refund_id = db.Column(db.Integer, primary_key=True)
    
    payment_id = db.Column(
        db.Integer,
        db.ForeignKey('payments.payment_id'),
        nullable=False
        )
    
    amount = db.Column(db.Numeric(10,2), nullable=False)
    refund_reason = db.Column(db.String(255), nullable=True)
    refund_date = db.Column(db.DateTime, nullable=True)
    
    refund_status = db.Column(
        db.Enum('Pending', 'Successful', 'Failed', name='refund_status'),
        nullable=False,
        default='Pending'
        )
    
    processed_by = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=True
        )
    
    refund_reference = db.Column(db.String(100), unique=True, nullable=True)
    