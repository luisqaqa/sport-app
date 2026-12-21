import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.recommendations import generate_fitness_advice
from utils.validation import validate_signup


def test_empty_name_rejected():
    assert validate_signup("", "a@b.com", "晨跑小組")


def test_invalid_email_rejected():
    assert validate_signup("陳小明", "not-an-email", "晨跑小組")


def test_invalid_activity_rejected():
    assert validate_signup("陳小明", "a@b.com", "不存在的活動")


def test_valid_signup_accepted():
    assert validate_signup("陳小明", "a@b.com", "晨跑小組") == []


def test_beginner_advice():
    label, _ = generate_fitness_advice(2)
    assert label == "初階"


def test_advanced_advice():
    label, _ = generate_fitness_advice(9)
    assert label == "進階"
