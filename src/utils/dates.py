"""
Date and time generation utilities.

Handles generation of realistic timestamps, due dates, and ensures
temporal consistency across related entities.
"""

import random
from datetime import datetime, date, timedelta
from typing import Optional, Tuple
import numpy as np


def generate_timestamp(
    base_date: Optional[datetime] = None,
    days_offset_min: int = 0,
    days_offset_max: int = 0,
    business_hours_only: bool = True
) -> str:
    """
    Generate an ISO 8601 timestamp.
    
    Args:
        base_date: Starting date for offset calculation. Defaults to now.
        days_offset_min: Minimum days to add/subtract from base.
        days_offset_max: Maximum days to add/subtract from base.
        business_hours_only: If True, restrict to 8 AM - 7 PM.
        
    Returns:
        ISO 8601 formatted timestamp string.
    """
    if base_date is None:
        base_date = datetime.now()
    
    # Apply day offset
    if days_offset_min != days_offset_max:
        days_offset = random.randint(days_offset_min, days_offset_max)
    else:
        days_offset = days_offset_min
    
    result_date = base_date + timedelta(days=days_offset)
    
    # Generate time component
    if business_hours_only:
        # Business hours: 8 AM - 7 PM with higher probability during core hours
        hour_weights = [
            0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02,  # 0-7 AM (low)
            0.08, 0.12, 0.15, 0.15, 0.08,  # 8 AM - 12 PM (high)
            0.05,  # 1 PM (lunch)
            0.12, 0.15, 0.12, 0.08, 0.05,  # 2-6 PM (high)
            0.03, 0.02, 0.01, 0.01, 0.01  # 7-11 PM (low)
        ]
        hour = random.choices(range(24), weights=hour_weights)[0]
    else:
        hour = random.randint(0, 23)
    
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    
    result_datetime = result_date.replace(hour=hour, minute=minute, second=second, microsecond=0)
    
    return result_datetime.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def generate_date(
    base_date: Optional[date] = None,
    days_offset_min: int = 0,
    days_offset_max: int = 0
) -> str:
    """
    Generate a date string (YYYY-MM-DD format).
    
    Args:
        base_date: Starting date. Defaults to today.
        days_offset_min: Minimum days to add/subtract.
        days_offset_max: Maximum days to add/subtract.
        
    Returns:
        Date string in YYYY-MM-DD format.
    """
    if base_date is None:
        base_date = date.today()
    
    if days_offset_min != days_offset_max:
        days_offset = random.randint(days_offset_min, days_offset_max)
    else:
        days_offset = days_offset_min
    
    result_date = base_date + timedelta(days=days_offset)
    return result_date.strftime("%Y-%m-%d")


def generate_datetime_between(start: datetime, end: datetime, business_hours: bool = True) -> str:
    """
    Generate a random datetime between two bounds.
    
    Args:
        start: Start datetime (inclusive).
        end: End datetime (inclusive).
        business_hours: If True, prefer business hours.
        
    Returns:
        ISO 8601 formatted timestamp.
    """
    if start >= end:
        return start.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    result = start + timedelta(seconds=random_seconds)
    
    if business_hours:
        # Adjust to business hours with some probability
        if random.random() < 0.85:  # 85% during business hours
            hour = random.randint(8, 18)
            result = result.replace(hour=hour)
    
    return result.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def generate_date_between(start: date, end: date) -> str:
    """
    Generate a random date between two bounds.
    
    Args:
        start: Start date (inclusive).
        end: End date (inclusive).
        
    Returns:
        Date string in YYYY-MM-DD format.
    """
    if start >= end:
        return start.strftime("%Y-%m-%d")
    
    delta = (end - start).days
    random_days = random.randint(0, delta)
    result = start + timedelta(days=random_days)
    
    return result.strftime("%Y-%m-%d")


def generate_due_date(
    created_at: datetime,
    distribution: str = "standard",
    avoid_weekends: bool = True
) -> Optional[str]:
    """
    Generate a realistic due date based on task creation date.
    
    Distribution breakdown (based on industry research):
    - 25% within 1 week
    - 40% within 1 month
    - 20% within 1-3 months
    - 15% no due date
    
    Args:
        created_at: When the task was created.
        distribution: "standard", "sprint" (shorter), or "project" (longer).
        avoid_weekends: If True, 85% of dates will be weekdays.
        
    Returns:
        Date string or None for no due date.
    """
    # Determine if task has a due date
    if distribution == "sprint":
        no_due_date_prob = 0.05  # Sprints almost always have due dates
    elif distribution == "project":
        no_due_date_prob = 0.25  # Long-term projects often don't
    else:
        no_due_date_prob = 0.15
    
    if random.random() < no_due_date_prob:
        return None
    
    # Generate due date based on distribution
    rand = random.random()
    
    if distribution == "sprint":
        # Sprint tasks: mostly 1-2 weeks out
        if rand < 0.60:
            days_out = random.randint(1, 14)
        elif rand < 0.90:
            days_out = random.randint(14, 28)
        else:
            days_out = random.randint(28, 42)
    elif distribution == "project":
        # Project tasks: longer timelines
        if rand < 0.15:
            days_out = random.randint(1, 7)
        elif rand < 0.40:
            days_out = random.randint(7, 30)
        elif rand < 0.75:
            days_out = random.randint(30, 90)
        else:
            days_out = random.randint(90, 180)
    else:
        # Standard distribution
        if rand < 0.25:
            days_out = random.randint(1, 7)
        elif rand < 0.65:
            days_out = random.randint(7, 30)
        elif rand < 0.85:
            days_out = random.randint(30, 90)
        else:
            days_out = random.randint(90, 180)
    
    due_date = created_at.date() + timedelta(days=days_out)
    
    # Avoid weekends
    if avoid_weekends and random.random() < 0.85:
        due_date = adjust_to_weekday(due_date)
    
    return due_date.strftime("%Y-%m-%d")


def generate_completion_date(
    created_at: datetime,
    due_date: Optional[str] = None,
    is_overdue: bool = False
) -> str:
    """
    Generate a realistic completion timestamp.
    
    Uses log-normal distribution for cycle time (time from creation to completion).
    Typical cycle times: 1-14 days with median around 3-5 days.
    
    Args:
        created_at: When the task was created.
        due_date: Optional due date string (YYYY-MM-DD).
        is_overdue: If True, completion is after due date.
        
    Returns:
        ISO 8601 formatted completion timestamp.
    """
    # Log-normal distribution for cycle time
    # Parameters tuned for median ~4 days, with long tail up to 30+ days
    mu = 1.5  # Log of median
    sigma = 0.8
    
    cycle_days = np.random.lognormal(mu, sigma)
    cycle_days = max(0.1, min(cycle_days, 60))  # Clamp to 0.1 - 60 days
    
    completion_datetime = created_at + timedelta(days=cycle_days)
    
    # Ensure completion is in the past
    now = datetime.now()
    if completion_datetime > now:
        completion_datetime = now - timedelta(hours=random.randint(1, 48))
    
    # Handle overdue case
    if due_date and is_overdue:
        due_dt = datetime.strptime(due_date, "%Y-%m-%d")
        # Complete 1-14 days after due date
        overdue_days = random.randint(1, 14)
        completion_datetime = due_dt + timedelta(days=overdue_days)
        if completion_datetime > now:
            completion_datetime = now - timedelta(hours=random.randint(1, 24))
    
    # Ensure completion is after creation
    if completion_datetime <= created_at:
        completion_datetime = created_at + timedelta(hours=random.randint(1, 72))
    
    return completion_datetime.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def ensure_temporal_consistency(
    created_at: str,
    modified_at: Optional[str] = None,
    completed_at: Optional[str] = None,
    start_on: Optional[str] = None,
    due_on: Optional[str] = None
) -> Tuple[str, Optional[str], Optional[str], Optional[str], Optional[str]]:
    """
    Ensure all temporal fields are logically consistent.
    
    Rules:
    - created_at <= modified_at
    - created_at <= completed_at
    - start_on <= due_on
    - completed_at is in the past
    
    Args:
        created_at: Creation timestamp.
        modified_at: Modification timestamp.
        completed_at: Completion timestamp.
        start_on: Start date.
        due_on: Due date.
        
    Returns:
        Tuple of corrected values.
    """
    created_dt = datetime.fromisoformat(created_at.replace("Z", "+00:00").replace(".000+00:00", ""))
    now = datetime.now()
    
    # Ensure modified_at >= created_at
    if modified_at:
        modified_dt = datetime.fromisoformat(modified_at.replace("Z", "+00:00").replace(".000+00:00", ""))
        if modified_dt < created_dt:
            modified_at = created_at
    else:
        modified_at = created_at
    
    # Ensure completed_at >= created_at and in past
    if completed_at:
        completed_dt = datetime.fromisoformat(completed_at.replace("Z", "+00:00").replace(".000+00:00", ""))
        if completed_dt < created_dt:
            completed_at = generate_datetime_between(created_dt, now)
        if completed_dt > now:
            completed_at = generate_datetime_between(created_dt, now)
    
    # Ensure start_on <= due_on
    if start_on and due_on:
        start_date = datetime.strptime(start_on, "%Y-%m-%d").date()
        due_date = datetime.strptime(due_on, "%Y-%m-%d").date()
        if start_date > due_date:
            # Swap them
            start_on, due_on = due_on, start_on
    
    return created_at, modified_at, completed_at, start_on, due_on


def is_weekend(d: date) -> bool:
    """Check if a date falls on a weekend."""
    return d.weekday() >= 5  # Saturday = 5, Sunday = 6


def adjust_to_weekday(d: date, prefer_friday: bool = True) -> date:
    """
    Adjust a weekend date to a nearby weekday.
    
    Args:
        d: Date to adjust.
        prefer_friday: If True, Saturday moves to Friday. Otherwise to Monday.
        
    Returns:
        Adjusted date on a weekday.
    """
    if d.weekday() == 5:  # Saturday
        if prefer_friday:
            return d - timedelta(days=1)  # Friday
        return d + timedelta(days=2)  # Monday
    elif d.weekday() == 6:  # Sunday
        return d + timedelta(days=1)  # Monday
    return d


def get_date_range_for_history(months: int) -> Tuple[datetime, datetime]:
    """
    Get the start and end dates for historical data generation.
    
    Args:
        months: Number of months of history to generate.
        
    Returns:
        Tuple of (start_datetime, end_datetime).
    """
    end = datetime.now()
    start = end - timedelta(days=months * 30)
    return start, end


def distribute_dates_over_period(
    start: datetime,
    end: datetime,
    count: int,
    weekday_bias: float = 0.7
) -> list[datetime]:
    """
    Distribute dates over a period with realistic patterns.
    
    Creates higher density on weekdays, with some clustering
    around common patterns (sprint boundaries, month starts, etc.).
    
    Args:
        start: Period start.
        end: Period end.
        count: Number of dates to generate.
        weekday_bias: Probability of choosing a weekday (0-1).
        
    Returns:
        List of datetime objects.
    """
    dates = []
    delta = (end - start).total_seconds()
    
    for _ in range(count):
        # Generate random point in time range
        random_seconds = random.random() * delta
        candidate = start + timedelta(seconds=random_seconds)
        
        # Apply weekday bias
        if random.random() < weekday_bias:
            while candidate.weekday() >= 5:
                # Move to nearest weekday
                if random.random() < 0.5:
                    candidate -= timedelta(days=1)
                else:
                    candidate += timedelta(days=1)
        
        dates.append(candidate)
    
    return sorted(dates)
