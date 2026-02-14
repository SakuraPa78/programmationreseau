#!/usr/bin/env python3
"""
Script simple pour tester une attaque replay

Scénario:
1. Effectuer un transfert
2. Attendre que le timestamp expire (>10 secondes)
3. Rejouer la même requête
4. Vérifier si la deuxième transaction passe (V1) ou est bloquée (V2)
"""

import requests
import json
import time
import sys

BASE_URL = "http://127.0.0.1:8000"

def print_header(text):
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def check_balance(user_id, version="v1"):
    """Récupérer le solde d'un utilisateur"""
    resp = requests.get(f"{BASE_URL}/{version}/profile/{user_id}")
    if resp.status_code == 200:
        return resp.json()["balance"]
    return None

def test_replay_v1():
    """Tester l'attaque replay sur V1 (vulnérable)"""
    print_header("ATTAQUE REPLAY - V1 (VULNÉRABLE - PAS DE PROTECTION)")
    
    victim_id = 1
    attacker_id = 3
    amount = 50
    
    # Soldes avant
    balance_victim_before = check_balance(victim_id, "v1")
    balance_attacker_before = check_balance(attacker_id, "v1")
    
    print(f"Soldes AVANT:")
    print(f"  Victime (user {victim_id}):    {balance_victim_before} FCFA")
    print(f"  Attaquant (user {attacker_id}): {balance_attacker_before} FCFA")
    
    # Payload de la requête
    payload = {
        "to_user_id": victim_id,
        "amount": amount,
        "from_user_id": attacker_id
    }
    
    print(f"\n1️⃣  Premier transfert: {attacker_id} → {victim_id} ({amount} FCFA)")
    resp1 = requests.post(
        f"{BASE_URL}/v1/transfer",
        json=payload
    )
    print(f"   Réponse: {resp1.json() if resp1.status_code == 200 else resp1.text}")
    
    # Vérifier les soldes après le 1er transfert
    balance_victim_1 = check_balance(victim_id, "v1")
    balance_attacker_1 = check_balance(attacker_id, "v1")
    
    print(f"\n   Soldes après 1er transfert:")
    print(f"   Victime: {balance_victim_before} → {balance_victim_1} (diff: +{balance_victim_1 - balance_victim_before})")
    print(f"   Attaquant: {balance_attacker_before} → {balance_attacker_1} (diff: {balance_attacker_1 - balance_attacker_before})")
    
    # Attendre que le timestamp expire
    print(f"\n2️⃣  Attendre 12 secondes (pour que le timestamp expire)...")
    for i in range(12, 0, -1):
        print(f"   ⏳ {i}s...", end='\r')
        time.sleep(1)
    print("   ✓ Temps écoulé                 ")
    
    # Rejouer la MÊME requête
    print(f"\n3️⃣  Rejouer la MÊME requête...")
    resp2 = requests.post(
        f"{BASE_URL}/v1/transfer",
        json=payload
    )
    print(f"   Réponse: {resp2.json() if resp2.status_code == 200 else resp2.text}")
    
    # Vérifier les soldes après le rejeu
    balance_victim_2 = check_balance(victim_id, "v1")
    balance_attacker_2 = check_balance(attacker_id, "v1")
    
    print(f"\n4️⃣  Soldes après rejeu:")
    print(f"   Victime: {balance_victim_1} → {balance_victim_2} (diff: +{balance_victim_2 - balance_victim_1})")
    print(f"   Attaquant: {balance_attacker_1} → {balance_attacker_2} (diff: {balance_attacker_2 - balance_attacker_1})")
    
    # Résultat
    print(f"\n5️⃣  RÉSULTAT:")
    if balance_victim_2 > balance_victim_1:
        print(f"   🚨 VULNÉRABILITÉ CONFIRMÉE!")
        print(f"   La requête a été acceptée deux fois!")
        print(f"   L'attaquant a transféré {amount * 2} FCFA au total (2x50)")
        print(f"   La victime a reçu le double!")
        return True
    else:
        print(f"   ✅ Protection fonctionnelle")
        print(f"   La deuxième requête n'a pas été acceptée")
        return False

if __name__ == "__main__":
    success = test_replay_v1()
    sys.exit(0 if success else 1)
