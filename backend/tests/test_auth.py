import pytest
from datetime import datetime, timedelta
from jose import JWTError

from utils.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_refresh_token,
)

def test_password_hashing_and_verification():
    """
    Verifies that hash_password generates a valid bcrypt hash and verify_password correctly validates it.
    """
    password = "SuperSecretPassword123"
    
    # Hash the password
    hashed = hash_password(password)
    assert hashed != password
    assert len(hashed) > 20
    
    # Correct password should verify
    assert verify_password(password, hashed) is True
    
    # Incorrect password should fail
    assert verify_password("WrongPassword", hashed) is False
    assert verify_password("", hashed) is False
    
    # Invalid hash format should fail gracefully
    assert verify_password(password, "invalid_hash_string") is False

def test_jwt_access_tokens():
    """
    Tests JWT access token creation and decoding.
    """
    user_data = {"sub": "student_1", "email": "student@test.com"}
    
    # Create token
    token = create_access_token(user_data)
    assert isinstance(token, str)
    assert len(token) > 20
    
    # Decode and check claims
    payload = decode_access_token(token)
    assert payload["sub"] == "student_1"
    assert payload["email"] == "student@test.com"
    assert payload["type"] == "access"
    assert "exp" in payload

def test_jwt_access_token_validation_failures():
    """
    Verifies that decoding invalid tokens raises JWTError.
    """
    # 1. Invalid signature/token
    with pytest.raises(JWTError):
        decode_access_token("invalid.token.payload")
        
    # 2. Wrong token type (e.g. refresh payload encoded as JWT but with type refresh)
    from jose import jwt
    from config import get_settings
    settings = get_settings()
    
    wrong_payload = {"sub": "student_1", "type": "refresh", "exp": datetime.utcnow() + timedelta(minutes=15)}
    wrong_token = jwt.encode(wrong_payload, settings.secret_key, algorithm="HS256")
    
    with pytest.raises(JWTError, match="Not an access token"):
        decode_access_token(wrong_token)

def test_refresh_tokens():
    """
    Tests generation and hashing of secure refresh tokens.
    """
    raw, hashed = generate_refresh_token()
    
    assert len(raw) > 20
    assert len(hashed) == 64  # SHA256 hex digest length
    
    # Verify manual hashing matches
    manual_hashed = hash_refresh_token(raw)
    assert manual_hashed == hashed
