import jdatetime
from datetime import datetime
from typing import Optional


class PersianDate:
    """Persian/Jalali date conversion utilities"""
    
    # Persian digit mapping
    PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'
    
    @staticmethod
    def now() -> str:
        """Get current timestamp in ISO format (Gregorian)"""
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    @staticmethod
    def to_persian(gregorian_str: str, include_time: bool = True) -> str:
        """Convert Gregorian datetime string to Persian display format"""
        if not gregorian_str:
            return ''
        
        try:
            # Parse Gregorian datetime
            if ' ' in gregorian_str:
                dt = datetime.strptime(gregorian_str, '%Y-%m-%d %H:%M:%S')
            else:
                dt = datetime.strptime(gregorian_str, '%Y-%m-%d')
            
            # Convert to Jalali
            j_date = jdatetime.datetime.fromgregorian(datetime=dt)
            
            if include_time:
                result = j_date.strftime('%Y/%m/%d %H:%M')
            else:
                result = j_date.strftime('%Y/%m/%d')
            
            # Convert to Persian digits
            return PersianDate.to_persian_digits(result)
            
        except:
            return gregorian_str
    
    @staticmethod
    def from_persian(persian_str: str) -> Optional[str]:
        """Convert Persian date string to Gregorian ISO format"""
        if not persian_str:
            return None
        
        try:
            # Normalize to English digits
            persian_str = PersianDate.to_english_digits(persian_str)
            
            # Parse Persian date
            if ' ' in persian_str:
                parts = persian_str.split()
                date_part = parts[0].split('/')
                time_part = parts[1] if len(parts) > 1 else '00:00'
            else:
                date_part = persian_str.split('/')
                time_part = '00:00'
            
            if len(date_part) != 3:
                return None
            
            year, month, day = map(int, date_part)
            
            # Handle 2-digit years
            if year < 100:
                year += 1400
            
            # Create Jalali datetime
            j_date = jdatetime.datetime(year, month, day)
            
            # Convert to Gregorian
            g_date = j_date.togregorian()
            
            # Add time
            if time_part:
                hour, minute = map(int, time_part.split(':'))
                g_date = g_date.replace(hour=hour, minute=minute)
            
            return g_date.strftime('%Y-%m-%d %H:%M:%S')
            
        except:
            return None
    
    @staticmethod
    def to_persian_digits(text: str) -> str:
        """Convert English digits to Persian digits"""
        result = []
        for char in text:
            if char.isdigit():
                result.append(PersianDate.PERSIAN_DIGITS[int(char)])
            else:
                result.append(char)
        return ''.join(result)
    
    @staticmethod
    def to_english_digits(text: str) -> str:
        """Convert Persian digits to English digits"""
        trans = str.maketrans(PersianDate.PERSIAN_DIGITS, '0123456789')
        return text.translate(trans)
    
    @staticmethod
    def parse_date_range(from_text: str, to_text: str) -> tuple:
        """Parse date range, return (from_gregorian, to_gregorian)"""
        from_date = PersianDate.from_persian(from_text) if from_text else '0000-01-01 00:00:00'
        to_date = PersianDate.from_persian(to_text) if to_text else '9999-12-31 23:59:59'
        return from_date, to_date
