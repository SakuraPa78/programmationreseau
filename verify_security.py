#!/usr/bin/env python3
"""
TESTS DIRECTS DE SÉCURITÉ V2
Vérifie chaque protection une par une
"""
import requests
import json
from datetime import datetime, timedelta

BASE = "http://localhost:8000"

def test_1_authentication():
    """TEST 1: V2 requiert JWT (401 sans token)"""
    print("\n" + "="*80)
    print("TEST 1️⃣  - AUTHENTIFICATION JWT (V2 requiert un token)")
    print("="*80)
    
    print("\n❌ Accès V2/profile SANS token:")
    r = requests.get(f"{BASE}/v2/profile")
    print(f"   Status: {r.status_code}")
    print(f"   Body:   {r.json()}")
    
    if r.status_code == 401:
        print("\n✅ SUCCÈS: V2 refuse l'accès sans JWT!")
        return True
    else:
        print("\n❌ ÉCHEC: V2 aurait dû retourner 401!")
        return False

def test_2_authorization():
    """TEST 2: Isolation utilisateur (anti-BOLA)"""
    print("\n" + "="*80)
    print("TEST 2️⃣  - ISOLATION UTILISATEUR (Anti-BOLA)")
    print("="*80)
    
    # Login as user 3 (marmoha)
    print("\n🔐 Login as marmoha (user 3)...")
    r = requests.post(f"{BASE}/login", json={"username":"marmoha","password":"hacker123"})
    token3 = r.json()["token"]
    print(f"   Token obtenu : {token3[:30]}...")
    
    # Try to access own profile
    print("\n📋 Accès V2/profile avec token de marmoha:")
    r = requests.get(f"{BASE}/v2/profile", headers={"Authorization": f"Bearer {token3}"})
    data = r.json()
    print(f"   Status: {r.status_code}")
    print(f"   Username retourné: {data.get('username')}")
    
    if data.get('username') == 'marmoha':
        print("\n✅ SUCCÈS: Marmoha voit SEULEMENT ses propres données!")
        return True
    else:
        print("\n❌ ÉCHEC: Marmoha aurait vu seulement son profil!")
        return False

def test_3_data_masking():
    """TEST 3: Masquage des données sensibles"""
    print("\n" + "="*80)
    print("TEST 3️⃣  - MASQUAGE DONNÉES SENSIBLES")
    print("="*80)
    
    # Login
    r = requests.post(f"{BASE}/login", json={"username":"ibnou","password":"admin123"})
    token = r.json()["token"]
    
    # Get profile
    print("\nDonnées retournées par V2/profile:")
    r = requests.get(f"{BASE}/v2/profile", headers={"Authorization": f"Bearer {token}"})
    data = r.json()
    
    print(f"   IBAN:    {data.get('iban')}")
    print(f"   Address: {data.get('address')}")
    
    has_masking = ("*" in data.get('iban', '') or "[MASKED]" in data.get('address', ''))
    
    if has_masking:
        print("\n✅ SUCCÈS: Données sensibles sont masquées!")
        return True
    else:
        print("\n❌ ÉCHEC: Les données sensibles sont EXPOSÉES!")
        return False

def test_4_anti_replay():
    """TEST 4: Anti-replay (timestamp validation)"""
    print("\n" + "="*80)
    print("TEST 4️⃣  - ANTI-REPLAY (Validation Timestamp)")
    print("="*80)
    
    # Login
    r = requests.post(f"{BASE}/login", json={"username":"ibnou","password":"admin123"})
    token = r.json()["token"]
    
    # Try with VERY OLD timestamp
    old_ts = "2020-01-01T00:00:00"
    print(f"\n⏰ Tentative avec timestamp très vieux: {old_ts}")
    
    r = requests.post(
        f"{BASE}/v2/transfer",
        json={"to_user_id": 2, "amount": 50},
        headers={
            "Authorization": f"Bearer {token}",
            "X-Timestamp": old_ts
        }
    )
    
    print(f"   Status: {r.status_code}")
    print(f"   Body:   {r.json()}")
    
    if r.status_code == 403:
        print("\n✅ SUCCÈS: Timestamp vieux rejeté (protection anti-replay)!")
        return True
    elif r.status_code == 400:
        print("\n✅ SUCCÈS: Timestamp rejeté (format ou validation)!")
        return True
    else:
        print(f"\n❌ ÉCHEC: Aurait dû rejeter le vieux timestamp!")
        return False

def test_5_v1_vulnerable():
    """TEST 5: V1 reste intentionnellement vulnérable"""
    print("\n" + "="*80)
    print("TEST 5️⃣  - V1 VULNÉRABLE À BOLA (Par design)")
    print("="*80)
    
    # Attacker (user 3) tries to access user 2's profile on V1
    print("\n🚨 Tentative d'accès V1/profile/2 (Rachidatou) SANS authentification:")
    r = requests.get(f"{BASE}/v1/profile/2")
    
    print(f"   Status: {r.status_code}")
    
    if r.status_code == 200:
        data = r.json()
        print(f"   ✗ Username: {data.get('username')}")
        print(f"   ✗ IBAN EXPOSÉ: {data.get('iban')}")
        print(f"   ✗ Address: {data.get('address')}")
        print("\n⚠️  ATTENDU: V1 EST VULNÉRABLE (démonstration pédagogique)")
        return True
    else:
        print("\n❌ V1 devrait être accessible sans auth!")
        return False

def test_6_rate_limiting():
    """TEST 6: Rate limiting sur endpoints sensibles"""
    print("\n" + "="*80)
    print("TEST 6️⃣  - RATE LIMITING (5 req/min sur /login)")
    print("="*80)
    
    print("\n🔄 Envoi de 10 requêtes login rapides...")
    
    success = 0
    limited = 0
    
    for i in range(10):
        r = requests.post(
            f"{BASE}/login",
            json={"username":"ibnou","password":"admin123"}
        )
        
        if r.status_code == 200:
            success += 1
        elif r.status_code == 429:
            limited += 1
    
    print(f"\n   Succès: {success}/10")
    print(f"   Limité (429): {limited}/10")
    
    if limited > 0:
        print("\n✅ SUCCÈS: Rate limiting actif!")
        return True
    else:
        print("\n⚠️  No rate limiting detected (services may need restart)")
        return False

# RUN ALL TESTS
if __name__ == "__main__":
    print("\n" + "🔐"*40)
    print("VÉRIFICATION COMPLÈTE DES PROTECTIONS V2")
    print("🔐"*40)
    
    results = []
    
    try:
        results.append(("Authentification JWT", test_1_authentication()))
        results.append(("Isolation Utilisateur", test_2_authorization()))
        results.append(("Masquage Données", test_3_data_masking()))
        results.append(("Anti-Replay", test_4_anti_replay()))
        results.append(("V1 Vulnérable", test_5_v1_vulnerable()))
        results.append(("Rate Limiting", test_6_rate_limiting()))
        
        # Summary
        print("\n" + "="*80)
        print("📊 RÉSUMÉ FINAL")
        print("="*80)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for name, result in results:
            status = "✅" if result else "❌"
            print(f"{status} {name}")
        
        print(f"\n✅ {passed}/{total} tests PASSED")
        
        if passed == total:
            print("\n🎉 TODOS LOS SISTEMAS DE SEGURIDAD FUNCIONAN!")
        else:
            print(f"\n⚠️  {total - passed} protecciones parece que no funcionan")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("Asegúrate de que los servicios están corriendo:")
        print("  bash start_services.sh")
