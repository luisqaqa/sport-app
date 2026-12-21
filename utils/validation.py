"""Input validation for activity signups."""
import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

ACTIVITIES = [
    "社區籃球比賽",
    "晨跑小組",
    "瑜伽體驗班",
    "羽毛球友誼賽",
    "戶外單車團",
    "游泳訓練班",
    "登山遠足",
]


def validate_signup(name, email, activity):
    """Return a list of error messages; empty means valid."""
    errors = []
    name = (name or "").strip()
    email = (email or "").strip()
    if not name:
        errors.append("請填寫名字")
    elif len(name) > 50:
        errors.append("名字太長（最多 50 個字）")
    if not email:
        errors.append("請填寫聯絡電郵")
    elif not EMAIL_RE.match(email):
        errors.append("電郵格式唔正確")
    if activity not in ACTIVITIES:
        errors.append("請選擇有效嘅活動")
    return errors
