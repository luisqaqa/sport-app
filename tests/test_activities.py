from data.activities import classify, dedupe, COMMON_ACTIVITIES
from data.database import add_activity, list_activities, save_signup
def test_common(): assert classify("晨跑小組") == "common"
def test_joint(): assert classify("聯合運動日", ["聯合運動日"]) == "joint"
def test_dedupe(): assert dedupe(["晨跑","晨跑 "," 瑜伽"]) == ["晨跑","瑜伽"]
def test_no_dup_common(): assert len(COMMON_ACTIVITIES) == len(set(COMMON_ACTIVITIES))

def test_activities_table_seeded_and_joint(tmp_path):
    db = str(tmp_path / "a.db")
    common = [n for n, t in list_activities("common", db_path=db)]
    assert common == COMMON_ACTIVITIES
    assert add_activity("聯合運動日", "joint", db_path=db) is True
    assert add_activity("聯合運動日", "common", db_path=db) is False  # name unique
    assert list_activities("joint", db_path=db) == [("聯合運動日", "joint")]

def test_signup_rejects_unknown_activity(tmp_path):
    db = str(tmp_path / "a.db")
    assert save_signup("甲", "a@b.com", "晨跑小組 ", db_path=db) is True
    assert save_signup("甲", "a@b.com", "晨跑", db_path=db) is False
