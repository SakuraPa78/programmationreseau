#!/usr/bin/env python3
"""Script pour trouver les vrais mots de passe de tous les utilisateurs"""
import requests

USERS = ['ibnou', 'rachidatou', 'marmoha', 'moussa', 'mahamadou']
PASSWORDS = [
    '123456', 'password', 'admin', '12345678', 'qwerty',
    '123', 'abc123', 'password123', 'admin123', '1234',
    'pwd123', 'hacker123', 'test123', 'user123', 'pass123'
]

print("🔍 Recherche des vrais mots de passe...\n")

for user in USERS:
    print(f"Testing {user}...")
    for pwd in PASSWORDS:
        try:
            response = requests.post(
                'http://127.0.0.1:8000/login',
                json={'username': user, 'password': pwd},
                timeout=2
            )
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"  ✅ {user}: {pwd}")
                    break
        except:
            pass
    else:
        print(f"  ❌ {user}: NOT FOUND")

print("\n✅ Recherche terminée!")
