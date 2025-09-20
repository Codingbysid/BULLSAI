"""
Trading Calendar Utility
Handles market holidays, trading days, and date calculations
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict
import requests
import json
import os
from utils.logger import get_logger

class TradingCalendar:
    """Trading calendar for NYSE and other major markets"""
    
    def __init__(self, market: str = 'NYSE', timezone: str = 'America/New_York'):
        self.market = market
        self.timezone = timezone
        self.logger = get_logger(__name__)
        
        # Cache for holidays and trading days
        self.holidays_cache = {}
        self.trading_days_cache = {}
        
        # Load holidays
        self.holidays = self._load_holidays()
        
        self.logger.info(f"Trading calendar initialized for {market}")

    def _load_holidays(self) -> List[date]:
        """Load market holidays"""
        
        # Standard NYSE holidays (2024-2025)
        nyse_holidays = [
            # 2024
            date(2024, 1, 1),   # New Year's Day
            date(2024, 1, 15),  # Martin Luther King Jr. Day
            date(2024, 2, 19),  # Presidents' Day
            date(2024, 3, 29),  # Good Friday
            date(2024, 5, 27),  # Memorial Day
            date(2024, 6, 19),  # Juneteenth
            date(2024, 7, 4),   # Independence Day
            date(2024, 9, 2),   # Labor Day
            date(2024, 11, 28), # Thanksgiving Day
            date(2024, 12, 25), # Christmas Day
            
            # 2025
            date(2025, 1, 1),   # New Year's Day
            date(2025, 1, 20),  # Martin Luther King Jr. Day
            date(2025, 2, 17),  # Presidents' Day
            date(2025, 4, 18),  # Good Friday
            date(2025, 5, 26),  # Memorial Day
            date(2025, 6, 19),  # Juneteenth
            date(2025, 7, 4),   # Independence Day
            date(2025, 9, 1),   # Labor Day
            date(2025, 11, 27), # Thanksgiving Day
            date(2025, 12, 25), # Christmas Day
        ]
        
        return nyse_holidays

    def is_trading_day(self, check_date: date) -> bool:
        """Check if a date is a trading day"""
        
        # Weekend check
        if check_date.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return False
        
        # Holiday check
        if check_date in self.holidays:
            return False
        
        return True

    def get_next_trading_day(self, from_date: date) -> date:
        """Get the next trading day after a given date"""
        
        current_date = from_date + timedelta(days=1)
        
        while not self.is_trading_day(current_date):
            current_date += timedelta(days=1)
        
        return current_date

    def get_previous_trading_day(self, from_date: date) -> date:
        """Get the previous trading day before a given date"""
        
        current_date = from_date - timedelta(days=1)
        
        while not self.is_trading_day(current_date):
            current_date -= timedelta(days=1)
        
        return current_date

    def get_trading_days_between(self, start_date: date, end_date: date) -> List[date]:
        """Get all trading days between two dates (inclusive)"""
        
        trading_days = []
        current_date = start_date
        
        while current_date <= end_date:
            if self.is_trading_day(current_date):
                trading_days.append(current_date)
            current_date += timedelta(days=1)
        
        return trading_days

    def get_trading_days_count(self, start_date: date, end_date: date) -> int:
        """Get the number of trading days between two dates"""
        
        return len(self.get_trading_days_between(start_date, end_date))

    def get_trading_day_offset(self, from_date: date, offset: int) -> date:
        """Get a trading day offset by a certain number of trading days"""
        
        if offset == 0:
            return from_date
        
        current_date = from_date
        days_moved = 0
        
        if offset > 0:
            # Move forward
            while days_moved < offset:
                current_date = self.get_next_trading_day(current_date)
                days_moved += 1
        else:
            # Move backward
            while days_moved > offset:
                current_date = self.get_previous_trading_day(current_date)
                days_moved -= 1
        
        return current_date

    def get_market_hours(self) -> Dict[str, str]:
        """Get market trading hours"""
        
        return {
            'start': '09:30',
            'end': '16:00',
            'timezone': self.timezone
        }

    def is_market_open(self, check_datetime: datetime) -> bool:
        """Check if market is currently open"""
        
        # Convert to NY timezone if needed
        # For simplicity, assuming check_datetime is already in NY time
        
        check_date = check_datetime.date()
        check_time = check_datetime.time()
        
        # Check if it's a trading day
        if not self.is_trading_day(check_date):
            return False
        
        # Check if it's within trading hours
        start_time = datetime.strptime('09:30', '%H:%M').time()
        end_time = datetime.strptime('16:00', '%H:%M').time()
        
        return start_time <= check_time <= end_time

    def get_trading_periods(self, start_date: date, end_date: date, period_days: int = 1) -> List[Dict]:
        """Get trading periods for backtesting"""
        
        trading_days = self.get_trading_days_between(start_date, end_date)
        periods = []
        
        for i in range(0, len(trading_days), period_days):
            period_start = trading_days[i]
            period_end = trading_days[min(i + period_days - 1, len(trading_days) - 1)]
            
            periods.append({
                'start_date': period_start,
                'end_date': period_end,
                'trading_days': trading_days[i:i + period_days]
            })
        
        return periods

    def validate_backtest_dates(self, start_date: date, end_date: date) -> Dict:
        """Validate backtest date range"""
        
        trading_days = self.get_trading_days_between(start_date, end_date)
        total_days = (end_date - start_date).days + 1
        
        validation = {
            'valid': True,
            'start_date': start_date,
            'end_date': end_date,
            'total_calendar_days': total_days,
            'trading_days_count': len(trading_days),
            'non_trading_days': total_days - len(trading_days),
            'warnings': []
        }
        
        # Check for reasonable date range
        if len(trading_days) < 5:
            validation['warnings'].append("Very short backtest period (< 5 trading days)")
        
        if len(trading_days) > 2520:  # 10 years
            validation['warnings'].append("Very long backtest period (> 10 years)")
        
        # Check if start date is in the future
        if start_date > date.today():
            validation['warnings'].append("Start date is in the future")
            validation['valid'] = False
        
        # Check if end date is in the future
        if end_date > date.today():
            validation['warnings'].append("End date is in the future")
        
        return validation

    def get_holidays_in_range(self, start_date: date, end_date: date) -> List[date]:
        """Get holidays within a date range"""
        
        return [holiday for holiday in self.holidays 
                if start_date <= holiday <= end_date]

    def get_weekends_in_range(self, start_date: date, end_date: date) -> List[date]:
        """Get weekend dates within a date range"""
        
        weekends = []
        current_date = start_date
        
        while current_date <= end_date:
            if current_date.weekday() >= 5:  # Saturday or Sunday
                weekends.append(current_date)
            current_date += timedelta(days=1)
        
        return weekends

    def format_trading_summary(self, start_date: date, end_date: date) -> str:
        """Format a summary of trading days in a date range"""
        
        validation = self.validate_backtest_dates(start_date, end_date)
        holidays = self.get_holidays_in_range(start_date, end_date)
        weekends = self.get_weekends_in_range(start_date, end_date)
        
        summary = f"""
Trading Calendar Summary ({start_date} to {end_date})
==================================================
Total Calendar Days: {validation['total_calendar_days']}
Trading Days: {validation['trading_days_count']}
Non-Trading Days: {validation['non_trading_days']}
  - Weekends: {len(weekends)}
  - Holidays: {len(holidays)}
  - Other: {validation['non_trading_days'] - len(weekends) - len(holidays)}

Holidays in Range: {[h.strftime('%Y-%m-%d') for h in holidays]}
"""
        
        if validation['warnings']:
            summary += f"\nWarnings:\n"
            for warning in validation['warnings']:
                summary += f"  - {warning}\n"
        
        return summary


# Global trading calendar instance
_trading_calendar = None

def get_trading_calendar() -> TradingCalendar:
    """Get global trading calendar instance"""
    global _trading_calendar
    
    if _trading_calendar is None:
        _trading_calendar = TradingCalendar()
    
    return _trading_calendar

def is_trading_day(check_date: date) -> bool:
    """Convenience function to check if a date is a trading day"""
    return get_trading_calendar().is_trading_day(check_date)

def get_next_trading_day(from_date: date) -> date:
    """Convenience function to get next trading day"""
    return get_trading_calendar().get_next_trading_day(from_date)

def get_previous_trading_day(from_date: date) -> date:
    """Convenience function to get previous trading day"""
    return get_trading_calendar().get_previous_trading_day(from_date) 