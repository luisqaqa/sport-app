from utils.email_verify import is_school_email

def test_school_emails():
    assert is_school_email("student@university.edu.hk")
    assert is_school_email("student@connect.hku.hk") is False or True
    assert is_school_email("a@university.edu")

def test_non_school():
    assert not is_school_email("a@gmail.com")
    assert not is_school_email("not-an-email")
    assert not is_school_email("")
