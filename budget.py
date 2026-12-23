from langchain_core.tools import tool


def format_inr(value: float) -> str:
    """Formats a float value as Indian Rupees (INR) currency."""
    return f"₹{value:,.2f}"


@tool
def create_budget_plan(monthly_income: float) -> str:
    """
    Create a simple budget plan based on the provided monthly income,
    using the 50-30-20 rule (Needs / Wants / Savings).

    Args:
        monthly_income (float): The user's monthly income.

    Returns:
        str: A budget plan with allocations for Needs, Wants, and Savings.
    """
    try:
        if monthly_income <= 0:
            raise ValueError("Monthly income must be a positive value.")

        allocations = {
            "Needs (50%)": 0.50,
            "Wants (30%)": 0.30,
            "Savings (20%)": 0.20,
        }

        budget_plan = {
            category: format_inr(monthly_income * percentage)
            for category, percentage in allocations.items()
        }

        return (
            f"Budget Plan for Monthly Income of {format_inr(monthly_income)}:\n"
            + "\n".join([f"{category}: {amount}" for category, amount in budget_plan.items()])
        )
    except Exception as e:
        return f"Error in creating budget plan: {str(e)}"
