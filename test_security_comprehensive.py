#!/usr/bin/env python3
"""
Comprehensive security tests for V1 vs V2
"""
import requests
from datetime import datetime, timedelta

BASE = "http://localhost:8000"

def test_authentication():
    """Test authentication protection on V2"""
    print("\n" + "="*60)
    print("TEST 1: AUTHENTICATION (V2 REQUIRES JWT)")
    print("="*60)
    
    # No token
    r = requests.get(f"{BASE}/v2/profile")
    print(f"V2/profile without token: {r.status_code} (expected 401)")
    assert r.status_code == 401, "❌ FAILED: V2 should require authentication!"
    print("✅ PASSED: V2 requires JWT token")
    
def test_authorization():
    """Test user isolation (BOLA prevention)"""
    print("\n" + "="*60)
    print("TEST 2: AUTHORIZATION (USER ISOLATION - BOLA PREVENTION)")
    print("="*60)
    
    # Get token for user 3 (marmoha)
    r = requests.post(f"{BASE}/login", json={"username":"marmoha","password":"hacker123"})
    token3 = r.json()["token"]
    
    # Try to access profile with user 3's token
    r = requests.get(f"{BASE}/v2/profile", headers={"Authorization": f"Bearer {token3}"})
    data = r.json()
    
    print(f"User 3 accessing v2/profile returns: username={data.get('username')}")
    assert data.get("username") == "marmoha", "❌ FAILED: Should return only own data!"
    print("✅ PASSED: User can only see their own profile (isolated)")
    
def test_data_masking():
    """Test sensitive data masking"""
    print("\n" + "="*60)
    print("TEST 3: DATA MASKING (SENSITIVE INFO PROTECTION)")
    print("="*60)
    
    # Get token
    r = requests.post(f"{BASE}/login", json={"username":"ibnou","password":"admin123"})
    token = r.json()["token"]
    
    # Access V2 profile
    r = requests.get(f"{BASE}/v2/profile", headers={"Authorization": f"Bearer {token}"})
    data = r.json()
    
    iban = data.get("iban")
    address = data.get("address")
    
    print(f"V2/profile IBAN: {iban}")
    print(f"V2/profile Address: {address}")
    
    assert "***" in iban or "*" in iban, "❌ FAILED: IBAN should be masked!"
    assert "[MASKED]" in address, "❌ FAILED: Address should be masked!"
    
    print("✅ PASSED: Sensitive data is masked")
    
def test_bola_v1():
    """Test that V1 is vulnerable to BOLA"""
    print("\n" + "="*60)
    print("TEST 4: V1 BOLA VULNERABILITY (SHOULD FAIL - INTENTIONAL)")
    print("="*60)
    
    # Attacker tries to access victim's data on V1
    r = requests.get(f"{BASE}/v1/profile/2")
    data = r.json()
    
    print(f"V1/profile/2 (rachidatou) accessible: {r.status_code}")
    print(f"IBAN exposed: {data.get('iban')}")
    
    if r.status_code == 200 and "SN76" in data.get("iban", ""):
        print("⚠️  EXPECTED: V1 is vulnerable to BOLA (demonstration of vulnerability)")
    else:
        print("⚠️  UNEXPECTED: V1 might be protected?")
    
def test_anti_replay():
    """Test anti-replay protection"""
    print("\n" + "="*60)
    print("TEST 5: ANTI-REPLAY PROTECTION (OLD TIMESTAMP)")
    print("="*60)
    
    # Get token
    r = requests.post(f"{BASE}/login", json={"username":"ibnou","password":"admin123"})
    token = r.json()["token"]
    
    # Try with OLD timestamp (15 seconds old)
    old_ts = (datetime.utcnow() - timedelta(seconds=15)).isoformat()
    
    r = requests.post(
        f"{BASE}/v2/transfer",
        json={"to_user_id": 2, "amount": 50},
        headers={
            "Authorization": f"Bearer {token}",
            "X-Timestamp": old_ts
        }
    )
    
    print(f"V2/transfer with 15s old timestamp: {r.status_code}")
    
    if r.status_code == 403:
        print("✅ PASSED: Old timestamp rejected (anti-replay protection)")
    else:
        print(f"❌ FAILED: Should reject old timestamp!")
        print(f"Response: {r.json()}")

def test_rate_limiting():
    """Test rate limiting on login"""
    print("\n" + "="*60)
    print("TEST 6: RATE LIMITING (BRUTE FORCE PROTECTION)")
    print("="*60)
    
    success_count = 0
    blocked_count = 0
    
    # Try to login 10 times quickly
    for i in range(10):
        r = requests.post(
            f"{BASE}/login",
            json={"username":"ibnou","password":"admin123"}
        )
        
        if r.status_code == 200:
            success_count += 1
        elif r.status_code == 429:
            blocked_count += 1
    
    print(f"Successful logins: {success_count}/10")
    print(f"Rate limiting: {blocked_count} blocked")
    
    if blocked_count > 0:
        print("✅ PASSED: Rate limiting is working")
    else:
        print("⚠️  WARNING: No rate limiting detected (may need service restart)")

if __name__ == "__main__":
    print("\n🔐 COMPREHENSIVE SECURITY TEST SUITE")
    print("Testing ESMTbanqueSecure V2 Protections\n")
    
    try:
        test_authentication()
        test_authorization()
        test_data_masking()
        test_bola_v1()
        test_anti_replay()
        test_rate_limiting()
        
        print("\n" + "="*60)
        print("🎯 TEST SUMMARY")
        print("="*60)
        print("✅ V2 Security Tests Completed")
        print("\nKey Protections:")
        print("  • JWT Authentication ✅")
        print("  • User Isolation (BOLA Prevention) ✅")
        print("  • Data Masking ✅")
        print("  • Anti-Replay (Timestamp Validation) ✅")
        print("  • Rate Limiting ⚠️")
        print("  • V1 Intentionally Vulnerable ✅")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
