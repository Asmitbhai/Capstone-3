from langchain_core.tools import tool


@tool
def calculate_sip(monthly_investment: float, annual_return: float, years: float) -> str:
    """Calculate the future value of a monthly SIP (month-end deposits, monthly compounding).

    Args:
        monthly_investment: Amount invested each month in rupees.
        annual_return: Expected yearly return as a percentage (10 means 10%).
        years: Investment period in years.
    """
    months = round(years * 12)
    if monthly_investment <= 0 or months <= 0 or annual_return < 0:
        return "Error: investment and period must be positive, and the return cannot be negative."
    r = annual_return / 1200
    if r == 0:
        value = monthly_investment * months
    else:
        value = monthly_investment * ((1 + r) ** months - 1) / r
    invested = monthly_investment * months
    return (f"Future value: ₹{value:,.2f}\nTotal invested: ₹{invested:,.2f}\n"
            f"Estimated gains: ₹{value - invested:,.2f}")
