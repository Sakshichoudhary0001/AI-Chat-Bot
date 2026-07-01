from app.core.security import create_password_hash, verify_password
from app.main import app
from app.services.llm_service import generate_chat_response


def test_app_imports_successfully():
    assert app is not None


def test_password_hashing_round_trip():
    password = "super-secret"
    hashed = create_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


def test_fallback_chat_response_is_helpful():
    response = generate_chat_response("What is product pricing?", [], "")
    assert "pricing" in response.lower() or "support" in response.lower()
