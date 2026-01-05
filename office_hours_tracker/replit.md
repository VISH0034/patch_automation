# Office Hours Tracker

## Overview

A Flask-based time tracking application designed to monitor office hours and client meetings. The system automatically syncs with Microsoft Teams to capture meeting data and allows manual time entry tracking. It provides dashboard analytics, customer management, and comprehensive reporting capabilities for professional service tracking.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Application Structure
- **Flask Web Framework**: Main application built with Flask, providing web interface and API endpoints
- **MVC Pattern**: Clear separation between models (data classes), views (HTML templates), and controllers (route handlers)
- **File-based Data Storage**: JSON files used for persistent data storage in a local `data/` directory
- **Background Processing**: Threading-based scheduler for periodic Microsoft Teams data synchronization

### Data Management Architecture
- **Data Manager Layer**: Centralized `DataManager` class handles all CRUD operations for customers, time entries, and Teams meetings
- **Model Classes**: Dedicated classes (`Customer`, `TimeEntry`, `TeamsMeeting`) with serialization/deserialization methods
- **JSON Storage**: Three separate JSON files maintain data persistence:
  - `customers.json` - Customer information and contact details
  - `time_entries.json` - Manual and automatically tracked time entries
  - `teams_meetings.json` - Synced Microsoft Teams meeting data

### Frontend Architecture
- **Bootstrap 5**: Dark theme UI framework for responsive design
- **Jinja2 Templates**: Server-side template rendering with base template inheritance
- **Chart.js Integration**: Interactive data visualization for dashboard analytics
- **Progressive Enhancement**: JavaScript enhancements for better user experience without breaking core functionality

### Authentication & Authorization
- **Microsoft Graph API Integration**: OAuth2 client credentials flow for accessing Teams calendar data
- **Session Management**: Flask sessions with configurable secret key for user state management
- **Environment Configuration**: Sensitive credentials managed through environment variables

### Background Services
- **Teams Data Sync**: Automated hourly synchronization of Microsoft Teams calendar events
- **Customer Matching**: Automatic association of Teams meetings with known customers based on email addresses
- **Time Entry Creation**: Automatic time entry generation for customer meetings detected in Teams

## External Dependencies

### Microsoft Graph API
- **Purpose**: Retrieve Microsoft Teams meeting and calendar data
- **Authentication**: Client credentials OAuth2 flow
- **Required Environment Variables**:
  - `MICROSOFT_CLIENT_ID`
  - `MICROSOFT_CLIENT_SECRET` 
  - `MICROSOFT_TENANT_ID`
  - `MICROSOFT_USER_EMAIL`

### Frontend Libraries
- **Bootstrap 5**: UI framework loaded from CDN for styling and responsive design
- **Bootstrap Icons**: Icon library for consistent visual elements
- **Chart.js**: JavaScript charting library for dashboard analytics and reporting

### Python Dependencies
- **Flask**: Core web framework for application structure
- **Werkzeug**: WSGI utilities including proxy fix for deployment
- **Requests**: HTTP library for Microsoft Graph API communication
- **Threading**: Built-in Python module for background task scheduling

### Development & Deployment
- **Environment Configuration**: `.env` file support for local development settings
- **Logging**: Python logging module configured for debugging and monitoring
- **Static File Serving**: Flask static file handling for CSS/JS assets
- **Proxy Support**: Werkzeug ProxyFix middleware for deployment behind reverse proxies