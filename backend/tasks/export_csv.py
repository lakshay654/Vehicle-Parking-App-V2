from flask import current_app
from flask_mail import Message, Mail
from app import celery
from backend.models import  User, Reservation, ParkingLot, ParkingSpot
from backend.utils import get_current_time
import csv
import os

@celery.task(bind=True)
def export_user_history_csv(self, user_id):

    app = current_app._get_current_object()
    with app.app_context():
        try:
            # Update task status
            self.update_state(state='PROGRESS', meta={'message': 'Starting CSV export...'})
            
            # Get user
            user = User.query.get(user_id)
            if not user:
                raise Exception("User not found")
            
            # Get all user reservations
            reservations = Reservation.query.filter_by(user_id=user_id).order_by(
                Reservation.parking_timestamp.desc()).all()
            
            if not reservations:
                raise Exception("No reservation history found")
            
            # Update task status
            self.update_state(state='PROGRESS', meta={'message': f'Processing {len(reservations)} reservations...'})
            
            # Create exports directory if it doesn't exist
            exports_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'exports')
            os.makedirs(exports_dir, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = get_current_time().strftime('%Y%m%d_%H%M%S')
            filename = f"parking_history_{user.username}_{timestamp}.csv"
            file_path = os.path.join(exports_dir, filename)
            
            # Create CSV content
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write comprehensive header
                writer.writerow([
                    'Reservation_ID', 'Date', 'Parking_Lot', 'Lot_Address', 
                    'Spot_ID', 'Spot_Number', 'Entry_Time', 'Exit_Time', 
                    'Duration_Hours', 'Hourly_Rate', 'Total_Cost', 'Status', 'Remarks'
                ])
                
                # Update task status
                self.update_state(state='PROGRESS', meta={'message': 'Writing CSV data...'})
                
                # Write data rows
                for res in reservations:
                    spot = ParkingSpot.query.get(res.spot_id)
                    lot = ParkingLot.query.get(spot.lot_id)
                    
                    entry_time = res.parking_timestamp
                    exit_time = res.leaving_timestamp
                    
                    # Calculate duration and status
                    if exit_time:
                        duration = (exit_time - entry_time).total_seconds() / 3600
                        duration_str = f"{duration:.2f}"
                        status = "Completed"
                        remarks = f"Session completed normally"
                        cost = res.parking_cost if res.parking_cost else 0
                        exit_time_str = exit_time.strftime('%H:%M:%S')
                    else:
                        # Calculate current duration for ongoing sessions
                        current_time = get_current_time()
                        duration = (current_time - entry_time).total_seconds() / 3600
                        duration_str = f"{duration:.2f} (ongoing)"
                        status = "In Progress"
                        remarks = f"Session started on {entry_time.strftime('%Y-%m-%d %H:%M')}, still ongoing"
                        cost = "Pending"
                        exit_time_str = "In Progress"
                    
                    writer.writerow([
                        res.id,  # Reservation ID
                        entry_time.strftime('%Y-%m-%d'),  # Date
                        lot.location_name,  # Parking Lot
                        lot.address,  # Lot Address
                        res.spot_id,  # Spot ID
                        spot.spot_number,  # Spot Number
                        entry_time.strftime('%H:%M:%S'),  # Entry Time
                        exit_time_str,  # Exit Time
                        duration_str,  # Duration Hours
                        f"Rs. {lot.price}",  # Hourly Rate
                        f"Rs. {cost:.2f}" if cost != "Pending" else cost,  # Total Cost
                        status,  # Status
                        remarks  # Remarks
                    ])
            
            msg = Message(
                subject="Your Parking History Exported Successfully",
                sender=app.config['MAIL_DEFAULT_SENDER'],
                recipients=[user.email],
                body=f"Hello {user.username},\n\nYour parking history CSV export is completed successfully. \nThank you!"
            )
            # Attach the CSV file
            with app.open_resource(file_path) as f:
                msg.attach(
                    filename=filename,
                    content_type='text/csv',
                    data=f.read()
                )

            mail = Mail(app)
            mail.send(msg)
            
            # Final task status update
            return {
                'status': 'SUCCESS',
                'message': 'CSV export completed successfully',
                'file_path': file_path,
                'filename': filename,
                'total_records': len(reservations)
            }
            
        except Exception as e:
            # Update task status with error
            self.update_state(
                state='FAILURE',
                meta={'message': f'Export failed: {str(e)}'}
            )
            raise Exception(f"CSV export failed: {str(e)}")