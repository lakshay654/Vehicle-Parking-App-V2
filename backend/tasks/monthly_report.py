from flask_mail import Message, Mail
from flask import current_app
from app import celery
from backend.models import User, Reservation, ParkingLot, ParkingSpot
from backend.utils import get_current_time

@celery.task
def send_monthly_reports():
    app = current_app._get_current_object()
    mail = Mail(app)
    
    with app.app_context():
        # Get all users with at least one reservation
        users_with_reservations = User.query.join(Reservation).group_by(User.id).all()
        
        # (Previous Month Logic):
        # if today.month == 1:
        #     # If current month is January, previous month is December of last year
        #     previous_month_start = today.replace(year=today.year - 1, month=12, day=1, hour=0, minute=0, second=0, microsecond=0)
        #     current_month_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        # else:
        #     # Previous month in same year
        #     previous_month_start = today.replace(month=today.month - 1, day=1, hour=0, minute=0, second=0, microsecond=0)
        #     current_month_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        # # Update variable names for clarity
        # month_start = previous_month_start
        # month_end = current_month_start
        # month_name = previous_month_start.strftime("%B %Y")        

        # For testing purposes, let's use current month instead of previous month
        today = get_current_time()  
        
        # CHANGE: Use current month for testing, can change this back to previous month later
        current_month_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if today.month == 12:
            next_month_start = today.replace(year=today.year + 1, month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            next_month_start = today.replace(month=today.month + 1, day=1, hour=0, minute=0, second=0, microsecond=0)
        
        month_name = current_month_start.strftime("%B %Y")
        sent_count = 0
        
        print(f"Processing monthly reports for {month_name}")
        print(f"Date range: {current_month_start} to {next_month_start}")
        print(f"Found {len(users_with_reservations)} users with reservations")
        
        for user in users_with_reservations:
            # Get reservations from current month (for testing)
            month_reservations = Reservation.query.filter(
                Reservation.user_id == user.id,
                Reservation.parking_timestamp >= current_month_start,
                Reservation.parking_timestamp < next_month_start
            ).all()
            
            print(f"User {user.email} has {len(month_reservations)} reservations in {month_name}")
            
            if not month_reservations:
                print(f"Skipping {user.email} - no reservations in {month_name}")
                continue  # Skip if no reservations this month
            
            # Calculate detailed statistics
            total_duration = 0
            total_cost = 0
            spot_usage = {}
            lot_visits = {}
            completed_sessions = 0
            ongoing_sessions = 0
            
            for res in month_reservations:
                # Track spot usage
                spot_usage[res.spot_id] = spot_usage.get(res.spot_id, 0) + 1
                
                if res.leaving_timestamp:
                    # Completed session
                    completed_sessions += 1
                    duration = (res.leaving_timestamp - res.parking_timestamp).total_seconds() / 3600
                    total_duration += duration
                    total_cost += res.parking_cost if res.parking_cost else 0
                    
                    # Track lot visits
                    spot = ParkingSpot.query.get(res.spot_id)
                    lot_id = spot.lot_id
                    lot_visits[lot_id] = lot_visits.get(lot_id, 0) + 1
                else:
                    # Ongoing session
                    ongoing_sessions += 1
            
            # Find favorite (most visited) lot
            favorite_lot_name = "N/A"
            if lot_visits:
                favorite_lot_id = max(lot_visits, key=lot_visits.get)
                favorite_lot = ParkingLot.query.get(favorite_lot_id)
                favorite_lot_name = favorite_lot.location_name
            
            # Find most used spot
            most_used_spot_info = "N/A"
            if spot_usage:
                most_used_spot_id = max(spot_usage, key=spot_usage.get)
                most_used_spot = ParkingSpot.query.get(most_used_spot_id)
                spot_lot = ParkingLot.query.get(most_used_spot.lot_id)
                most_used_spot_info = f"Spot #{most_used_spot.spot_number} at {spot_lot.location_name}"
            
            # Calculate average session duration
            avg_duration = total_duration / completed_sessions if completed_sessions > 0 else 0
            
            try:
                # Create detailed monthly report
                email_body = f"""Hello {user.username},

Here's your comprehensive parking summary for {month_name}:

MONTHLY STATISTICS:
• Total parking sessions: {len(month_reservations)}
• Completed sessions: {completed_sessions}
• Sessions in progress: {ongoing_sessions}
• Total time parked: {total_duration:.2f} hours
• Average session duration: {avg_duration:.2f} hours
• Total amount spent: ₹{total_cost:.2f}

LOCATION PREFERENCES:
• Favorite parking lot: {favorite_lot_name}
• Most used spot: {most_used_spot_info}
• Unique spots used: {len(spot_usage)}

INSIGHTS:
• You saved time by using our parking system!
• Your most frequent visits were to {favorite_lot_name}
• Average cost per hour: ₹{(total_cost/total_duration):.2f} (when parked)

Thank you for choosing our Parking Management System!
We appreciate your continued trust in our services.

Best regards,
Parking Management Team
"""

                msg = Message(
                    subject=f"Your Parking Summary for {month_name}",
                    recipients=[user.email],
                    body=email_body
                )
                mail.send(msg)
                sent_count += 1
                print(f"Monthly report sent successfully to {user.email}")
            except Exception as e:
                print(f"Failed to send monthly report to {user.email}: {str(e)}")
        
        return {"status": "success", "message": f"Sent {sent_count} monthly reports for {month_name}"}