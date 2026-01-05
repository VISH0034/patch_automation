import os
import requests
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from models import TeamsMeeting

logger = logging.getLogger(__name__)

class MicrosoftGraphClient:
    def __init__(self):
        self.client_id = os.getenv("MICROSOFT_CLIENT_ID", "")
        self.client_secret = os.getenv("MICROSOFT_CLIENT_SECRET", "")
        self.tenant_id = os.getenv("MICROSOFT_TENANT_ID", "")
        self.user_email = os.getenv("MICROSOFT_USER_EMAIL", "")
        
        self.access_token = None
        self.token_expires_at = None
        
        # Microsoft Graph API URLs
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.graph_url = "https://graph.microsoft.com/v1.0"
    
    def _get_access_token(self) -> bool:
        """Get access token using client credentials flow"""
        if not all([self.client_id, self.client_secret, self.tenant_id]):
            logger.error("Missing Microsoft Graph API credentials")
            return False
        
        # Check if current token is still valid
        if self.access_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at - timedelta(minutes=5):
                return True
        
        url = f"{self.authority}/oauth2/v2.0/token"
        
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'https://graph.microsoft.com/.default',
            'grant_type': 'client_credentials'
        }
        
        try:
            response = requests.post(url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data['access_token']
            expires_in = token_data.get('expires_in', 3600)
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
            
            logger.info("Successfully obtained Microsoft Graph access token")
            return True
            
        except requests.RequestException as e:
            logger.error(f"Failed to get access token: {e}")
            return False
    
    def _make_graph_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make a request to Microsoft Graph API"""
        if not self._get_access_token():
            return None
        
        url = f"{self.graph_url}{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.get(url, headers=headers, params=params or {})
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Graph API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response content: {e.response.text}")
            return None
    
    def get_calendar_events(self, days_back: int = 7) -> List[TeamsMeeting]:
        """Get calendar events from the past N days"""
        if not self.user_email:
            logger.error("No user email configured for calendar access")
            return []
        
        # Calculate date range
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days_back)
        
        # Format dates for Graph API
        start_time_str = start_time.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        end_time_str = end_time.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        
        endpoint = f"/users/{self.user_email}/calendar/events"
        params = {
            '$filter': f"start/dateTime ge '{start_time_str}' and end/dateTime le '{end_time_str}'",
            '$select': 'id,subject,start,end,organizer,attendees,onlineMeeting,isOnlineMeeting',
            '$orderby': 'start/dateTime desc',
            '$top': 100
        }
        
        response_data = self._make_graph_request(endpoint, params)
        if not response_data or 'value' not in response_data:
            return []
        
        meetings = []
        for event in response_data['value']:
            # Only process online meetings (Teams meetings)
            if not event.get('isOnlineMeeting', False):
                continue
            
            try:
                # Extract meeting details
                start_time = event['start']['dateTime']
                end_time = event['end']['dateTime']
                
                # Calculate duration
                start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                duration_minutes = int((end_dt - start_dt).total_seconds() / 60)
                
                # Extract attendees
                attendees = []
                if 'attendees' in event and event['attendees']:
                    for attendee in event['attendees']:
                        if 'emailAddress' in attendee and 'address' in attendee['emailAddress']:
                            attendees.append(attendee['emailAddress']['address'])
                
                # Extract organizer email
                organizer_email = ""
                if 'organizer' in event and 'emailAddress' in event['organizer']:
                    organizer_email = event['organizer']['emailAddress'].get('address', '')
                
                meeting = TeamsMeeting(
                    id=event['id'],
                    subject=event.get('subject', 'No Subject'),
                    start_time=start_time,
                    end_time=end_time,
                    duration_minutes=duration_minutes,
                    organizer_email=organizer_email,
                    attendees=attendees
                )
                
                meetings.append(meeting)
                
            except (KeyError, ValueError) as e:
                logger.error(f"Error parsing meeting data: {e}")
                continue
        
        logger.info(f"Retrieved {len(meetings)} Teams meetings from Graph API")
        return meetings
    
    def test_connection(self) -> bool:
        """Test the connection to Microsoft Graph API"""
        if not self._get_access_token():
            return False
        
        # Try to get user profile
        response_data = self._make_graph_request(f"/users/{self.user_email}")
        return response_data is not None

# Global instance
graph_client = MicrosoftGraphClient()
