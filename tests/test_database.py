import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import get_leaderboard, get_totals, log_activity, save_signup


def test_signup_and_duplicate(tmp_path):
    db = str(tmp_path / "test.db")
    assert save_signup("陳小明", "a@b.com", "晨跑小組", db_path=db) is True
    assert save_signup("陳小明", "a@b.com", "晨跑小組", db_path=db) is False
    assert get_totals(db_path=db)["signups"] == 1


def test_leaderboard_order(tmp_path):
    db = str(tmp_path / "test.db")
    save_signup("甲", "a@b.com", "晨跑小組", db_path=db)
    save_signup("乙", "b@b.com", "晨跑小組", db_path=db)
    log_activity("a@b.com", "晨跑小組", 30, db_path=db)
    log_activity("b@b.com", "晨跑小組", 60, db_path=db)
    board = get_leaderboard(db_path=db)
    assert board[0] == ("乙", 60)
    assert board[1] == ("甲", 30)


def test_log_requires_signup_for_activity(tmp_path):
    db = str(tmp_path / "test.db")
    save_signup("甲", "a@b.com", "晨跑小組", db_path=db)
    assert log_activity("a@b.com", "游泳訓練班", 45, db_path=db) is False
    assert log_activity("a@b.com", "晨跑小組", 45, db_path=db) is True


def test_empty_leaderboard(tmp_path):
    db = str(tmp_path / "test.db")
    assert get_leaderboard(db_path=db) == []
