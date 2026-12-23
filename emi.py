from langchain_core.tools import tool


@tool
def calculate_emi(principal: float, annual_rate: float, years: float) -> str:
    """Calculate the monthly loan EMI, total payment and total interest.

    Args:
        principal: Loan amount in rupees.
        annual_rate: Yearly interest rate as a percentage (8 means 8%).
        years: Loan tenure in years.
    """
    months = round(years * 12)
    if principal <= 0 or months <= 0 or annual_rate < 0:
        return "Error: amount and tenure must be positive, and the rate cannot be negative."
    r = annual_rate / 1200
    if r == 0:
        emi = principal / months
    else:
        emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    total = emi * months
    return (f"Monthly EMI: ₹{emi:,.2f}\nTotal payment: ₹{total:,.2f}\n"
            f"Total interest: ₹{total - principal:,.2f}")
