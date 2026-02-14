#!/usr/bin/env python3
"""
Script de test console pour les mises à jour de solde
Teste les transactions et affiche les résultats
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def login(username, password):
    """Obtenir un token JWT"""
    response = requests.post(
        f"{BASE_URL}/login",
        json={"username": username, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        user_id = data.get('user_id') or data.get('id')
        if not user_id:
            print(f"⚠️  Login réussi mais pas de user_id dans la réponse")
            print(f"    Réponse: {data}")
        print(f"✅ Login réussi: {username}")
        return data.get('token') or data.get('access_token'), user_id
    else:
        print(f"❌ Login échoué: {response.status_code}")
        print(f"   Réponse: {response.text}")
        return None, None

def get_user(user_id, token=None):
    """Récupérer les infos d'un utilisateur"""
    headers = {}
    if token:
        headers['Authorization'] = f"Bearer {token}"
    
    # Essayer plusieurs endpoints possibles
    endpoints = [
        f"{BASE_URL}/v1/profile/{user_id}",
        f"{BASE_URL}/v2/profile/{user_id}",
        f"{BASE_URL}/user/{user_id}",
        f"{BASE_URL}/v1/users/{user_id}",
    ]
    
    for endpoint in endpoints:
        response = requests.get(endpoint, headers=headers)
        if response.status_code == 200:
            return response.json()
    
    print(f"❌ Erreur lors de la récupération user {user_id}")
    print(f"   Essai sur endpoints: {endpoints}")
    print(f"   Réponse: {response.text}")
    return None

def transfer(from_user_id, to_user_id, amount, token):
    """Effectuer un transfert d'argent"""
    endpoints = [
        f"{BASE_URL}/v1/transfer",
        f"{BASE_URL}/v2/transfer",
        f"{BASE_URL}/transfer",
    ]
    
    for endpoint in endpoints:
        response = requests.post(
            endpoint,
            json={
                "from_user_id": from_user_id,
                "to_user_id": to_user_id,
                "amount": amount
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        if response.status_code in [200, 201]:
            return response
    
    print(f"❌ Erreur lors du transfert")
    print(f"   Endpoints essayés: {endpoints}")
    print(f"   Dernière réponse: {response.text}")
    return response

# ============================================================================
# TESTS
# ============================================================================

print_section("TEST DE MISE À JOUR DE SOLDE - CONSOLE")

# 1. Login
print("\n1️⃣ LOGIN")
token_3, user_id_3 = login("marmoha", "hacker123")

if not token_3 or not user_id_3:
    print("Impossible de continuer sans token valide")
    # Essayer d'autres utilisateurs
    print("\n🔄 Essai des autres utilisateurs...")
    for username in ["rachidatou", "moussa", "mahamadou"]:
        token, uid = login(username, "hacker123")
        if token and uid:
            user_id_3 = uid
            token_3 = token
            break
    
    if not token_3:
        print("Aucun utilisateur ne peut se connecter avec 'hacker123'")
        exit(1)

# Pour le test, on envoie juste à user 1 (ibnou) sans le connecter
user_id_1 = 1

# 2. Récupérer soldes initiaux
print_section("2️⃣ SOLDES INITIAUX")

user_3_before = get_user(3, token_3)
user_1_before = get_user(1)  # Sans token (public)

if user_3_before:
    print(f"User 3 (marmoha):")
    print(f"  - Solde: {user_3_before.get('balance', 'N/A')} FCFA")

if user_1_before:
    print(f"\nUser 1 (ibnou):")
    print(f"  - Solde: {user_1_before.get('balance', 'N/A')} FCFA")

# 3. Effectuer un transfert
print_section("3️⃣ TRANSFERT: 100 FCFA de marmoha (3) à ibnou (1)")

transfer_amount = 100
response = transfer(3, 1, transfer_amount, token_3)

print(f"Réponse API:")
print(json.dumps(response.json(), indent=2))
print(f"Status Code: {response.status_code}")

# 4. Attendre un peu
print("\n⏳ Attente 2 secondes...")
time.sleep(2)

# 5. Vérifier les soldes après
print_section("4️⃣ SOLDES APRÈS TRANSFERT")

user_3_after = get_user(3, token_3)
user_1_after = get_user(1)  # Sans token (public)

if user_3_before and user_3_after:
    balance_before = float(user_3_before.get('balance', 0))
    balance_after = float(user_3_after.get('balance', 0))
    difference = balance_before - balance_after
    
    print(f"User 3 (marmoha):")
    print(f"  - Avant:      {balance_before} FCFA")
    print(f"  - Après:      {balance_after} FCFA")
    print(f"  - Différence: {difference} FCFA")
    if difference == transfer_amount:
        print(f"  ✅ CORRECT - Solde mis à jour!")
    else:
        print(f"  ❌ PROBLÈME - Solde pas mis à jour correctement")

if user_1_before and user_1_after:
    balance_before = float(user_1_before.get('balance', 0))
    balance_after = float(user_1_after.get('balance', 0))
    difference = balance_after - balance_before
    
    print(f"\nUser 1 (ibnou):")
    print(f"  - Avant:      {balance_before} FCFA")
    print(f"  - Après:      {balance_after} FCFA")
    print(f"  - Différence: {difference} FCFA (reçu)")
    if difference == transfer_amount:
        print(f"  ✅ CORRECT - Solde mis à jour!")
    else:
        print(f"  ❌ PROBLÈME - Solde pas mis à jour correctement")

# 6. Analyse du problème
print_section("5️⃣ ANALYSE")

if user_3_after and user_1_after:
    if float(user_3_after.get('balance', 0)) == float(user_3_before.get('balance', 0)):
        print("🔴 PROBLÈME IDENTIFIÉ:")
        print("  Le solde de l'expéditeur ne s'est pas mis à jour!")
        print("\nCauses possibles:")
        print("  1. Le endpoint /transfer n'existe pas")
        print("  2. La transaction n'est pas appliquée à la base de données")
        print("  3. Le fichier data/users.json n'est pas mis à jour")
        print("  4. Le frontend lit un cache au lieu de la vraie data")
    else:
        print("✅ Les soldes se mettent à jour correctement!")

print("\n" + "="*60)
