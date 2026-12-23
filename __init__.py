from .budget import create_budget_plan
from .calculator import calculator
from .emi import calculate_emi
from .savings_goal import calculate_savings_goal
from .sip import calculate_sip

ALL_TOOLS = [calculator, calculate_emi, calculate_sip, calculate_savings_goal, create_budget_plan]
