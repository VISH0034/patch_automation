import csv
import io
from datetime import datetime, timedelta
from flask import render_template, request, jsonify, redirect, url_for, flash, make_response
from app import app
from data_manager import data_manager
from microsoft_graph import graph_client
from scheduler import scheduler

@app.route('/')
def index():
    """Dashboard showing summary statistics"""
    customers = data_manager.get_customers()
    time_entries = data_manager.get_time_entries()
    
    # Calculate summary statistics
    total_customers = len(customers)
    total_hours = sum(entry.duration_minutes for entry in time_entries) / 60
    
    # Recent activity (last 7 days)
    week_ago = datetime.now() - timedelta(days=7)
    recent_entries = [
        entry for entry in time_entries 
        if datetime.fromisoformat(entry.start_time.replace('Z', '+00:00')) > week_ago
    ]
    weekly_hours = sum(entry.duration_minutes for entry in recent_entries) / 60
    
    # Top customers by time spent
    customer_time = {}
    for entry in time_entries:
        customer_id = entry.customer_id
        if customer_id not in customer_time:
            customer_time[customer_id] = 0
        customer_time[customer_id] += entry.duration_minutes
    
    # Get customer names and sort by time
    top_customers = []
    for customer in customers:
        if customer.id in customer_time:
            hours = customer_time[customer.id] / 60
            top_customers.append({
                'name': customer.name,
                'company': customer.company,
                'hours': round(hours, 1)
            })
    
    top_customers.sort(key=lambda x: x['hours'], reverse=True)
    top_customers = top_customers[:5]  # Top 5
    
    return render_template('index.html',
                         total_customers=total_customers,
                         total_hours=round(total_hours, 1),
                         weekly_hours=round(weekly_hours, 1),
                         top_customers=top_customers,
                         recent_entries=recent_entries[:10])

@app.route('/customers')
def customers():
    """Customer management page"""
    customers_list = data_manager.get_customers()
    return render_template('customers.html', customers=customers_list)

@app.route('/customers/add', methods=['POST'])
def add_customer():
    """Add a new customer"""
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    company = request.form.get('company', '').strip()
    
    if not name or not email:
        flash('Name and email are required', 'error')
        return redirect(url_for('customers'))
    
    # Check if customer already exists
    existing = data_manager.get_customer_by_email(email)
    if existing:
        flash('Customer with this email already exists', 'error')
        return redirect(url_for('customers'))
    
    try:
        data_manager.create_customer(name, email, company)
        flash('Customer added successfully', 'success')
    except Exception as e:
        flash(f'Error adding customer: {str(e)}', 'error')
    
    return redirect(url_for('customers'))

@app.route('/customers/<customer_id>/edit', methods=['POST'])
def edit_customer(customer_id):
    """Edit an existing customer"""
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    company = request.form.get('company', '').strip()
    
    if not name or not email:
        flash('Name and email are required', 'error')
        return redirect(url_for('customers'))
    
    try:
        updated = data_manager.update_customer(customer_id, name, email, company)
        if updated:
            flash('Customer updated successfully', 'success')
        else:
            flash('Customer not found', 'error')
    except Exception as e:
        flash(f'Error updating customer: {str(e)}', 'error')
    
    return redirect(url_for('customers'))

@app.route('/customers/<customer_id>/delete', methods=['POST'])
def delete_customer(customer_id):
    """Delete a customer"""
    try:
        if data_manager.delete_customer(customer_id):
            flash('Customer deleted successfully', 'success')
        else:
            flash('Customer not found', 'error')
    except Exception as e:
        flash(f'Error deleting customer: {str(e)}', 'error')
    
    return redirect(url_for('customers'))

@app.route('/time-entries')
def time_entries():
    """Time entries management page"""
    customer_id = request.args.get('customer_id')
    entries = data_manager.get_time_entries(customer_id)
    customers_list = data_manager.get_customers()
    
    # Create customer lookup for display
    customer_lookup = {customer.id: customer for customer in customers_list}
    
    return render_template('time_entries.html',
                         entries=entries,
                         customers=customers_list,
                         customer_lookup=customer_lookup,
                         selected_customer_id=customer_id)

@app.route('/time-entries/add', methods=['POST'])
def add_time_entry():
    """Add a manual time entry"""
    customer_id = request.form.get('customer_id', '').strip()
    start_time = request.form.get('start_time', '').strip()
    end_time = request.form.get('end_time', '').strip()
    description = request.form.get('description', '').strip()
    
    if not all([customer_id, start_time, end_time]):
        flash('Customer, start time, and end time are required', 'error')
        return redirect(url_for('time_entries'))
    
    # Validate customer exists
    customer = data_manager.get_customer(customer_id)
    if not customer:
        flash('Selected customer not found', 'error')
        return redirect(url_for('time_entries'))
    
    try:
        # Convert to ISO format for storage
        start_dt = datetime.fromisoformat(start_time)
        end_dt = datetime.fromisoformat(end_time)
        
        if end_dt <= start_dt:
            flash('End time must be after start time', 'error')
            return redirect(url_for('time_entries'))
        
        data_manager.create_time_entry(
            customer_id=customer_id,
            start_time=start_dt.isoformat(),
            end_time=end_dt.isoformat(),
            entry_type='manual',
            description=description
        )
        
        flash('Time entry added successfully', 'success')
    except ValueError as e:
        flash('Invalid date/time format', 'error')
    except Exception as e:
        flash(f'Error adding time entry: {str(e)}', 'error')
    
    return redirect(url_for('time_entries'))

@app.route('/time-entries/<entry_id>/delete', methods=['POST'])
def delete_time_entry(entry_id):
    """Delete a time entry"""
    try:
        if data_manager.delete_time_entry(entry_id):
            flash('Time entry deleted successfully', 'success')
        else:
            flash('Time entry not found', 'error')
    except Exception as e:
        flash(f'Error deleting time entry: {str(e)}', 'error')
    
    return redirect(url_for('time_entries'))

@app.route('/reports')
def reports():
    """Reports and analytics page"""
    customers_list = data_manager.get_customers()
    time_entries = data_manager.get_time_entries()
    
    # Customer time summary
    customer_summary = {}
    for customer in customers_list:
        customer_entries = [e for e in time_entries if e.customer_id == customer.id]
        total_minutes = sum(e.duration_minutes for e in customer_entries)
        manual_entries = [e for e in customer_entries if e.entry_type == 'manual']
        teams_entries = [e for e in customer_entries if e.entry_type == 'teams']
        
        customer_summary[customer.id] = {
            'customer': customer,
            'total_hours': round(total_minutes / 60, 1),
            'total_entries': len(customer_entries),
            'manual_hours': round(sum(e.duration_minutes for e in manual_entries) / 60, 1),
            'teams_hours': round(sum(e.duration_minutes for e in teams_entries) / 60, 1)
        }
    
    # Monthly summary for the last 12 months
    monthly_data = {}
    for entry in time_entries:
        entry_date = datetime.fromisoformat(entry.start_time.replace('Z', '+00:00'))
        month_key = entry_date.strftime('%Y-%m')
        if month_key not in monthly_data:
            monthly_data[month_key] = 0
        monthly_data[month_key] += entry.duration_minutes / 60
    
    # Sort monthly data
    sorted_months = sorted(monthly_data.items())[-12:]  # Last 12 months
    
    return render_template('reports.html',
                         customer_summary=customer_summary,
                         monthly_data=sorted_months)

@app.route('/reports/export')
def export_reports():
    """Export reports as CSV"""
    customers_list = data_manager.get_customers()
    time_entries = data_manager.get_time_entries()
    
    # Create customer lookup
    customer_lookup = {customer.id: customer for customer in customers_list}
    
    # Create CSV data
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        'Customer Name', 'Customer Email', 'Company', 'Start Time', 'End Time',
        'Duration (Hours)', 'Entry Type', 'Description', 'Created At'
    ])
    
    # Write data
    for entry in time_entries:
        customer = customer_lookup.get(entry.customer_id)
        if customer:
            writer.writerow([
                customer.name,
                customer.email,
                customer.company,
                entry.start_time,
                entry.end_time,
                round(entry.duration_minutes / 60, 2),
                entry.entry_type,
                entry.description,
                entry.created_at
            ])
    
    # Create response
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=office_hours_report_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

@app.route('/api/sync-teams', methods=['POST'])
def sync_teams_data():
    """Manually trigger Teams data sync"""
    try:
        scheduler.sync_teams_data()
        return jsonify({'success': True, 'message': 'Teams data sync completed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/test-teams-connection')
def test_teams_connection():
    """Test Microsoft Teams/Graph API connection"""
    try:
        success = graph_client.test_connection()
        if success:
            return jsonify({'success': True, 'message': 'Teams connection successful'})
        else:
            return jsonify({'success': False, 'error': 'Failed to connect to Microsoft Graph API'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/chart-data')
def chart_data():
    """Get data for charts"""
    chart_type = request.args.get('type', 'customer_hours')
    
    if chart_type == 'customer_hours':
        customers_list = data_manager.get_customers()
        time_entries = data_manager.get_time_entries()
        
        customer_data = {}
        for entry in time_entries:
            if entry.customer_id not in customer_data:
                customer_data[entry.customer_id] = 0
            customer_data[entry.customer_id] += entry.duration_minutes / 60
        
        # Get customer names and prepare chart data
        labels = []
        data = []
        for customer in customers_list:
            if customer.id in customer_data:
                labels.append(customer.name)
                data.append(round(customer_data[customer.id], 1))
        
        return jsonify({
            'labels': labels,
            'data': data,
            'backgroundColor': [
                '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
                '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
            ]
        })
    
    elif chart_type == 'monthly_trend':
        time_entries = data_manager.get_time_entries()
        
        # Group by month
        monthly_data = {}
        for entry in time_entries:
            entry_date = datetime.fromisoformat(entry.start_time.replace('Z', '+00:00'))
            month_key = entry_date.strftime('%Y-%m')
            if month_key not in monthly_data:
                monthly_data[month_key] = 0
            monthly_data[month_key] += entry.duration_minutes / 60
        
        # Sort and get last 12 months
        sorted_months = sorted(monthly_data.items())[-12:]
        
        labels = [datetime.strptime(month, '%Y-%m').strftime('%b %Y') for month, _ in sorted_months]
        data = [round(hours, 1) for _, hours in sorted_months]
        
        return jsonify({
            'labels': labels,
            'data': data
        })
    
    return jsonify({'error': 'Invalid chart type'}), 400

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html'), 500
