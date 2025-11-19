import pytest
from datetime import timedelta

from app.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    is_token_version_valid,
)


def test_get_password_hash():
    # Normal case
    hashed = get_password_hash("mypassword")
    assert isinstance(hashed, str)
    assert hashed != "mypassword"
    
    # Different hashes for same password (due to salt)
    hashed2 = get_password_hash("mypassword")
    assert hashed != hashed2
    
    # Edge case: empty string should raise ValueError
    with pytest.raises(ValueError) as exc:
        get_password_hash("")
    assert "password must be a non-empty string" in str(exc.value)
    
    # Edge case: non-string
    with pytest.raises(ValueError):
        get_password_hash(None)


def test_verify_password():
    password = "testpass123"
    hashed = get_password_hash(password)
    
    # Correct password
    assert verify_password(password, hashed)
    
    # Wrong password
    assert not verify_password("wrongpass", hashed)
    
    # Empty hash
    assert not verify_password(password, "")
    
    # Invalid hash format
    assert not verify_password(password, "invalid_hash")
    
    # Edge case: None hash
    assert not verify_password(password, None)


def test_create_access_token():
    # Basic token
    token = create_access_token(123, token_version=1)
    assert isinstance(token, str)
    
    decoded = decode_token(token)
    assert decoded["sub"] == "123"
    assert decoded["type"] == "access"
    assert decoded["tv"] == 1
    assert "exp" in decoded
    assert "iat" in decoded
    
    # Token with custom expiry
    token_custom = create_access_token(456, token_version=2, expires_delta=timedelta(minutes=60))
    decoded_custom = decode_token(token_custom)
    assert decoded_custom["sub"] == "456"
    assert decoded_custom["tv"] == 2
    
    # Token with extra claims
    token_extra = create_access_token(789, token_version=3, extra_claims={"role": "admin"})
    decoded_extra = decode_token(token_extra)
    assert decoded_extra["sub"] == "789"
    assert decoded_extra["role"] == "admin"


def test_create_refresh_token():
    # Basic token
    token = create_refresh_token(111, token_version=5)
    assert isinstance(token, str)
    
    decoded = decode_token(token)
    assert decoded["sub"] == "111"
    assert decoded["type"] == "refresh"
    assert decoded["tv"] == 5
    
    # Token with custom expiry
    token_custom = create_refresh_token(222, token_version=6, expires_delta=timedelta(days=30))
    decoded_custom = decode_token(token_custom)
    assert decoded_custom["sub"] == "222"
    assert decoded_custom["tv"] == 6
    
    # Token with extra claims
    token_extra = create_refresh_token(333, token_version=7, extra_claims={"device": "mobile"})
    decoded_extra = decode_token(token_extra)
    assert decoded_extra["device"] == "mobile"


def test_create_token_pair():
    tokens = create_token_pair(999, token_version=10)
    
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert "token_type" in tokens
    assert tokens["token_type"] == "bearer"
    
    # Verify both tokens
    access_decoded = decode_token(tokens["access_token"])
    assert access_decoded["sub"] == "999"
    assert access_decoded["type"] == "access"
    assert access_decoded["tv"] == 10
    
    refresh_decoded = decode_token(tokens["refresh_token"])
    assert refresh_decoded["sub"] == "999"
    assert refresh_decoded["type"] == "refresh"
    assert refresh_decoded["tv"] == 10
    
    # Token pair with extra claims
    tokens_extra = create_token_pair(888, token_version=11, extra_claims={"org": "acme"})
    access_extra = decode_token(tokens_extra["access_token"])
    assert access_extra["org"] == "acme"


def test_decode_token():
    token = create_access_token(777, token_version=20)
    
    # Normal decode
    decoded = decode_token(token)
    assert decoded["sub"] == "777"
    assert decoded["tv"] == 20
    
    # Decode without verifying expiry
    decoded_no_verify = decode_token(token, verify_exp=False)
    assert decoded_no_verify["sub"] == "777"
    
    # Invalid token should raise exception
    with pytest.raises(Exception):
        decode_token("invalid.token.here")


def test_is_token_version_valid():
    # Valid version
    token = create_access_token(100, token_version=5)
    decoded = decode_token(token)
    assert is_token_version_valid(decoded, 5)
    
    # Invalid version
    assert not is_token_version_valid(decoded, 6)
    
    # Missing tv claim
    assert not is_token_version_valid({}, 5)
    
    # Invalid tv format
    assert not is_token_version_valid({"tv": "invalid"}, 5)
    
    # Handles None
    assert not is_token_version_valid({"tv": None}, 5)


def test_password_hashing_verification_integration():
    """Test complete flow of hashing and verification"""
    passwords = ["short", "verylongpasswordwithmanycharacters123!@#", "пароль", "pass word"]
    
    for pwd in passwords:
        hashed = get_password_hash(pwd)
        assert verify_password(pwd, hashed)
        assert not verify_password(pwd + "x", hashed)


def test_token_version_invalidation():
    """Test that incrementing token version invalidates old tokens"""
    user_id = 500
    
    # Create tokens with version 1
    tokens_v1 = create_token_pair(user_id, token_version=1)
    decoded_v1 = decode_token(tokens_v1["access_token"])
    
    # Version 1 token should be valid for version 1
    assert is_token_version_valid(decoded_v1, 1)
    
    # Version 1 token should NOT be valid for version 2
    assert not is_token_version_valid(decoded_v1, 2)
    
    # Create new tokens with version 2
    tokens_v2 = create_token_pair(user_id, token_version=2)
    decoded_v2 = decode_token(tokens_v2["access_token"])
    
    # Version 2 token should be valid for version 2
    assert is_token_version_valid(decoded_v2, 2)
    
    # Version 2 token should NOT be valid for version 1
    assert not is_token_version_valid(decoded_v2, 1)
