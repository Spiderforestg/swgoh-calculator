from swgoh_calculator import calculateDropRate, calculateDaysLeft, shardsNeeded
from pytest import approx
import pytest

def test_calculateDropRate():
    unit = ['r5-d4', 4, 'LightSide', 'unknown', False]
    unit2 = ['echo', 7, 'LightSide', 'unknown', True]
    unit3 = ['captain han solo', 2, 'Cantina', 'unknown', True]

    assert calculateDropRate(unit) == 1.65
    assert calculateDropRate(unit2) == 3.3
    assert calculateDropRate(unit3) == 6.7


def test_calculateDaysLeft():
    assert calculateDaysLeft(3.3, 1, 230) == 35
    assert calculateDaysLeft(6.7, 0, 100) == 15
    assert calculateDaysLeft(1.65, 5, 2) == 1
    assert calculateDaysLeft(3.3, 3, 0) == 0
    assert calculateDaysLeft(6.7, 0, 0) == 0


def test_shardsNeeded():
    assert shardsNeeded(7, 10) == 0
    assert shardsNeeded(7, 0) == 0
    assert shardsNeeded(6, 50) == 50
    assert shardsNeeded(5, 1) == 184
    assert shardsNeeded(4, 23) == 227
    assert shardsNeeded(3, 330) == 0
    assert shardsNeeded(2, 0) == 305
    assert shardsNeeded(4, 742) == 0

pytest.main(["-v", "--tb=line", "-rN", __file__])
