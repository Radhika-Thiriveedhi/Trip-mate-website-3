from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, jsonify
from app.services.report_service import ReportService
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Trip, Expense
from app.services.budget_service import BudgetService
from app.utils.helpers import safe_int

budget_bp = Blueprint('budget', __name__, url_prefix='/budget')


@budget_bp.route('/')
@budget_bp.route('/dashboard')
@login_required
def dashboard():
    trips = Trip.query.filter_by(traveler_id=current_user.id).order_by(Trip.start_date.desc()).all()
    selected_trip_id = request.args.get('trip_id')

    selected_trip = None
    parsed_tid = safe_int(selected_trip_id)
    if parsed_tid:
        selected_trip = Trip.query.filter_by(id=parsed_tid, traveler_id=current_user.id).first()

    if not selected_trip and trips:
        selected_trip = trips[0]

    budget_summary = BudgetService.get_trip_budget_summary(selected_trip.id) if selected_trip else None

    return render_template(
        'budget/dashboard.html',
        trips=trips,
        selected_trip=selected_trip,
        budget_summary=budget_summary
    )


@budget_bp.route('/trips/<int:trip_id>/expenses')
@login_required
def expenses(trip_id):
    trip = Trip.query.filter_by(id=trip_id, traveler_id=current_user.id).first_or_404()
    budget_summary = BudgetService.get_trip_budget_summary(trip.id)
    return render_template('budget/expenses.html', trip=trip, budget_summary=budget_summary)


@budget_bp.route('/trips/<int:trip_id>/expenses/add', methods=['GET', 'POST'])
@login_required
def add_expense(trip_id):
    """Log a line-item expense under a traveler trip."""
    trip = Trip.query.filter_by(id=trip_id, traveler_id=current_user.id).first_or_404()

    if request.method == 'POST':
        category = request.form.get('category', 'Other')
        amount = request.form.get('amount')
        description = request.form.get('description', '').strip()
        expense_date_str = request.form.get('expense_date')

        try:
            exp_date = datetime.strptime(expense_date_str, '%Y-%m-%d').date() if expense_date_str else date.today()
        except ValueError:
            exp_date = date.today()

        expense, err = BudgetService.add_expense(
            trip_id=trip.id,
            category=category,
            amount=amount,
            description=description,
            expense_date=exp_date
        )

        if err:
            flash(err, 'danger')
            return render_template('budget/add_expense.html', trip=trip, categories=BudgetService.CATEGORIES)

        flash(f'Expense of ₹{float(amount):,.0f} for {category} added successfully!', 'success')
        return redirect(url_for('budget.expenses', trip_id=trip.id))

    return render_template('budget/add_expense.html', trip=trip, categories=BudgetService.CATEGORIES)


@budget_bp.route('/expenses/<int:expense_id>/delete', methods=['POST'])
@login_required
def delete_expense(expense_id):
    expense = db.get_or_404(Expense, expense_id)
    if expense.trip.traveler_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('budget.dashboard'))

    trip_id = expense.trip_id
    db.session.delete(expense)
    db.session.commit()
    flash('Expense entry deleted.', 'info')
    return redirect(url_for('budget.expenses', trip_id=trip_id))


@budget_bp.route('/trips/<int:trip_id>/pdf')
@login_required
def download_expense_pdf(trip_id):
    trip = Trip.query.filter_by(id=trip_id, traveler_id=current_user.id).first_or_404()
    budget_summary = BudgetService.get_trip_budget_summary(trip.id)
    pdf_buf = ReportService.generate_expense_report_pdf(trip, budget_summary)
    return send_file(
        pdf_buf,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"trip_{trip.id}_expenses.pdf"
    )


@budget_bp.route('/api/trips/<int:trip_id>/summary')
@login_required
def api_trip_budget_summary(trip_id):
    """Return JSON budget breakdown for an owned traveler trip."""
    trip = Trip.query.filter_by(id=trip_id, traveler_id=current_user.id).first_or_404()
    summary = BudgetService.get_trip_budget_summary(trip.id)
    return jsonify({
        'trip_id': trip.id,
        'title': trip.title,
        'estimated_budget': summary['estimated_budget'],
        'total_spent': summary['total_spent'],
        'remaining_budget': summary['remaining_budget'],
        'is_over_budget': summary['is_over_budget'],
    })
