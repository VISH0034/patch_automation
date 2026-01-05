from datetime import datetime
from typing import Dict, List, Optional

class Customer:
    def __init__(self, id: str, name: str, email: str, company: str = "", created_at: str = None):
        self.id = id
        self.name = name
        self.email = email
        self.company = company
        self.created_at = created_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'company': self.company,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(**data)

class TimeEntry:
    def __init__(self, id: str, customer_id: str, start_time: str, end_time: str, 
                 duration_minutes: int, entry_type: str, description: str = "", 
                 teams_meeting_id: str = None, created_at: str = None):
        self.id = id
        self.customer_id = customer_id
        self.start_time = start_time
        self.end_time = end_time
        self.duration_minutes = duration_minutes
        self.entry_type = entry_type  # 'manual' or 'teams'
        self.description = description
        self.teams_meeting_id = teams_meeting_id
        self.created_at = created_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_minutes': self.duration_minutes,
            'entry_type': self.entry_type,
            'description': self.description,
            'teams_meeting_id': self.teams_meeting_id,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(**data)

class TeamsMeeting:
    def __init__(self, id: str, subject: str, start_time: str, end_time: str,
                 duration_minutes: int, organizer_email: str, attendees: List[str],
                 customer_email: str = None, processed: bool = False):
        self.id = id
        self.subject = subject
        self.start_time = start_time
        self.end_time = end_time
        self.duration_minutes = duration_minutes
        self.organizer_email = organizer_email
        self.attendees = attendees
        self.customer_email = customer_email
        self.processed = processed
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'subject': self.subject,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_minutes': self.duration_minutes,
            'organizer_email': self.organizer_email,
            'attendees': self.attendees,
            'customer_email': self.customer_email,
            'processed': self.processed
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        return cls(**data)
