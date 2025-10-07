from flask import render_template, url_for, flash, redirect, request, Blueprint
from flask_login import login_user, current_user, logout_user, login_required
from . import db
from .models import User, Student, Room, Fee, Notice, Feedback
from .forms import RegistrationForm, LoginForm, AddStudentForm, AddRoomForm, CreateFeeForm, CreateNoticeForm, \
    FeedbackForm
from datetime import date

main = Blueprint('main', __name__)


# --- CORE & AUTH ROUTES ---
@main.route("/")
def landing_page():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing_page.html')


@main.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('main.admin_dashboard'))
    else:
        return redirect(url_for('main.student_dashboard'))


@main.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='student')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', title='Register', form=form)


@main.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Login failed. Please check email and password.', 'danger')
    return render_template('login.html', title='Portal Login', form=form)


@main.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('main.landing_page'))


# --- ADMIN ROUTES ---
@main.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.dashboard'))

    student_count = Student.query.count()
    room_count = Room.query.count()
    total_capacity = db.session.query(db.func.sum(Room.capacity)).scalar() or 0

    occupancy_rate = 0
    if total_capacity > 0:
        occupancy_rate = round((student_count / total_capacity) * 100)

    return render_template(
        'admin_dashboard.html',
        title='Admin Dashboard',
        student_count=student_count,
        room_count=room_count,
        occupancy_rate=occupancy_rate,
        total_capacity=total_capacity
    )


@main.route("/admin/students")
@login_required
def manage_students():
    if current_user.role != 'admin':
        return redirect(url_for('main.dashboard'))
    students = Student.query.all()
    return render_template('students.html', title='Manage Students', students=students)


@main.route("/admin/students/add", methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.role != 'admin': return redirect(url_for('main.dashboard'))
    form = AddStudentForm()
    unassigned_users = User.query.filter(User.role == 'student', User.student_details == None).all()
    form.user.choices = [(user.id, user.username) for user in unassigned_users]

    if form.validate_on_submit():
        user = User.query.get(form.user.data)
        new_student = Student(
            name=form.name.data, student_id_number=form.student_id_number.data,
            course=form.course.data, contact_number=form.contact_number.data,
            guardian_name=form.guardian_name.data, guardian_contact=form.guardian_contact.data,
            user_id=user.id
        )

        assigned = False
        rooms = Room.query.order_by(Room.room_number).all()
        for room in rooms:
            if not room.is_full():
                occupied_beds = {s.bed_number for s in room.students}
                for bed in range(1, room.capacity + 1):
                    if bed not in occupied_beds:
                        new_student.room_id = room.id
                        new_student.bed_number = bed
                        assigned = True
                        break
                if assigned:
                    break

        db.session.add(new_student)
        db.session.commit()

        if assigned:
            flash(
                f'Details for {user.username} added. Assigned to Room {new_student.room.room_number}, Bed {new_student.bed_number}!',
                'success')
        else:
            flash(f'Details for {user.username} added, but no rooms or beds are available for assignment.', 'warning')

        return redirect(url_for('main.manage_students'))

    return render_template('add_student.html', title='Add Student', form=form)


@main.route("/admin/students/<int:student_id>/delete", methods=['POST'])
@login_required
def delete_student(student_id):
    if current_user.role != 'admin':
        flash('You do not have permission to perform this action.', 'danger')
        return redirect(url_for('main.manage_students'))

    student_to_delete = Student.query.get_or_404(student_id)
    user_to_delete = student_to_delete.user
    student_name = student_to_delete.name

    db.session.delete(user_to_delete)
    db.session.commit()

    flash(f'Student "{student_name}" and their account have been permanently deleted.', 'success')
    return redirect(url_for('main.manage_students'))


@main.route("/admin/rooms")
@login_required
def manage_rooms():
    if current_user.role != 'admin':
        return redirect(url_for('main.dashboard'))
    rooms = Room.query.all()
    return render_template('rooms.html', title='Manage Rooms', rooms=rooms)


@main.route("/admin/rooms/add", methods=['GET', 'POST'])
@login_required
def add_room():
    if current_user.role != 'admin':
        return redirect(url_for('main.dashboard'))
    form = AddRoomForm()
    if form.validate_on_submit():
        new_room = Room(room_number=form.room_number.data, capacity=form.capacity.data)
        db.session.add(new_room)
        db.session.commit()
        flash(f'Room {form.room_number.data} has been added!', 'success')
        return redirect(url_for('main.manage_rooms'))
    return render_template('add_room.html', title='Add Room', form=form)


@main.route("/admin/fees")
@login_required
def manage_fees():
    if current_user.role != 'admin': return redirect(url_for('main.dashboard'))
    fees = Fee.query.all()
    return render_template('manage_fees.html', title='Manage Fees', fees=fees)


@main.route("/admin/fees/add", methods=['GET', 'POST'])
@login_required
def add_fee():
    if current_user.role != 'admin': return redirect(url_for('main.dashboard'))
    form = CreateFeeForm()
    form.student.choices = [(s.id, s.name) for s in Student.query.all()]
    if form.validate_on_submit():
        fee = Fee(
            student_id=form.student.data, amount=form.amount.data,
            month_year=form.month_year.data, due_date=form.due_date.data
        )
        db.session.add(fee)
        db.session.commit()
        flash('Fee record created successfully!', 'success')
        return redirect(url_for('main.manage_fees'))
    return render_template('add_fee.html', title='Add Fee', form=form)


@main.route("/admin/fees/<int:fee_id>/mark_paid", methods=['POST'])
@login_required
def mark_fee_paid(fee_id):
    if current_user.role != 'admin': return redirect(url_for('main.dashboard'))
    fee = Fee.query.get_or_404(fee_id)
    fee.status = 'Paid'
    fee.paid_date = date.today()
    db.session.commit()
    flash(f'Fee for {fee.student.name} marked as paid.', 'success')
    return redirect(url_for('main.manage_fees'))


@main.route("/notices")
@login_required
def view_notices():
    notices = Notice.query.order_by(Notice.date_posted.desc()).all()
    return render_template('notices.html', title='Notice Board', notices=notices)


@main.route("/admin/notices/add", methods=['GET', 'POST'])
@login_required
def add_notice():
    if current_user.role != 'admin': return redirect(url_for('main.dashboard'))
    form = CreateNoticeForm()
    if form.validate_on_submit():
        notice = Notice(title=form.title.data, content=form.content.data, author=current_user)
        db.session.add(notice)
        db.session.commit()
        flash('Notice has been posted.', 'success')
        return redirect(url_for('main.view_notices'))
    return render_template('add_notice.html', title='Post a Notice', form=form)


@main.route("/admin/notices/<int:notice_id>/delete", methods=['POST'])
@login_required
def delete_notice(notice_id):
    if current_user.role != 'admin':
        flash('You do not have permission to perform this action.', 'danger')
        return redirect(url_for('main.view_notices'))

    notice_to_delete = Notice.query.get_or_404(notice_id)
    db.session.delete(notice_to_delete)
    db.session.commit()
    flash('The notice has been successfully deleted.', 'success')
    return redirect(url_for('main.view_notices'))


@main.route("/admin/feedback")
@login_required
def view_feedback():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.dashboard'))
    feedbacks = Feedback.query.order_by(Feedback.date_posted.desc()).all()
    return render_template('view_feedback.html', title='View Feedback', feedbacks=feedbacks)


@main.route("/admin/feedback/<int:feedback_id>/delete", methods=['POST'])
@login_required
def delete_feedback(feedback_id):
    if current_user.role != 'admin':
        flash('You do not have permission to perform this action.', 'danger')
        return redirect(url_for('main.view_feedback'))

    feedback_to_delete = Feedback.query.get_or_404(feedback_id)
    db.session.delete(feedback_to_delete)
    db.session.commit()
    flash('The feedback has been deleted.', 'success')
    return redirect(url_for('main.view_feedback'))


@main.route("/student/feedback", methods=['GET', 'POST'])
@login_required
def submit_feedback():
    if current_user.role != 'student':
        flash('Only students can submit feedback.', 'danger')
        return redirect(url_for('main.dashboard'))
    form = FeedbackForm()
    if form.validate_on_submit():
        feedback = Feedback(content=form.content.data, author=current_user)
        db.session.add(feedback)
        db.session.commit()
        flash('Thank you! Your feedback has been submitted successfully.', 'success')
        return redirect(url_for('main.student_dashboard'))
    return render_template('submit_feedback.html', title='Submit Feedback', form=form)


# --- STUDENT ROUTES ---
@main.route("/student/dashboard")
@login_required
def student_dashboard():
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.dashboard'))
    student_details = current_user.student_details
    return render_template('student_dashboard.html', title='Student Dashboard', student=student_details)


@main.route("/student/my_fees")
@login_required
def my_fees():
    if current_user.role != 'student': return redirect(url_for('main.dashboard'))
    student_details = current_user.student_details
    if not student_details:
        flash('Your student profile is not yet created.', 'info')
        return redirect(url_for('main.student_dashboard'))
    fees = student_details.fees
    return render_template('my_fees.html', title='My Fees', fees=fees)

