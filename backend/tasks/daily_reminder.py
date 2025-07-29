from flask_mail import Message, Mail
from app import celery
from flask import current_app
from backend.models import db, User, Reservation, ParkingLot, ParkingSpot
from backend.utils import get_current_time
from datetime import timedelta
from sqlalchemy import desc

@celery.task
def send_daily_reminders():
    app = current_app._get_current_object()
    mail = Mail(app)
    
    with app.app_context():
        today = get_current_time()
        print(f"Starting daily reminders at {today.strftime('%Y-%m-%d %H:%M')}")
        
        total_sent = 0
        
#----------------------------Message type 1: Users who haven't visited recently-------------------------------------------
        inactive_users_reminded = 0
        # Define "recently" as last 24 hours (for testing can change to 2 minutes)
        recent_threshold = today - timedelta(hours=24)
        
        # Get all users who have made at least one reservation
        users_with_history = db.session.query(User).join(Reservation).group_by(User.id).all()
        print(f"Found {len(users_with_history)} users with parking history")
        
        for user in users_with_history:
            try:
                # Check if user has active reservations
                has_active = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).first()
                if has_active:
                    print(f"Skipping {user.email} - has active reservation (ID: {has_active.id})")
                    continue
                
                # Check their last reservation
                latest_reservation = Reservation.query.filter_by(user_id=user.id).order_by(
                    desc(Reservation.parking_timestamp)).first()
                
                if latest_reservation and latest_reservation.parking_timestamp < recent_threshold:
                    # This user hasn't visited recently - send reminder
                    time_since_visit = today - latest_reservation.parking_timestamp
                    minutes_since_visit = time_since_visit.total_seconds() / 60
                    
                    print(f"Sending inactive reminder to {user.email} (last visit: {minutes_since_visit:.1f} minutes ago)")
                    
                    msg = Message(
                        subject="Don't Forget About Us - Special Parking Offers!",
                        recipients=[user.email],
                        body=f"""Hello {user.username},

It's been {minutes_since_visit:.1f} minutes since your last visit on {latest_reservation.parking_timestamp.strftime('%B %d, %Y at %H:%M')}.

WHY COME BACK?
• Convenient parking locations
• Competitive pricing
• Easy booking system
• Secure parking spots

WHAT'S NEW:
• Enhanced user experience
• Faster booking process
• More payment options

Book your next parking spot today and experience the convenience you've been missing!

Best regards,
Parking Management Team
"""
                    )
                    mail.send(msg)
                    inactive_users_reminded += 1
                    total_sent += 1
                    print(f"Inactive user reminder sent to {user.email}")
                    
            except Exception as e:
                print(f"Failed to process inactive user {user.email}: {str(e)}")

# ----------------------------Message type 2: New parking lots created by admin-------------------------------------------
        new_lot_notifications = 0
        # Check for new lots created in the last 24 hours
        yesterday = today - timedelta(days=1)  # Use timedelta with today from utils
        new_lots = ParkingLot.query.filter(ParkingLot.created_at >= yesterday).all()
        
        print(f" Found {len(new_lots)} new parking lots created in last 24 hours")
        
        if new_lots:
            # Send to ALL users (not just those with history)
            all_users = User.query.filter(User.roles.any(name='user')).all()  # Only regular users, not admin
            
            for user in all_users:
                try:
                    new_lots_list = "\n".join([f"• {lot.location_name} - {lot.address}" for lot in new_lots])
                    
                    msg = Message(
                        subject="New Parking Locations Now Available!",
                        recipients=[user.email],
                        body=f"""Hello {user.username},

Great news! We've added {len(new_lots)} new parking location(s):

{new_lots_list}

NEW FEATURES:
• More convenient locations
• Competitive pricing
• Easy online booking
• Secure parking spots

Book your spot today and enjoy hassle-free parking!

Best regards,
Parking Management Team
"""
                    )
                    mail.send(msg)
                    new_lot_notifications += 1
                    total_sent += 1
                    print(f"New lot notification sent to {user.email}")
                except Exception as e:
                    print(f"Failed to send new lot notification to {user.email}: {str(e)}")

# ----------------------------Message type 3: Active parking reminders-------------------------------------------
        active_parking_reminders = 0
        active_reservations = Reservation.query.filter_by(leaving_timestamp=None).all()
        
        print(f"Found {len(active_reservations)} active parking sessions")
        
        for reservation in active_reservations:
            try:
                user = User.query.get(reservation.user_id)
                spot = ParkingSpot.query.get(reservation.spot_id)
                lot = ParkingLot.query.get(spot.lot_id)
                
                # Calculate how long they've been parked
                duration = (today - reservation.parking_timestamp).total_seconds() / 3600
                
                msg = Message(
                    subject="Active Parking Session Reminder",
                    recipients=[user.email],
                    body=f"""Hello {user.username},

This is a friendly reminder about your active parking session:

Location: {lot.location_name}
Spot: #{spot.spot_number}
Started: {reservation.parking_timestamp.strftime('%H:%M on %B %d, %Y')}
Duration: {duration:.1f} hours

Don't forget to release your spot when you're done!

Best regards,
Parking Management Team
"""
                )
                mail.send(msg)
                active_parking_reminders += 1
                total_sent += 1
                print(f"Active parking reminder sent to {user.email}")
            except Exception as e:
                print(f"Failed to send active parking reminder: {str(e)}")
        
#-----------------------Summary message for terminal output-------------------------------------------
        summary_message = f"""Daily Reminder Summary:
Total emails sent: {total_sent}
Inactive users reminded: {inactive_users_reminded}
New lot notifications: {new_lot_notifications}
Active parking reminders: {active_parking_reminders}
"""
        
        print(summary_message)
        
        return {
            "status": "success",
            "message": f"Daily reminders completed - {total_sent} emails sent",
            "details": {
                "total_sent": total_sent,
                "inactive_users": inactive_users_reminded,
                "new_lot_notifications": new_lot_notifications,
                "active_parking_reminders": active_parking_reminders
            }
        }