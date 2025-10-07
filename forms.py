# ... (all existing forms remain unchanged at the top) ...
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, IntegerField, SelectField, FloatField, \
    DateField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from .models import User, Student, Room


class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=25)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username is already taken.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email is already registered.')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')


class AddStudentForm(FlaskForm):
    user = SelectField('Select Registered Student', coerce=int, validators=[DataRequired()])
    name = StringField('Full Name', validators=[DataRequired(), Length(min=4, max=100)])
    student_id_number = StringField('Student ID Number', validators=[DataRequired()])
    course = StringField('Course (e.g., B.Tech CSE)', validators=[DataRequired()])
    contact_number = StringField('Contact Number', validators=[DataRequired()])
    guardian_name = StringField("Guardian's Name", validators=[DataRequired()])
    guardian_contact = StringField("Guardian's Contact", validators=[DataRequired()])
    submit = SubmitField('Add Student Details')

    def validate_student_id_number(self, student_id_number):
        student = Student.query.filter_by(student_id_number=student_id_number.data).first()
        if student:
            raise ValidationError('A student with this ID number already exists.')


class AddRoomForm(FlaskForm):
    room_number = StringField('Room Number', validators=[DataRequired()])
    capacity = IntegerField('Capacity (Number of Beds)', validators=[DataRequired()])
    submit = SubmitField('Add Room')

    def validate_room_number(self, room_number):
        room = Room.query.filter_by(room_number=room_number.data).first()
        if room:
            raise ValidationError('This room number already exists.')


class CreateFeeForm(FlaskForm):
    student = SelectField('Select Student', coerce=int, validators=[DataRequired()])
    amount = FloatField('Amount', validators=[DataRequired()])
    month_year = StringField('Month/Year (e.g., October 2025)', validators=[DataRequired()])
    due_date = DateField('Due Date', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Create Fee Record')


class CreateNoticeForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=100)])
    content = TextAreaField('Content', validators=[DataRequired()])
    submit = SubmitField('Post Notice')


# --- NEW FEEDBACK FORM ---
class FeedbackForm(FlaskForm):
    content = TextAreaField('Your Feedback or Complaint', validators=[DataRequired()])
    submit = SubmitField('Submit Feedback')
