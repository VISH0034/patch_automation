from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, FloatField, DateField
from wtforms.validators import DataRequired, Email, Optional, NumberRange
from wtforms.widgets import TextArea
from datetime import date
from models import Customer

class CustomerForm(FlaskForm):
    name = StringField('Customer Name', validators=[DataRequired()], render_kw={"class": "form-control"})
    company = StringField('Company', validators=[Optional()], render_kw={"class": "form-control"})
    email = StringField('Email', validators=[Optional(), Email()], render_kw={"class": "form-control"})
    phone = StringField('Phone', validators=[Optional()], render_kw={"class": "form-control"})

class TimeEntryForm(FlaskForm):
    customer_id = SelectField('Customer', validators=[DataRequired()], coerce=int, render_kw={"class": "form-select"})
    date = DateField('Date', validators=[DataRequired()], default=date.today, render_kw={"class": "form-control"})
    hours = FloatField('Hours Worked', validators=[DataRequired(), NumberRange(min=0.1, max=24.0)], render_kw={"class": "form-control", "step": "0.1"})
    description = TextAreaField('Description', validators=[Optional()], render_kw={"class": "form-control", "rows": "3"})
    
    def __init__(self, *args, **kwargs):
        super(TimeEntryForm, self).__init__(*args, **kwargs)
        # Populate customer choices
        self.customer_id.choices = [(0, 'Select a customer...')] + [
            (customer.id, customer.name) for customer in Customer.query.order_by(Customer.name).all()
        ]

class DateRangeForm(FlaskForm):
    start_date = DateField('Start Date', validators=[DataRequired()], render_kw={"class": "form-control"})
    end_date = DateField('End Date', validators=[DataRequired()], render_kw={"class": "form-control"})
    customer_id = SelectField('Customer (Optional)', validators=[Optional()], coerce=int, render_kw={"class": "form-select"})
    
    def __init__(self, *args, **kwargs):
        super(DateRangeForm, self).__init__(*args, **kwargs)
        # Populate customer choices with "All Customers" option
        self.customer_id.choices = [(0, 'All Customers')] + [
            (customer.id, customer.name) for customer in Customer.query.order_by(Customer.name).all()
        ]
