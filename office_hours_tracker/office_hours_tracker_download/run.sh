#!/bin/bash

# Office Hours Tracker Startup Script

echo "=== Office Hours Tracker Setup ==="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required but not installed. Please install Python 3.11 or later."
    exit 1
fi

# Check if pip is available
if ! command -v pip &> /dev/null && ! command -v pip3 &> /dev/null; then
    echo "pip is required but not found. Please install pip."
    exit 1
fi

# Use pip3 if pip is not available
PIP_CMD="pip"
if ! command -v pip &> /dev/null; then
    PIP_CMD="pip3"
fi

echo "Installing dependencies..."
$PIP_CMD install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Failed to install dependencies. Please check your Python environment."
    exit 1
fi

echo "Dependencies installed successfully!"
echo ""
echo "Starting Office Hours Tracker..."
echo "The application will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python3 main.py