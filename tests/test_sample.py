
def divide(a, b):
    return a / b


def test_normal_division():
    assert divide(10, 2) == 5


def test_decimal_division():
    assert divide(5, 2) == 2.5


def test_negative_division():
    assert divide(-10, 2) == -5


def test_zero_numerator():
    assert divide(0, 5) == 0


def test_division_by_zero():
    import pytest

    with pytest.raises(ZeroDivisionError):
        divide(10, 0)
