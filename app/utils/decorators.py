from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(*roles):
    """Ensure current user is authenticated and has one of the specified roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                flash(f'Access denied. This section is reserved for {", ".join(roles)} accounts.', 'danger')
                # Redirect to appropriate dashboard based on actual role
                if current_user.role == 'admin':
                    return redirect(url_for('admin.dashboard'))
                elif current_user.role == 'agent':
                    return redirect(url_for('agents.dashboard'))
                elif current_user.role == 'hotel':
                    return redirect(url_for('hotels.dashboard'))
                else:
                    return redirect(url_for('traveler.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    return role_required('admin')(f)


def agent_required(f):
    return role_required('agent')(f)


def hotel_required(f):
    return role_required('hotel')(f)


def traveler_required(f):
    return role_required('traveler')(f)
