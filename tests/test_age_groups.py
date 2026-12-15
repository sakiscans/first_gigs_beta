import datetime
from app import age_groups 
from app.age_groups import AgeGroup
import pytest

@pytest.mark.parametrize(
        "age, expected",
        [
            (13, None), 
            (14, AgeGroup.TEEN_14_15), 
            (15, AgeGroup.TEEN_14_15), 
            (16, AgeGroup.TEEN_16_17), 
            (17, AgeGroup.TEEN_16_17), 
            (18, AgeGroup.ADULT), 
            (40, AgeGroup.ADULT),
        ]
)

def test_age_boundries(age, expected): 
    assert age_groups.age_group_for(age) == expected 

def test_age_counts_in_whole_years_when_calculated(): 
    born = datetime.date(2005, 10, 6)
    assert age_groups.calculate_age(born, datetime.date(2026, 12, 10)) == 21
    assert age_groups.calculate_age(born, datetime.date(2025, 12, 10)) == 20

def test_leap_day_birthdays(): 
    born = datetime.date(2008, 2, 29)
    assert age_groups.calculate_age(born, datetime.date(2025, 2, 28)) == 16
    assert age_groups.calculate_age(born, datetime.date(2025, 3, 1)) == 17

def test_age_before_birth_raises(): 
    with pytest.raises(ValueError): 
        age_groups.calculate_age(
            datetime.date(2010, 1, 1), datetime.date(2008, 1, 1),
        )


@pytest.mark.parametrize(
    "age,minimum,expected",
    [(15,16,False), (16,16,True), (17,16,True), (None,14,False)],
)
def test_is_old_enough(age, minimum, expected): 
    assert age_groups.is_old_enough(age, minimum) is expected