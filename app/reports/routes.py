from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.services.report_service import ReportService
from app.utils.decorators import role_required

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/dashboard')
@login_required
@role_required('admin', 'agent', 'hotel')
def dashboard():
    admin_metrics = ReportService.get_admin_metrics() if current_user.is_admin else None
    agent_metrics = ReportService.get_agent_metrics(current_user.id) if current_user.is_agent else None
    hotel_metrics = ReportService.get_hotel_metrics(current_user.id) if current_user.is_hotel else None

    return render_template(
        'reports/dashboard.html',
        admin_metrics=admin_metrics,
        agent_metrics=agent_metrics,
        hotel_metrics=hotel_metrics
    )
