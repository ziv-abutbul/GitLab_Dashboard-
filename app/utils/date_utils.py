"""
Date and time utility functions.
Handles period calculations and ISO 8601 formatting for GitLab API.
"""
from datetime import datetime, timedelta
from typing import Tuple
import pytz


def get_period_dates(period: str) -> Tuple[datetime, datetime]:
    """
    Calculate start and end dates for a given period.
    
    Args:
        period: Period string ('24h', '7d', '30d')
    
    Returns:
        Tuple of (start_date, end_date) as UTC datetime objects
    
    Raises:
        ValueError: If period is invalid
    """
    now = datetime.now(pytz.UTC)
    
    period_map = {
        '24h': timedelta(hours=24),
        '7d': timedelta(days=7),
        '30d': timedelta(days=30),
    }
    
    if period not in period_map:
        raise ValueError(f"Invalid period: {period}. Must be one of: {list(period_map.keys())}")
    
    start_date = now - period_map[period]
    end_date = now
    
    return start_date, end_date

def format_time(value):
    if not value:
        return "N/A"

    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            return value

    return value.strftime("%d/%m/%Y %H:%M")

def format_iso8601(dt: datetime) -> str:
    """
    Format datetime as ISO 8601 string for GitLab API.
    
    Args:
        dt: Datetime object
    
    Returns:
        ISO 8601 formatted string
    """
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    
    return dt.isoformat()


def parse_iso8601(date_string: str) -> datetime:
    """
    Parse ISO 8601 date string to datetime object.
    
    Args:
        date_string: ISO 8601 formatted string
    
    Returns:
        Datetime object in UTC
    """
    dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
    
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    
    return dt


def calculate_trend(current_value: float, previous_value: float) -> dict:
    """
    Calculate trend percentage and direction.
    
    Args:
        current_value: Current period value
        previous_value: Previous period value
    
    Returns:
        Dictionary with 'direction' ('up'/'down'/'stable') and 'percentage'
    """
    if previous_value == 0:
        if current_value == 0:
            return {'direction': 'stable', 'percentage': 0.0}
        else:
            return {'direction': 'up', 'percentage': 100.0}
    
    percentage_change = ((current_value - previous_value) / previous_value) * 100
    
    if abs(percentage_change) < 1.0:
        direction = 'stable'
    elif percentage_change > 0:
        direction = 'up'
    else:
        direction = 'down'
    
    return {
        'direction': direction,
        'percentage': round(abs(percentage_change), 1)
    }


def get_previous_period_dates(period: str) -> Tuple[datetime, datetime]:
    """
    Calculate dates for the previous period (for trend comparison).
    
    Args:
        period: Period string ('24h', '7d', '30d')
    
    Returns:
        Tuple of (start_date, end_date) for previous period
    """
    current_start, current_end = get_period_dates(period)
    duration = current_end - current_start
    
    previous_end = current_start
    previous_start = previous_end - duration
    
    return previous_start, previous_end


def hours_between(start: datetime, end: datetime) -> float:
    """
    Calculate hours between two datetime objects.
    
    Args:
        start: Start datetime
        end: End datetime
    
    Returns:
        Number of hours as float
    """
    delta = end - start
    return delta.total_seconds() / 3600
