# Office Hours Tracker

A Flask-based time tracking application designed to monitor office hours and client meetings with Microsoft Teams integration.

## Features

- **Customer Management**: Add, edit, and manage customer information
- **Time Tracking**: Manual time entry logging with start/end times
- **Teams Integration**: Automatic synchronization with Microsoft Teams meetings
- **Dashboard Analytics**: Visual charts showing time distribution and trends
- **Reports & Export**: Comprehensive reporting with CSV export functionality
- **Responsive UI**: Bootstrap dark theme with mobile-friendly design

## Installation

1. **Install Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Environment Variables**
   
   Create a `.env` file in the root directory:
   ```env
   SESSION_SECRET=your-secret-key-here
   MICROSOFT_CLIENT_ID=your-microsoft-client-id
   MICROSOFT_CLIENT_SECRET=your-microsoft-client-secret
   MICROSOFT_TENANT_ID=your-microsoft-tenant-id
   MICROSOFT_USER_EMAIL=your-microsoft-user-email
   ```

4. **Run the Application**
   ```bash
   python main.py
   ```

   The application will be available at `http://localhost:5000`

## Microsoft Teams Integration Setup

To enable Teams integration, you need to register an application in Azure AD:

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to "Azure Active Directory" > "App registrations"
3. Click "New registration"
4. Set the application name and configure permissions:
   - `Calendars.Read` - To read calendar events
   - `User.Read` - To read user profile
5. Generate a client secret
6. Update your `.env` file with the credentials

## Project Structure

```
office_hours_tracker/
├── app.py                 # Main Flask application
├── main.py               # Application entry point
├── models.py             # Data models (Customer, TimeEntry, TeamsMeeting)
├── data_manager.py       # Data persistence layer
├── routes.py             # Web routes and API endpoints
├── microsoft_graph.py    # Teams/Graph API integration
├── scheduler.py          # Background sync scheduler
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── customers.html
│   ├── time_entries.html
│   └── reports.html
├── static/js/            # JavaScript files
│   ├── app.js
│   └── charts.js
├── data/                 # JSON data storage
│   ├── customers.json
│   ├── time_entries.json
│   └── teams_meetings.json
└── requirements.txt      # Python dependencies
```

## Usage

### Adding Customers
1. Navigate to "Customers" page
2. Click "Add Customer"
3. Fill in customer details (name, email, company)
4. Save the customer

### Logging Time Manually
1. Go to "Time Entries" page
2. Click "Add Time Entry"
3. Select customer, set start/end times
4. Add optional description
5. Save the entry

### Teams Integration
- The app automatically syncs with Teams meetings every hour
- Meetings with known customer email addresses are converted to time entries
- Use "Teams" dropdown to manually sync or test connection

### Viewing Reports
1. Navigate to "Reports" page
2. View customer summaries and charts
3. Export data as CSV using "Export CSV" button

## Development

The application uses:
- **Flask** - Web framework
- **Chart.js** - Data visualization
- **Bootstrap 5** - UI framework
- **Microsoft Graph API** - Teams integration

## Deployment

For production deployment:
1. Set strong `SESSION_SECRET`
2. Configure proper Microsoft Azure AD application
3. Use a production WSGI server like Gunicorn
4. Consider using a proper database instead of JSON files

## License

This project is open source and available under the MIT License.