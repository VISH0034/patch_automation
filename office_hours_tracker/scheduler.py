import logging
from datetime import datetime
from threading import Thread
import time
from microsoft_graph import graph_client
from data_manager import data_manager

logger = logging.getLogger(__name__)

class TeamsDataSyncScheduler:
    def __init__(self):
        self.running = False
        self.sync_interval = 3600  # 1 hour in seconds
    
    def sync_teams_data(self):
        """Sync Teams meeting data and create time entries for known customers"""
        try:
            logger.info("Starting Teams data sync...")
            
            # Get recent meetings from Graph API
            meetings = graph_client.get_calendar_events(days_back=7)
            
            if not meetings:
                logger.info("No Teams meetings found")
                return
            
            # Get all customers for email matching
            customers = data_manager.get_customers()
            customer_emails = {customer.email.lower(): customer for customer in customers}
            
            processed_count = 0
            
            for meeting in meetings:
                # Check if meeting is already processed
                existing_meetings = data_manager.get_teams_meetings()
                if any(m.id == meeting.id for m in existing_meetings):
                    continue
                
                # Find customer based on attendees
                customer_match = None
                for attendee_email in meeting.attendees:
                    if attendee_email.lower() in customer_emails:
                        customer_match = customer_emails[attendee_email.lower()]
                        meeting.customer_email = attendee_email
                        break
                
                # Save the meeting data
                data_manager.save_teams_meeting(meeting)
                
                # If we found a customer match, create a time entry
                if customer_match:
                    # Check if time entry already exists for this meeting
                    existing_entries = data_manager.get_time_entries(customer_match.id)
                    meeting_exists = any(entry.teams_meeting_id == meeting.id for entry in existing_entries)
                    
                    if not meeting_exists:
                        data_manager.create_time_entry(
                            customer_id=customer_match.id,
                            start_time=meeting.start_time,
                            end_time=meeting.end_time,
                            entry_type='teams',
                            description=f"Teams Meeting: {meeting.subject}",
                            teams_meeting_id=meeting.id
                        )
                        
                        data_manager.mark_meeting_processed(meeting.id)
                        processed_count += 1
                        logger.info(f"Created time entry for customer {customer_match.name} from Teams meeting")
            
            logger.info(f"Teams data sync completed. Processed {processed_count} new meetings.")
            
        except Exception as e:
            logger.error(f"Error during Teams data sync: {e}")
    
    def run_scheduler(self):
        """Run the scheduler in a loop"""
        self.running = True
        logger.info("Teams data sync scheduler started")
        
        # Initial sync
        self.sync_teams_data()
        
        while self.running:
            try:
                time.sleep(self.sync_interval)
                if self.running:  # Check again in case stop was called during sleep
                    self.sync_teams_data()
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(60)  # Wait a minute before retrying
    
    def start(self):
        """Start the scheduler in a background thread"""
        if not self.running:
            thread = Thread(target=self.run_scheduler, daemon=True)
            thread.start()
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False

# Global scheduler instance
scheduler = TeamsDataSyncScheduler()

def start_scheduler():
    """Start the Teams data sync scheduler"""
    scheduler.start()
