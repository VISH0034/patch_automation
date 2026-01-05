import json
import os
import uuid
from typing import List, Optional, Dict
from datetime import datetime
from models import Customer, TimeEntry, TeamsMeeting

class DataManager:
    def __init__(self):
        self.data_dir = 'data'
        self.customers_file = os.path.join(self.data_dir, 'customers.json')
        self.time_entries_file = os.path.join(self.data_dir, 'time_entries.json')
        self.teams_meetings_file = os.path.join(self.data_dir, 'teams_meetings.json')
        
        # Create data directory if it doesn't exist
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._init_files()
    
    def _init_files(self):
        """Initialize JSON files with empty arrays if they don't exist"""
        for file_path in [self.customers_file, self.time_entries_file, self.teams_meetings_file]:
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    def _load_json(self, file_path: str) -> List[Dict]:
        """Load data from JSON file"""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_json(self, file_path: str, data: List[Dict]):
        """Save data to JSON file"""
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    # Customer methods
    def get_customers(self) -> List[Customer]:
        """Get all customers"""
        data = self._load_json(self.customers_file)
        return [Customer.from_dict(item) for item in data]
    
    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Get customer by ID"""
        customers = self.get_customers()
        for customer in customers:
            if customer.id == customer_id:
                return customer
        return None
    
    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """Get customer by email"""
        customers = self.get_customers()
        for customer in customers:
            if customer.email.lower() == email.lower():
                return customer
        return None
    
    def create_customer(self, name: str, email: str, company: str = "") -> Customer:
        """Create a new customer"""
        customer = Customer(
            id=str(uuid.uuid4()),
            name=name,
            email=email,
            company=company
        )
        
        customers_data = self._load_json(self.customers_file)
        customers_data.append(customer.to_dict())
        self._save_json(self.customers_file, customers_data)
        
        return customer
    
    def update_customer(self, customer_id: str, name: str = None, email: str = None, company: str = None) -> Optional[Customer]:
        """Update an existing customer"""
        customers_data = self._load_json(self.customers_file)
        
        for i, customer_dict in enumerate(customers_data):
            if customer_dict['id'] == customer_id:
                if name is not None:
                    customer_dict['name'] = name
                if email is not None:
                    customer_dict['email'] = email
                if company is not None:
                    customer_dict['company'] = company
                
                customers_data[i] = customer_dict
                self._save_json(self.customers_file, customers_data)
                return Customer.from_dict(customer_dict)
        
        return None
    
    def delete_customer(self, customer_id: str) -> bool:
        """Delete a customer"""
        customers_data = self._load_json(self.customers_file)
        original_length = len(customers_data)
        
        customers_data = [c for c in customers_data if c['id'] != customer_id]
        
        if len(customers_data) < original_length:
            self._save_json(self.customers_file, customers_data)
            return True
        return False
    
    # Time Entry methods
    def get_time_entries(self, customer_id: str = None) -> List[TimeEntry]:
        """Get time entries, optionally filtered by customer"""
        data = self._load_json(self.time_entries_file)
        entries = [TimeEntry.from_dict(item) for item in data]
        
        if customer_id:
            entries = [entry for entry in entries if entry.customer_id == customer_id]
        
        return sorted(entries, key=lambda x: x.start_time, reverse=True)
    
    def create_time_entry(self, customer_id: str, start_time: str, end_time: str,
                         entry_type: str = 'manual', description: str = "",
                         teams_meeting_id: str = None) -> TimeEntry:
        """Create a new time entry"""
        # Calculate duration
        start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        duration_minutes = int((end_dt - start_dt).total_seconds() / 60)
        
        time_entry = TimeEntry(
            id=str(uuid.uuid4()),
            customer_id=customer_id,
            start_time=start_time,
            end_time=end_time,
            duration_minutes=duration_minutes,
            entry_type=entry_type,
            description=description,
            teams_meeting_id=teams_meeting_id
        )
        
        entries_data = self._load_json(self.time_entries_file)
        entries_data.append(time_entry.to_dict())
        self._save_json(self.time_entries_file, entries_data)
        
        return time_entry
    
    def delete_time_entry(self, entry_id: str) -> bool:
        """Delete a time entry"""
        entries_data = self._load_json(self.time_entries_file)
        original_length = len(entries_data)
        
        entries_data = [e for e in entries_data if e['id'] != entry_id]
        
        if len(entries_data) < original_length:
            self._save_json(self.time_entries_file, entries_data)
            return True
        return False
    
    # Teams Meeting methods
    def get_teams_meetings(self, processed: bool = None) -> List[TeamsMeeting]:
        """Get Teams meetings, optionally filtered by processed status"""
        data = self._load_json(self.teams_meetings_file)
        meetings = [TeamsMeeting.from_dict(item) for item in data]
        
        if processed is not None:
            meetings = [meeting for meeting in meetings if meeting.processed == processed]
        
        return sorted(meetings, key=lambda x: x.start_time, reverse=True)
    
    def save_teams_meeting(self, meeting: TeamsMeeting):
        """Save a Teams meeting"""
        meetings_data = self._load_json(self.teams_meetings_file)
        
        # Check if meeting already exists
        for i, meeting_dict in enumerate(meetings_data):
            if meeting_dict['id'] == meeting.id:
                meetings_data[i] = meeting.to_dict()
                self._save_json(self.teams_meetings_file, meetings_data)
                return
        
        # Add new meeting
        meetings_data.append(meeting.to_dict())
        self._save_json(self.teams_meetings_file, meetings_data)
    
    def mark_meeting_processed(self, meeting_id: str):
        """Mark a Teams meeting as processed"""
        meetings_data = self._load_json(self.teams_meetings_file)
        
        for i, meeting_dict in enumerate(meetings_data):
            if meeting_dict['id'] == meeting_id:
                meeting_dict['processed'] = True
                meetings_data[i] = meeting_dict
                self._save_json(self.teams_meetings_file, meetings_data)
                break

# Global instance
data_manager = DataManager()
