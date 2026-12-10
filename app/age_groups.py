"""Age caluclations and age groups organization

FirstGigs organizes three distinct age groups, 
14-15, 16-17, 18+. Each category requires distinct considerations. 

"""

import datetime 
import enum 

class AgeGroup(enum.Enum): 
    """Age groups with distinct employmetn laws to consider."""
    TEEN_14_15 = "14-15"
    TEEN_16_17 = "16-17"
    ADULT = "18+"

def calculate_age(born: datetime.date, on: datetime.date) -> int: 
    """Computes the age of users in whole years

    Args: 
        born: DOB
        on: Current date

    Returns: 
        Age in whole years of the user. 
    
    Raises: 
        ValueError: If 'on' is before 'born'.
    """
    if on < born: 
        raise ValueError("Date to compute age on is before the current date.")
    had_birthday = (on.month, on.day) >= (born.month, born.day) 
    return on.year - born.year - (0 if had_birthday else 1)

def age_group_for(age: int) -> AgeGroup | None: 
    """ Maps age to the appropriate group they belong in. 

    Args: 
        age: in whole years

    Returns: 
        Corresponding AgeGroup, None if empty or user < 14. 
    """
    if age < 14: 
        return None
    if age < 16: 
        return AgeGroup.TEEN_14_15
    if age < 18: 
        return AgeGroup.TEEN_16_17
    if age >= 18: 
        return AgeGroup.ADULT

def is_old_enough(age: int | None, minimum_age: int) -> bool: 
    """Verifies user's age against Job's minimum requirement listing. 

    Args: 
        age: in whole years
        minimum_age: job's minimum age
    
    Returns: 
        True (if age is lnown and meets job's req.)

    """

    return age is not None and age >= minimum_age