from app.extensions import db
from app.models import Expense, TripBudget, Trip


class BudgetService:
    CATEGORIES = ['Hotel', 'Transportation', 'Food', 'Activities', 'Shopping', 'Other']

    @staticmethod
    def add_expense(trip_id, category, amount, description, expense_date):
        """Adds a line-item expense to a trip."""
        try:
            amt = float(amount)
            if amt <= 0:
                return None, "Amount must be greater than zero."
        except (ValueError, TypeError):
            return None, "Invalid expense amount."

        if not description or not str(description).strip():
            return None, "Expense description is required."

        expense = Expense(
            trip_id=trip_id,
            category=category if category in BudgetService.CATEGORIES else 'Other',
            amount=amt,
            description=description,
            expense_date=expense_date
        )
        db.session.add(expense)
        db.session.commit()
        return expense, None

    @staticmethod
    def get_trip_budget_summary(trip_id):
        """Calculates breakdown by category, remaining budget, and percent spent."""
        trip = db.session.get(Trip, trip_id)
        if not trip:
            return None

        budget = trip.budget.estimated_budget if trip.budget else 0.0
        expenses = trip.expenses.all()
        total_spent = sum(e.amount for e in expenses)
        remaining = max(budget - total_spent, 0.0)

        # Breakdown by category
        by_category = {cat: 0.0 for cat in BudgetService.CATEGORIES}
        for e in expenses:
            by_category[e.category] = by_category.get(e.category, 0.0) + e.amount

        category_data = [
            {'category': cat, 'amount': by_category[cat], 'percent': round((by_category[cat] / total_spent * 100), 1) if total_spent > 0 else 0}
            for cat in BudgetService.CATEGORIES if by_category[cat] > 0
        ]

        return {
            'estimated_budget': budget,
            'total_spent': total_spent,
            'remaining_budget': remaining,
            'percent_spent': min(int((total_spent / budget * 100)), 100) if budget > 0 else 0,
            'is_over_budget': total_spent > budget,
            'category_breakdown': category_data,
            'categories_raw': by_category
        }


    @staticmethod
    def update_estimated_budget(trip_id, new_budget):
        """Updates the target estimated budget for an existing trip."""
        trip = db.session.get(Trip, trip_id)
        if not trip or not trip.budget:
            return False, "Trip budget record not found."
        try:
            val = float(new_budget)
            if val <= 0:
                return False, "Budget must be greater than zero."
        except (ValueError, TypeError):
            return False, "Invalid budget value."
        trip.budget.estimated_budget = val
        db.session.commit()
        return True, None
