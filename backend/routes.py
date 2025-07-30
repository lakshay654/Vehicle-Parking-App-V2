from flask import current_app as app
from flask_security import verify_password, hash_password, auth_required, current_user, roles_required
from flask import request, jsonify, make_response
from backend.models import Role, db, User, ParkingLot, ParkingSpot, Reservation
import logging
from backend.utils import get_current_time
from backend.tasks.export_csv import export_user_history_csv
import os
from app import cache


# Setup logger
logger = logging.getLogger(__name__)
datastore = app.security.datastore


# -----------------------------------------COMMON ROUTES------------------------------------------
@app.get('/')
def home():
    return "Welcome to the Parking Reservation System API!"


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = datastore.find_user(email=email)

    if not user:
        return jsonify({"error": "Invalid email"}), 401

    if user.is_blocked:
        return jsonify({"error": "Your account has been blocked. Please contact the administrator."}), 403

    if user and verify_password(password, user.password):
         
        user.login_date = get_current_time()
        db.session.commit()
        # Return token and user information
        return jsonify({
            "token": user.get_auth_token(),
            "role": user.roles[0].name,
            "email": user.email,
            "id": user.id,
            "username": user.username
        }), 200

    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')
    username = data.get('username')

    if not email or not password or not username:
        return jsonify({"error": "Email, password, and username are required"}), 400

    if datastore.find_user(email=email):
        return jsonify({"error": "User already exists"}), 409

    try:
        # Create a new user
        user = datastore.create_user(
            email=email,
            password=hash_password(password),
            username=username
        )

        datastore.add_role_to_user(user, 'user')
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        logger.error(f"Registration error: {str(e)}")
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": "User registered successfully"}), 201

@app.route('/logout', methods=['POST'])
@auth_required('token')
def logout():
    logger.info(f"Useris logging out")
    return jsonify({"message": "Logged out successfully"}), 200

# -----------------------------------------ADMIN ROUTES------------------------------------------
@app.route('/api/admin/dashboard', methods=['GET'])
@auth_required('token')
@roles_required('admin')
@cache.cached(timeout=300, key_prefix='admin_dashboard')
def admin_dashboard():
    print("Accessing admin dashboard")
    print(f"Current user: {current_user.email if current_user.is_authenticated else 'Not authenticated'}")

    # Get statistics for the dashboard
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    available_spots = ParkingSpot.query.filter_by(status='A').count()
    occupied_spots = ParkingSpot.query.filter_by(status='O').count()
    total_users = User.query.filter(~User.roles.any(Role.name == 'admin')).count()
    total_reservations = Reservation.query.count()
    total_earned = db.session.query(db.func.sum(Reservation.parking_cost)).filter(
        Reservation.parking_cost.isnot(None)
    ).scalar() or 0

    return jsonify({
        'total_lots': total_lots,
        'total_spots': total_spots,
        'available_spots': available_spots,
        'occupied_spots': occupied_spots,
        'total_users': total_users,
        'total_reservations': total_reservations,
        'total_earned': round(total_earned, 2)
    })

# Admin dashboard Charts data
@app.route('/api/admin/chart-data', methods=['GET'])
@auth_required('token')
@roles_required('admin')
@cache.cached(timeout=300, key_prefix='admin_chart_data')
def admin_chart_data():
    try:
        # Get parking lots data for chart
        parking_lots = ParkingLot.query.all()
        lots_chart_data = {
            'labels': [],
            'available': [],
            'occupied': [],
            'total': []
        }
        
        for lot in parking_lots:
            lots_chart_data['labels'].append(lot.location_name)
            available_count = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
            occupied_count = ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
            lots_chart_data['available'].append(available_count)
            lots_chart_data['occupied'].append(occupied_count)
            lots_chart_data['total'].append(lot.number_of_spots)
        
        # Get reservations data for the last 7 days
        from datetime import datetime, timedelta
        end_date = get_current_time()
        start_date = end_date - timedelta(days=7)
        
        reservations_chart_data = {
            'labels': [],
            'reservations': []
        }
        
        # Generate data for each day in the last 7 days
        for i in range(7):
            date = start_date + timedelta(days=i)
            date_str = date.strftime('%m/%d')
            
            # Count reservations for this day
            daily_reservations = Reservation.query.filter(
                Reservation.parking_timestamp >= date,
                Reservation.parking_timestamp < date + timedelta(days=1)
            ).count()
            
            reservations_chart_data['labels'].append(date_str)
            reservations_chart_data['reservations'].append(daily_reservations)
        
        return jsonify({
            'lots': lots_chart_data,
            'reservations': reservations_chart_data
        })
        
    except Exception as e:
        logger.error(f"Error fetching admin chart data: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Get all parking lots
@app.route('/api/admin/parking-lots', methods=['GET'])
@auth_required('token')
@roles_required('admin')
@cache.cached(timeout=300, key_prefix='admin_parking_lots')
def admin_parking_lots():
    parking_lots = ParkingLot.query.all()
    
    lots_data = []
    for lot in parking_lots:
        lots_data.append({
            'id': lot.id,
            'location_name': lot.location_name,
            'price': lot.price,
            'address': lot.address,
            'pin_code': lot.pin_code,
            'number_of_spots': lot.number_of_spots,
            'available_spots': ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count(),
            'occupied_spots': ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count()
        })
    
    return jsonify(lots_data)

# Add Parking Lot
@app.route('/api/admin/parking-lot', methods=['POST'])
@auth_required('token')
@roles_required('admin')
def add_parking_lot():
    data = request.get_json()
    
    location_name = data.get('location_name')
    price = data.get('price')
    address = data.get('address')
    pin_code = data.get('pin_code')
    number_of_spots = data.get('number_of_spots')
    
    # Validate data
    if not all([location_name, price, address, pin_code, number_of_spots]):
        return jsonify({"error": "All fields are required"}), 400
        
    try:
        price = float(price)
        number_of_spots = int(number_of_spots)
        
        if price <= 0 or number_of_spots <= 0:
            return jsonify({"error": "Price and number of spots must be positive"}), 400
    except ValueError:
        return jsonify({"error": "Price must be a number and number of spots must be an integer"}), 400
        
    # Create new parking lot
    try:
        parking_lot = ParkingLot(
            location_name=location_name,
            price=price,
            address=address,
            pin_code=pin_code,
            number_of_spots=number_of_spots
        )
        
        db.session.add(parking_lot)
        db.session.commit()
        
        # Create parking spots for this lot
        for i in range(1, number_of_spots + 1):
            spot = ParkingSpot(lot_id=parking_lot.id, spot_number=i, status='A')
            db.session.add(spot)
        
        db.session.commit()

        # Clear cached routes (using key_prefix)
        cache.delete('user_parking_lots')
        cache.delete('admin_dashboard')
        cache.delete('admin_parking_lots')
        cache.delete('admin_chart_data')
        
        # Clear memoized functions (using function references)
        cache.delete_memoized(user_dashboard)
        cache.delete_memoized(user_history)
        cache.delete_memoized(user_chart_data)
        
        # Clear user-specific cached routes
        cache.delete(f'user_dashboard_{current_user.id}')
        cache.delete(f'user_chart_data_{current_user.id}')
        cache.delete(f'user_history_{current_user.id}')

        return jsonify({"message": "Parking lot created successfully", "id": parking_lot.id}), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating parking lot: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Edit Parking Lot
@app.route('/api/admin/parking-lot/<int:lot_id>', methods=['PUT'])
@auth_required('token')
def edit_parking_lot(lot_id):
    parking_lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()
    
    location_name = data.get('location_name')
    price = data.get('price')
    address = data.get('address')
    pin_code = data.get('pin_code')
    number_of_spots = data.get('number_of_spots')
    
    # Validate form data
    if not all([location_name, price, address, pin_code, number_of_spots]):
        return jsonify({"error": "All fields are required"}), 400
        
    try:
        price = float(price)
        new_number_of_spots = int(number_of_spots)
        
        if price <= 0 or new_number_of_spots <= 0:
            return jsonify({"error": "Price and number of spots must be positive"}), 400
    except ValueError:
        return jsonify({"error": "Price must be a number and number of spots must be an integer"}), 400
        
    # Update parking lot
    parking_lot.location_name = location_name
    parking_lot.price = price
    parking_lot.address = address
    parking_lot.pin_code = pin_code
    
    # Handle changes in number of spots
    current_spots_count = ParkingSpot.query.filter_by(lot_id=lot_id).count()
    
    try:
        # If spots are reduced, check if we can remove them (only remove empty spots)
        if new_number_of_spots < current_spots_count:
            # Get list of all empty spots
            empty_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').all()
            
            # Check if there are enough empty spots to remove
            if len(empty_spots) < (current_spots_count - new_number_of_spots):
                return jsonify({"error": "Cannot reduce the number of spots: not enough empty spots"}), 400
            
            # Remove excess empty spots
            spots_to_remove = empty_spots[:current_spots_count - new_number_of_spots]
            for spot in spots_to_remove:
                db.session.delete(spot)
        
        # If spots are added, create new ones
        elif new_number_of_spots > current_spots_count:
            # Find the highest spot number
            max_spot = db.session.query(db.func.max(ParkingSpot.spot_number)).filter_by(lot_id=lot_id).scalar() or 0
            
            # Create new spots starting from the next number
            for i in range(max_spot + 1, max_spot + 1 + (new_number_of_spots - current_spots_count)):
                spot = ParkingSpot(lot_id=lot_id, spot_number=i, status='A')
                db.session.add(spot)
        
        parking_lot.number_of_spots = new_number_of_spots
        db.session.commit()

        # Clear cached routes (using key_prefix)
        cache.delete('user_parking_lots')
        cache.delete('admin_dashboard')
        cache.delete('admin_parking_lots')
        cache.delete('admin_chart_data')
        
        # Clear memoized functions (using function references)
        cache.delete_memoized(user_dashboard)
        cache.delete_memoized(user_history)
        cache.delete_memoized(user_chart_data)
        
        # Clear user-specific cached routes
        cache.delete(f'user_dashboard_{current_user.id}')
        cache.delete(f'user_chart_data_{current_user.id}')
        cache.delete(f'user_history_{current_user.id}')


        return jsonify({"message": "Parking lot updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating parking lot: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Delete Parking Lot
@app.route('/api/admin/parking-lot/<int:lot_id>', methods=['DELETE'])
@auth_required('token')
@roles_required('admin')
def delete_parking_lot(lot_id):
    parking_lot = ParkingLot.query.get_or_404(lot_id)
    
    # Check if all spots are empty
    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='O').count()
    
    if occupied_spots > 0:
        return jsonify({"error": "Cannot delete parking lot with occupied spots"}), 400
    
    try:
        # Delete the parking lot (cascade will delete associated spots)
        db.session.delete(parking_lot)
        db.session.commit()

        # Clear cached routes (using key_prefix)
        cache.delete('user_parking_lots')
        cache.delete('admin_dashboard')
        cache.delete('admin_parking_lots')
        cache.delete('admin_chart_data')
        
        # Clear memoized functions (using function references)
        cache.delete_memoized(user_dashboard)
        cache.delete_memoized(user_history)
        cache.delete_memoized(user_chart_data)
        
        # Clear user-specific cached routes
        cache.delete(f'user_dashboard_{current_user.id}')
        cache.delete(f'user_chart_data_{current_user.id}')
        cache.delete(f'user_history_{current_user.id}')
        
        return jsonify({"message": "Parking lot deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting parking lot: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Get parking spots for a specific lot and used for charts data as well
@app.route('/api/admin/parking-spots/<int:lot_id>', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def admin_parking_spots(lot_id):
    parking_lot = ParkingLot.query.get_or_404(lot_id)
    parking_spots = ParkingSpot.query.filter_by(lot_id=lot_id).order_by(ParkingSpot.spot_number).all()
    
    # Get current reservations for occupied spots
    spot_data = []
    for spot in parking_spots:
        data = {
            'id': spot.id,
            'spot_number': spot.spot_number,
            'status': spot.status,
            'reservation': None,
            'user': None
        }
        
        if spot.status == 'O':
            reservation = Reservation.query.filter_by(spot_id=spot.id, leaving_timestamp=None).first()
            if reservation:
                user = User.query.get(reservation.user_id)
                data['reservation'] = {
                    'id': reservation.id,
                    'parking_timestamp': reservation.parking_timestamp.isoformat() if reservation.parking_timestamp else None,
                    'duration': str(get_current_time() - reservation.parking_timestamp) if reservation.parking_timestamp else None
                }
                data['user'] = {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username
                } if user else None
        
        spot_data.append(data)
    
    return jsonify({
        'parking_lot': {
            'id': parking_lot.id,
            'location_name': parking_lot.location_name,
            'price': parking_lot.price
        },
        'spots': spot_data
    })

# All users details
@app.route('/api/admin/users', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def admin_users():
    users = User.query.all()
    user_data = []
    
    for user in users:

        # Skip admin users - don't include them in the response
        if any(role.name == 'admin' for role in user.roles):
            continue

        # Get active reservations count
        active_reservations = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).count()
        
        # Get total reservations count
        total_reservations = Reservation.query.filter_by(user_id=user.id).count()
        
        total_spent = db.session.query(db.func.sum(Reservation.parking_cost)).filter(
            Reservation.user_id == user.id,
            Reservation.parking_cost.isnot(None)
        ).scalar() or 0

        # Include role in the response
        role = user.roles[0].name if user.roles else 'user'

        user_data.append({
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'is_blocked': user.is_blocked,
            'role': role,
            'active_reservations': active_reservations,
            'total_reservations': total_reservations,
            'created_at': user.created_at if user.created_at else None,
            'total_spent': round(total_spent, 2)
        })
    
    return jsonify(user_data)

#user details of each user
@app.route('/api/admin/user/<int:user_id>', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def get_user_details(user_id):
    user = User.query.get_or_404(user_id)
    
    # Get user reservations
    reservations = Reservation.query.filter_by(user_id=user_id).all()
    
    reservation_list = []
    for res in reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        
        reservation_list.append({
            'id': res.id,
            'parkingTimestamp': res.parking_timestamp.isoformat() if res.parking_timestamp else None,
            'leavingTimestamp': res.leaving_timestamp.isoformat() if res.leaving_timestamp else None,
            'parkingCost': res.parking_cost,
            'spotNumber': spot.spot_number,
            'parkingLotName': lot.location_name
        })
    
    return jsonify({
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_blocked': user.is_blocked,
            'role': user.roles[0].name if user.roles else 'user',
            'created_at': user.created_at if user.created_at else None
        },
        'reservations': reservation_list
    })

# Block or Unblock User
@app.route('/api/admin/user/block/<int:user_id>', methods=['PUT'])
@auth_required('token')
@roles_required('admin')
def block_user(user_id):
    user = User.query.get_or_404(user_id)
    
    # Check if user has active reservations
    active_reservations = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).count()
    
    if active_reservations > 0:
        return jsonify({"error": "Cannot block a user with active reservations"}), 400
    
    try:
        # Toggle the blocked status
        user.is_blocked = not user.is_blocked
        db.session.commit()
        
        status = "blocked" if user.is_blocked else "unblocked"
        return jsonify({"message": f"User has been {status} successfully"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error blocking/unblocking user: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Delete User
@app.route('/api/admin/user/<int:user_id>', methods=['DELETE'])
@auth_required('token')
@roles_required('admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    
    # Check if user has active reservations
    active_reservations = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).count()
    
    if active_reservations > 0:
        return jsonify({"error": "Cannot delete a user with active reservations"}), 400
    
    try:
        # Delete the user (cascade will delete their reservations)
        db.session.delete(user)
        db.session.commit()

        return jsonify({"message": "User deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting user: {str(e)}")
        return jsonify({"error": str(e)}), 500




# ---------------------USER ROUTES-----------------------------------
# User Dashboard
@app.route('/api/user/dashboard', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=300, key_prefix=lambda: f"user_dashboard_{current_user.id}")
def user_dashboard():
    if not current_user.is_authenticated:
        print("User is not authenticated")
        return jsonify({"error": "Authentication required"}), 401
    # Replace current_user with current_user
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users should use the admin dashboard"}), 400
    
    # Get active reservation if exists
    active_reservation = Reservation.query.filter_by(user_id=current_user.id, leaving_timestamp=None).first()
    
    active_spot = None
    parking_lot = None
    
    if active_reservation:
        active_spot = ParkingSpot.query.get(active_reservation.spot_id)
        parking_lot = ParkingLot.query.get(active_spot.lot_id)
        
        dashboard_data = {
            'active_reservation': {
                'id': active_reservation.id,
                'parking_timestamp': active_reservation.parking_timestamp.isoformat() if active_reservation.parking_timestamp else None,
                'duration': str(get_current_time() - active_reservation.parking_timestamp) if active_reservation.parking_timestamp else None
            },
            'active_spot': {
                'id': active_spot.id,
                'spot_number': active_spot.spot_number
            },
            'parking_lot': {
                'id': parking_lot.id,
                'location_name': parking_lot.location_name,
                'price': parking_lot.price,
                'address': parking_lot.address
            }
        }
    else:
        dashboard_data = {
            'active_reservation': None,
            'active_spot': None,
            'parking_lot': None
        }    
    return jsonify(dashboard_data)

# User Parking Lots
@app.route('/api/user/parking-lots', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=300, key_prefix='user_parking_lots')
def user_parking_lots():
    # Replace current_user with current_user
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users should use admin endpoints"}), 400
    
    # Check if user already has an active reservation
    active_reservation = Reservation.query.filter_by(user_id=current_user.id, leaving_timestamp=None).first()
    
    if active_reservation:
        return jsonify({"error": "You already have an active reservation"}), 400
    
    parking_lots = ParkingLot.query.all()
    lot_data = []
    
    for lot in parking_lots:
        # Get number of available spots
        available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        
        lot_data.append({
            'id': lot.id,
            'location_name': lot.location_name,
            'price': lot.price,
            'address': lot.address,
            'pin_code': lot.pin_code,
            'number_of_spots': lot.number_of_spots,
            'available_spots': available_spots
        })
        
    return jsonify(lot_data)

# Book Parking Spot
@app.route('/api/user/book-spot/<int:lot_id>', methods=['POST'])
@auth_required('token')
def book_spot(lot_id):
    # Replace current_user with current_user
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users cannot book spots"}), 400
    
    # Check if user already has an active reservation
    active_reservation = Reservation.query.filter_by(user_id=current_user.id, leaving_timestamp=None).first()
    
    if active_reservation:
        return jsonify({"error": "You already have an active reservation"}), 400
    
    # Find the first available spot in the lot
    available_spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()
    
    if not available_spot:
        return jsonify({"error": "No available spots in this parking lot"}), 400
    
    try:
        # Mark the spot as occupied
        available_spot.status = 'O'
        
        # Create a new reservation
        reservation = Reservation(
            user_id=current_user.id,
            spot_id=available_spot.id,
            parking_timestamp=get_current_time()
        )
        
        db.session.add(reservation)
        db.session.commit()

        # Clear cached routes (using key_prefix)
        cache.delete('user_parking_lots')
        cache.delete('admin_dashboard')
        cache.delete('admin_parking_lots')
        cache.delete('admin_chart_data')
        
        # Clear memoized functions (using function references)
        cache.delete_memoized(user_dashboard)
        cache.delete_memoized(user_history)
        cache.delete_memoized(user_chart_data)
        
        # Clear user-specific cached routes
        cache.delete(f'user_dashboard_{current_user.id}')
        cache.delete(f'user_chart_data_{current_user.id}')
        cache.delete(f'user_history_{current_user.id}')
        
        return jsonify({
            "message": "Spot booked successfully",
            "reservation_id": reservation.id,
            "spot_number": available_spot.spot_number
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error booking spot: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Release Parking Spot
@app.route('/api/user/release-spot/<int:reservation_id>', methods=['POST'])
@auth_required('token')
def release_spot(reservation_id):
    # Replace current_user with current_user
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users cannot release spots"}), 400
    
    # Get the reservation
    reservation = Reservation.query.get_or_404(reservation_id)
    
    # Verify the reservation belongs to the current user
    if reservation.user_id != current_user.id:
        return jsonify({"error": "Unauthorized action"}), 403
    
    # Verify the reservation is active
    if reservation.leaving_timestamp is not None:
        return jsonify({"error": "This reservation is already completed"}), 400
    
    try:
        # Set the leaving timestamp
        reservation.leaving_timestamp = get_current_time()

        # Calculate the parking duration in hours
        duration_hours = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds() / 3600
        
        # Get the parking lot price
        spot = ParkingSpot.query.get(reservation.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        
        # Calculate the parking cost (price per hour * duration)
        reservation.parking_cost = lot.price * duration_hours
        
        # Mark the spot as available
        spot.status = 'A'
        
        db.session.commit()

        # Clear cached routes (using key_prefix)
        cache.delete('user_parking_lots')
        cache.delete('admin_dashboard')
        cache.delete('admin_parking_lots')
        cache.delete('admin_chart_data')
        
        # Clear memoized functions (using function references)
        cache.delete_memoized(user_dashboard)
        cache.delete_memoized(user_history)
        cache.delete_memoized(user_chart_data)
        
        # Clear user-specific cached routes
        cache.delete(f'user_dashboard_{current_user.id}')
        cache.delete(f'user_chart_data_{current_user.id}')
        cache.delete(f'user_history_{current_user.id}')
        
        return jsonify({
            "message": "Spot released successfully",
            "duration_hours": round(duration_hours, 2),
            "parking_cost": round(reservation.parking_cost, 2)
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error releasing spot: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/user/history', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=300, key_prefix=lambda: f"user_history_{current_user.id}")
def user_history():
    # Replace current_user with current_user
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users should use admin endpoints"}), 400
    
    # Get all user reservations
    reservations = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.parking_timestamp.desc()).all()

    reservation_data = []
    total_spent = 0
    
    for res in reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        
        # Calculate duration and cost
        duration = None
        duration_hours = None
        cost = 0
        
        if res.leaving_timestamp:
            duration = res.leaving_timestamp - res.parking_timestamp
            duration_hours = duration.total_seconds() / 3600
            cost = res.parking_cost
            total_spent += cost
        
        reservation_data.append({
            'id': res.id,
            'parking_timestamp': res.parking_timestamp.isoformat() if res.parking_timestamp else None,
            'leaving_timestamp': res.leaving_timestamp.isoformat() if res.leaving_timestamp else None,
            'duration_hours': round(duration_hours, 2) if duration_hours else None,
            'parking_cost': round(cost, 2),
            'spot': {
                'id': spot.id,
                'spot_number': spot.spot_number
            },
            'lot': {
                'id': lot.id,
                'location_name': lot.location_name,
                'price': lot.price,
                'address': lot.address
            }
        })
        
    return jsonify({
        'reservations': reservation_data,
        'total_spent': round(total_spent, 2)
    })

# User dashboard summary chart data
@app.route('/api/user/chart-data')
@auth_required('token')
@cache.cached(timeout=120, key_prefix=lambda: f"user_chart_data_{current_user.id}")
def user_chart_data():
    try:
        # Get user's completed reservations for chart data
        user_reservations = Reservation.query.filter_by(
            user_id=current_user.id
        ).filter(
            Reservation.leaving_timestamp.isnot(None)
        ).order_by(Reservation.parking_timestamp.desc()).limit(10).all()
        
        # Prepare chart data
        labels = []
        durations = []
        costs = []
        
        for reservation in reversed(user_reservations):  # Reverse to show oldest first
            # Format date for label
            date_label = reservation.parking_timestamp.strftime('%m/%d')
            labels.append(date_label)
            
            # Calculate duration in hours
            if reservation.leaving_timestamp:
                duration = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds() / 3600
                durations.append(round(duration, 2))
                costs.append(float(reservation.parking_cost or 0))
            else:
                durations.append(0)
                costs.append(0)
        
        return jsonify({
            'history': {
                'labels': labels,
                'durations': durations,
                'costs': costs
            }
        })
        
    except Exception as e:
        logger.error(f"Error fetching user chart data: {str(e)}")
        return jsonify({'error': 'Failed to fetch chart data'}), 500

# -----------------------------------------USER CSV EXPORT------------------------------------------
@app.route('/api/user/export-history-csv', methods=['POST'])
@auth_required('token')
def initiate_export_user_history_csv():
    """Initiate CSV export task for user history using Celery"""
    # Check if user is admin
    if any(role.name == 'admin' for role in current_user.roles):
        return jsonify({"error": "Admin users should use admin endpoints"}), 400
    
    try:
        # Check if user has any reservations
        reservation_count = Reservation.query.filter_by(user_id=current_user.id).count()
        if reservation_count == 0:
            return jsonify({"error": "No reservation history found"}), 404
        
        # Start the Celery task
        task = export_user_history_csv.delay(current_user.id)
        
        return jsonify({
            "message": "CSV export initiated successfully",
            "task_id": task.id,
            "status": "PENDING",
            "estimated_records": reservation_count
        }), 202
        
    except Exception as e:
        logger.error(f"Error initiating CSV export: {str(e)}")
        return jsonify({"error": "Failed to initiate export. Please try again later."}), 500

@app.route('/api/user/export-status/<task_id>', methods=['GET'])
@auth_required('token')
def get_export_status(task_id):
    """Get status of CSV export task"""
    try:
        task = export_user_history_csv.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            response = {
                'status': 'PENDING',
                'message': 'Task is waiting to be processed...'
            }
        elif task.state == 'PROGRESS':
            response = {
                'status': 'PROGRESS',
                'message': task.info.get('message', 'Processing...'),
                'progress': task.info.get('progress', 0)
            }
        elif task.state == 'SUCCESS':
            response = {
                'status': 'SUCCESS',
                'message': task.info.get('message', 'Export completed'),
                'filename': task.info.get('filename'),
                'total_records': task.info.get('total_records'),
                'download_url': f'/api/user/download-csv/{task_id}'
            }
        else:
            response = {
                'status': 'FAILURE',
                'message': task.info.get('message', 'Export failed'),
                'error': str(task.info) if task.info else 'Unknown error'
            }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error getting export status: {str(e)}")
        return jsonify({"error": "Failed to get export status"}), 500

@app.route('/api/user/download-csv/<task_id>', methods=['GET'])
@auth_required('token')
def download_csv_file(task_id):
    """Download the generated CSV file"""
    try:
        task = export_user_history_csv.AsyncResult(task_id)
        
        if task.state != 'SUCCESS':
            return jsonify({"error": "Export not completed or failed"}), 400
        
        file_path = task.info.get('file_path')
        filename = task.info.get('filename')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({"error": "Export file not found"}), 404
        
        # Read and return file
        with open(file_path, 'r', encoding='utf-8') as f:
            csv_content = f.read()
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        logger.error(f"Error downloading CSV: {str(e)}")
        return jsonify({"error": "Failed to download file"}), 500
    
# CACHE PERFORMANCE TEST ROUTE
# @app.route('/api/test/cache-performance', methods=['GET'])
# def test_cache_performance():
#     """Test cache performance"""
#     import time
#     # Test database query time
#     start = time.time()
#     lots = ParkingLot.query.all()
#     db_time = (time.time() - start) * 1000
    
#     # Test cached query time (should be much faster on second call)
#     return jsonify({
#         "db_query_time_ms": round(db_time, 2),
#         "cache_info": {
#             "type": "Flask-Caching with Redis",
#             "location": f"redis://localhost:6380/1"
#         },
#         "tip": "Call the same API twice to see cache performance difference"
#     })

# from backend.tasks.daily_reminder import send_daily_reminders
# from backend.tasks.monthly_report import send_monthly_reports

# @app.route('/api/test/daily-reminder', methods=['GET'])
# def test_daily_reminder():
#     from backend.tasks.daily_reminder import send_daily_reminders
#     task = send_daily_reminders.delay()
#     return jsonify({"message": "Daily reminder task triggered", "task_id": task.id})


# @app.route('/api/test/monthly-report', methods=['GET'])
# def test_monthly_report():
#     from backend.tasks.monthly_report import send_monthly_reports
#     task = send_monthly_reports.delay()
#     return jsonify({"message": "Monthly report task triggered", "task_id": task.id})
