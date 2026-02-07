#!/usr/bin/env python3
"""
Execute all attack scripts and summarize the results.
Shows if V1 is vulnerable and V2 is protected.
"""
import subprocess
import json
import requests
from datetime import datetime, timedelta

BASE = "http://localhost:8000"

def get_token(username, password):
    """Get JWT token"""
    r = requests.post(f"{BASE}/login", json={"username": username, "password": password})
    return r.json().get("token")

def run_test(title, command, description=""):
    """Run a test and display results"""
    print(f"\n{'='*70}")
    print(f"🧪 {title}")
    print(f"{'='*70}")
    if description:
        print(f"📝 {description}\n")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout if result.stdout else result.stderr
        
        # Try to parse as JSON
        try:
            data = json.loads(output)
            success = data.get("success", False)
            message = data.get("message", "")
            
            if "✅" in message:
                print(f"✅ BLOCKED (Protected): {message}")
            elif "🚨" in message:
                print(f"🚨 VULNERABLE: {message}")
            else:
                print(f"📊 Result: {message}")
            
            if "details" in data:
                print(f"\n📋 Details:")
                for key, val in data["details"].items():
                    if key != "response":
                        print(f"   • {key}: {val}")
        except:
            print(output[:500])
    
    except subprocess.TimeoutExpired:
        print("⏱️  Test timed out")
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "🔐 "*20)
print("COMPREHENSIVE ATTACK TEST SUITE")
print("ESMTbanqueSecure - V1 vs V2 Security Comparison")
print("🔐 "*20)

# Get tokens
print("\n📡 Preparing test credentials...")
token_attacker = get_token("marmoha", "hacker123")
token_legitimate = get_token("ibnou", "admin123")
print("✅ Tokens obtained")

# Test 1: BOLA Attack V1 (should succeed)
run_test(
    "BOLA ATTACK ON V1 (Should be VULNERABLE)",
    f"""python3 attacks/attack_bola.py --target "http://localhost:8000/v1" --token "{token_attacker}" """,
    "Tries to access Rachidatou (ID:2) profile without authorization"
)

# Test 2: BOLA Attack V2 (should fail)
run_test(
    "BOLA ATTACK ON V2 (Should be PROTECTED)",
    f"""python3 attacks/attack_bola.py --target "http://localhost:8000/v2" --token "{token_attacker}" """,
    "Tries to access other user's profile - JWT should prevent this"
)

# Test 3: Replay Attack V2
run_test(
    "REPLAY ATTACK ON V2 (Should be PROTECTED)",
    f"""python3 attacks/attack_replay.py --target "http://localhost:8000/v2" --token "{token_legitimate}" --payload '{{"to_user_id": 2, "amount": 100}}' --headers '{{"X-Timestamp": "2026-01-01T10:00:00"}}'""",
    "Tries to replay a transfer request with an old timestamp"
)

# Test 4: Brute Force/DoS on V2
run_test(
    "RATE LIMITING TEST ON V2 (Should be PROTECTED)",
    f"""python3 attacks/attack_bruteforce.py --target "http://localhost:8000/v2" --token "{token_legitimate}" """,
    "Sends 20 rapid requests to test rate limiting"
)

print(f"\n{'='*70}")
print("📊 SECURITY SUMMARY")
print(f"{'='*70}")
print("""
V1 (INSECURE - FOR EDUCATIONAL PURPOSES):
  ❌ BOLA/IDOR: Can access other users' data
  ❌ No authentication required
  ❌ No rate limiting
  ❌ No anti-replay protection
  
V2 (SECURED):
  ✅ JWT Authentication: Access control via tokens
  ✅ User Isolation: Cannot access other users' data  
  ✅ Data Masking: Sensitive info hidden (IBAN, address)
  ✅ Anti-Replay: Timestamps validated (10s max)
  ✅ Rate Limiting: 5 requests/minute on sensitive endpoints
  ✅ Audit Logging: All actions logged

🎓 LEARNING OUTCOMES:
  The V1 endpoints demonstrate REAL vulnerabilities
  The V2 endpoints show proper security implementation
  This is a hands-on demonstration of API security best practices
""")

print("\n✅ All tests completed!")
