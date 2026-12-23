from unittest.mock import Mock, patch

from utils.email_verify import is_school_email, verify_code


def test_school_emails():
    assert is_school_email("student@university.edu.hk") is True
    assert is_school_email("student@cs.university.edu.hk") is True
    assert is_school_email("a@university.edu") is True
    assert is_school_email("  Student@University.EDU.HK  ") is True


def test_non_school_and_tampered_addresses():
    assert is_school_email("student@connect.hku.hk") is False
    assert is_school_email("a@gmail.com") is False
    assert is_school_email("not-an-email") is False
    assert is_school_email("") is False
    assert is_school_email("student@university.edu.hk.evil.com") is False
    assert is_school_email("student@edu.hk.attacker.test") is False


def test_verify_code_accepts_valid_token():
    response = Mock(status_code=200)
    with patch("utils.email_verify._cfg", return_value=("https://example.supabase.co", "anon-key")):
        with patch("utils.email_verify.requests.post", return_value=response) as post:
            assert verify_code("student@university.edu.hk", "123456") is True
            post.assert_called_once()
            payload = post.call_args.kwargs["json"]
            assert payload["email"] == "student@university.edu.hk"
            assert payload["token"] == "123456"
            assert payload["type"] == "email"


def test_verify_code_rejects_invalid_and_tampered_tokens():
    denied = Mock(status_code=401)
    with patch("utils.email_verify._cfg", return_value=("https://example.supabase.co", "anon-key")):
        with patch("utils.email_verify.requests.post", return_value=denied) as post:
            assert verify_code("student@university.edu.hk", "000000") is False
            post.assert_called_once()

        with patch("utils.email_verify.requests.post") as post:
            assert verify_code("student@university.edu.hk", "12ab56") is False
            assert verify_code("student@university.edu.hk", "<script>") is False
            assert verify_code("student@university.edu.hk", "") is False
            post.assert_not_called()


def test_verify_code_requires_configured_backend():
    with patch("utils.email_verify._cfg", return_value=("", "")):
        with patch("utils.email_verify.requests.post") as post:
            assert verify_code("student@university.edu.hk", "123456") is False
            post.assert_not_called()
