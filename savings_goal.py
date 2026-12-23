from langchain_core.tools import tool


@tool
def calculate_savings_goal(target_amount: float, years: float, annual_return: float = 0) -> str:
    """Calculate the monthly deposit needed to reach a target amount.

    Args:
        target_amount: Goal amount in rupees.
        years: Time available in years.
        annual_return: Expected yearly return as a percentage; 0 if not given.
    """
    months = round(years * 12)
    if target_amount <= 0 or months <= 0 or annual_return < 0:
        return "Error: target and period must be positive, and the return cannot be negative."
    r = annual_return / 1200
    if r == 0:
        monthly = target_amount / months
    else:
        monthly = target_amount * r / ((1 + r) ** months - 1)
    return f"Required monthly deposit: ₹{monthly:,.2f} for {months} months"
