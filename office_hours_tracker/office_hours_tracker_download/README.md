# Office Hours Tracker

A Flask-based web application for tracking time entries and managing customers for office hours or consulting services.

## Features

- **Dashboard**: Overview with summary statistics and quick actions
- **Customer Management**: Add, edit, and delete customers with contact information
- **Time Entry Tracking**: Log daily hours worked per customer with descriptions
- **Reports**: Generate filtered reports by date range and customer
- **Responsive UI**: Dark-themed Bootstrap interface with mobile support
- **Data Export**: Export reports to CSV format

## Requirements

- Python 3.11+
- Flask and related dependencies (see pyproject.toml)

## Installation

1. **Clone or extract the application files**

2. **Install dependencies**:
   ```bash
   pip install flask flask-sqlalchemy flask-wtf gunicorn psycopg2-binary
   ```

3. **Set environment variables** (optional):
   ```bash
   export SESSION_SECRET="your-secret-key-here"
   export DATABASE_URL="sqlite:///office_hours.db"  # Default uses SQLite
   ```

## Running the Application

### Option 1: Development Server
```bash
python main.py
```

### Option 2: Production with Gunicorn
```bash
gunicorn --bind 0.0.0.0:5000 --reuse-port --reload main:app
```

The application will be available at `http://localhost:5000`

## Usage

1. **Add Customers**: Start by adding customers with their contact information
2. **Log Time Entries**: Add daily time entries for each customer
3. **View Entries**: Browse all time entries with pagination and search
4. **Generate Reports**: Create filtered reports by date range and customer
5. **Export Data**: Download reports as CSV files

## Database

The application uses SQLite by default, creating a local `office_hours.db` file. You can configure a different database by setting the `DATABASE_URL` environment variable.

### Database Schema

- **Customer**: Stores customer information (name, company, email, phone)
- **TimeEntry**: Tracks hours worked per customer per day with descriptions
- **Constraint**: Unique constraint prevents duplicate entries for the same customer and date

## File Structure

```
├── app.py              # Flask application setup and database configuration
├── main.py             # Application entry point
├── models.py           # Database models (Customer, TimeEntry)
├── forms.py            # WTForms for form validation and rendering
├── routes.py           # Application routes and view functions
├── templates/          # Jinja2 HTML templates
│   ├── base.html       # Base template with navigation
│   ├── index.html      # Dashboard page
│   ├── customers.html  # Customer listing
│   ├── add_customer.html # Customer add/edit form
│   ├── time_entry.html # Time entry add/edit form
│   ├── view_entries.html # Time entries listing
│   └── reports.html    # Reports and filtering
└── README.md           # This file
```

## Technologies Used

- **Backend**: Flask, SQLAlchemy, Flask-WTF
- **Frontend**: Bootstrap 5 (Replit dark theme), Bootstrap Icons, DataTables
- **Database**: SQLite (configurable to PostgreSQL/MySQL)
- **Deployment**: Gunicorn WSGI server

## Security Features

- CSRF protection via Flask-WTF
- Input validation and sanitization
- SQL injection prevention through SQLAlchemy ORM
- Proxy fix middleware for deployment

## License

This project is open source and available under standard licensing terms.