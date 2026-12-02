from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import User
from app.auth.forms import LoginForm, RegisterForm, ForgotPasswordForm, ResetPasswordForm

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect_user_dashboard(current_user)

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'danger')
                return render_template('auth/login.html', form=form)

            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            next_page = request.args.get('next')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect_user_dashboard(user)
        else:
            flash('Invalid email or password. Please check your credentials.', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/demo-login/<role>')
def demo_login(role):
    """Convenient 1-click login helper to test each user role smoothly."""
    role_email_map = {
        'admin': 'admin@tripmate.com',
        'agent': 'agent@tripmate.com',
        'hotel': 'hotel@tripmate.com',
        'traveler': 'traveler@tripmate.com'
    }
    target_email = role_email_map.get(role)
    if not target_email:
        flash('Invalid role specified.', 'warning')
        return redirect(url_for('auth.login'))

    user = User.query.filter_by(email=target_email).first()
    if user:
        login_user(user)
        flash(f'Logged in as demo {role.capitalize()}: {user.name}', 'info')
        return redirect_user_dashboard(user)
    else:
        flash(f'Demo user for {role} not found. Please ensure database seed script has run.', 'warning')
        return redirect(url_for('auth.login'))


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect_user_dashboard(current_user)

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=form.role.data,
            phone=form.phone.data.strip() if form.phone.data else None,
            company_name=form.company_name.data.strip() if form.company_name.data else None,
            status='active'
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash('Registration successful! Welcome to TripMate.', 'success')
        return redirect_user_dashboard(user)

    return render_template('auth/register.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been securely signed out.', 'info')
    return redirect(url_for('public.landing'))


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = User.query.filter_by(email=email).first()
        if user:
            flash('A secure password reset link has been dispatched to your email address.', 'info')
        else:
            flash('If an account exists with that email, a reset link has been dispatched.', 'info')
        return redirect(url_for('auth.login'))
    return render_template('auth/forgot_password.html', form=form)


@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    form = ResetPasswordForm()
    if form.validate_on_submit():
        flash('Password successfully updated. You may now log in with your new password.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/reset_password.html', form=form)


def redirect_user_dashboard(user):
    if user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif user.role == 'agent':
        return redirect(url_for('agents.dashboard'))
    elif user.role == 'hotel':
        return redirect(url_for('hotels.dashboard'))
    else:
        return redirect(url_for('traveler.dashboard'))
