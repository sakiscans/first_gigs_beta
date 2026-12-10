import datetime
from app import age_groups 

def test_age_counts_in_whole_years_when_calculated(): 
    born = datetime.date(2005, 10, 6)
    assert age_groups.calculate_age(born, datetime.date(2026, 12, 10)) == 21
    assert age_groups.calculate_age(born, datetime.date(2025, 12, 10)) == 20

def test_leap_day_birthdays(): 
    born = datetime.date(2008, 2, 29)
    assert age_groups.calculate_age(born, datetime.date(2025, 2, 28)) == 16
    assert age_groups.calculate_age(born, datetime.date(2025, 3, 1)) == 17