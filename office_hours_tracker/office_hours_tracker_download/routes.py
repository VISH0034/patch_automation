from flask import render_template, request, redirect, url_for, flash, jsonify
from app import app, db
from models import Customer, TimeEntry
from forms import CustomerForm, TimeEntryForm, DateRangeForm
from datetime import date, datetime
from sqlalchemy import and_, func

@app.route('/')
def index():
    # Get recent time entries
    recent_entries = TimeEntry.query.join(Customer).order_by(TimeEntry.date.desc()).limit(5).all()
    
    # Get basic stats
    total_customers = Customer.query.count()
    total_entries = TimeEntry.query.count()
    total_hours = db.session.query(func.sum(TimeEntry.hours)).scalar() or 0
    
    return render_template('index.html', 
                         recent_entries=recent_entries,
                         total_customers=total_customers,
                         total_entries=total_entries,
                         total_hours=total_hours)

@app.route('/customers')
def customers():
    customers = Customer.query.order_by(Customer.name).all()
    return render_template('customers.html', customers=customers)

@app.route('/add_customer', methods=['GET', 'POST'])
def add_customer():
    form = CustomerForm()
    
    if form.validate_on_submit():
        customer = Customer(
            name=form.name.data,
            company=form.company.data,
            email=form.email.data,
            phone=form.phone.data
        )
        db.session.add(customer)
        db.session.commit()
        flash(f'Customer "{customer.name}" has been added successfully!', 'success')
        return redirect(url_for('customers'))
    
    return render_template('add_customer.html', form=form)

@app.route('/edit_customer/<int:customer_id>', methods=['GET', 'POST'])
def edit_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    form = CustomerForm(obj=customer)
    
    if form.validate_on_submit():
        form.populate_obj(customer)
        db.session.commit()
        flash(f'Customer "{customer.name}" has been updated successfully!', 'success')
        return redirect(url_for('customers'))
    
    return render_template('add_customer.html', form=form, customer=customer)

@app.route('/delete_customer/<int:customer_id>', methods=['POST'])
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    name = customer.name
    db.session.delete(customer)
    db.session.commit()
    flash(f'Customer "{name}" and all associated time entries have been deleted.', 'warning')
    return redirect(url_for('customers'))

@app.route('/time_entry', methods=['GET', 'POST'])
def time_entry():
    form = TimeEntryForm()
    
    if form.validate_on_submit():
        # Check if entry already exists for this customer and date
        existing_entry = TimeEntry.query.filter_by(
            customer_id=form.customer_id.data,
            date=form.date.data
        ).first()
        
        if existing_entry:
            flash(f'An entry already exists for this customer on {form.date.data}. Please edit the existing entry or choose a different date.', 'error')
        else:
            entry = TimeEntry(
                customer_id=form.customer_id.data,
                date=form.date.data,
                hours=form.hours.data,
                description=form.description.data
            )
            db.session.add(entry)
            db.session.commit()
            customer = Customer.query.get(form.customer_id.data)
            flash(f'Time entry for "{customer.name}" on {form.date.data} has been added successfully!', 'success')
            return redirect(url_for('view_entries'))
    
    return render_template('time_entry.html', form=form)

@app.route('/view_entries')
def view_entries():
    page = request.args.get('page', 1, type=int)
    entries = TimeEntry.query.join(Customer).order_by(TimeEntry.date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('view_entries.html', entries=entries)

@app.route('/edit_entry/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entry = TimeEntry.query.get_or_404(entry_id)
    form = TimeEntryForm(obj=entry)
    
    if form.validate_on_submit():
        # Check if another entry exists for the new customer/date combination
        existing_entry = TimeEntry.query.filter_by(
            customer_id=form.customer_id.data,
            date=form.date.data
        ).filter(TimeEntry.id != entry_id).first()
        
        if existing_entry:
            flash(f'An entry already exists for this customer on {form.date.data}. Please choose a different date or customer.', 'error')
        else:
            form.populate_obj(entry)
            entry.updated_at = datetime.utcnow()
            db.session.commit()
            flash('Time entry has been updated successfully!', 'success')
            return redirect(url_for('view_entries'))
    
    return render_template('time_entry.html', form=form, entry=entry)

@app.route('/delete_entry/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    entry = TimeEntry.query.get_or_404(entry_id)
    customer_name = entry.customer.name
    entry_date = entry.date
    db.session.delete(entry)
    db.session.commit()
    flash(f'Time entry for "{customer_name}" on {entry_date} has been deleted.', 'warning')
    return redirect(url_for('view_entries'))

@app.route('/reports', methods=['GET', 'POST'])
def reports():
    form = DateRangeForm()
    entries = []
    total_hours = 0
    
    if form.validate_on_submit():
        query = TimeEntry.query.join(Customer)
        
        # Filter by date range
        query = query.filter(and_(
            TimeEntry.date >= form.start_date.data,
            TimeEntry.date <= form.end_date.data
        ))
        
        # Filter by customer if selected
        if form.customer_id.data and form.customer_id.data != 0:
            query = query.filter(TimeEntry.customer_id == form.customer_id.data)
        
        entries = query.order_by(TimeEntry.date.desc()).all()
        total_hours = sum(entry.hours for entry in entries)
        
        if not entries:
            flash('No time entries found for the selected criteria.', 'info')
    
    return render_template('reports.html', form=form, entries=entries, total_hours=total_hours)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('base.html'), 500
