"""Parking charge maths. Pure function: easy to test and to explain."""
import math
from datetime import datetime

FMT = "%Y-%m-%d %H:%M:%S"

def calculate(first_hour: int, extra_hour: int, entry: str, exit_: str):
    """Returns (hours_charged, amount). Any started hour counts; minimum 1 hour."""
    minutes = (datetime.strptime(exit_, FMT) - datetime.strptime(entry, FMT)).total_seconds() / 60
    hours = max(1, math.ceil(minutes / 60))
    return hours, first_hour + (hours - 1) * extra_hour
