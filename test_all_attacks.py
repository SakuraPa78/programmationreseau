#!/usr/bin/env python3
"""
Test complet de toutes les attaques (V1 et V2)
Vérifie que les attaques fonctionnent sur V1 et sont bloquées sur V2
"""

import requests
import json
import sys

# Couleurs ANSI
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

API_BASE = "http://127.0.0.1:8000"
AUTH_BASE = "http://127.0.0.1:8001"

def print_test(name, passed, details=""):
    """Affiche le résultat d'un test"""
    if passed:
        print(f"{Colors.GREEN}✅ {name}{Colors.RESET}")
    else:
        print(f"{Colors.RED}❌ {name}{Colors.RESET}")
    if details:
        print(f"   {details}")

def get_token():
    """Récupère un token JWT pour les tests V2"""
    try:
        response = requests.post(f"{AUTH_BASE}/login", json={
            "username": "marmoha",
            "password": "hacker123"
        }, timeout=5)
        data = response.json()
        return data.get('token', '')
    except Exception as e:
        print(f"{Colors.RED}Erreur lors de la récupération du token: {e}{Colors.RESET}")
        return None

def test_bola_v1():
    """Test attaque BOLA sur V1 (doit réussir)"""
    print(f"\n{Colors.CYAN}═══ TEST BOLA V1 (doit réussir) ═══{Colors.RESET}")
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "bola",
            "target_url": f"{API_BASE}/v1/profile",
            "attacker_user_id": 3,
            "target_user_id": 2
        }, timeout=10)
        
        data = response.json()
        success = data.get('success', False)
        
        print_test(
            "BOLA V1 - Attaque réussie",
            success == True,
            f"Détails: {data.get('message', 'N/A')}"
        )
        
        if success:
            stolen_data = data.get('details', {}).get('stolen_data', {})
            print(f"   {Colors.YELLOW}Données volées: username={stolen_data.get('username')}, balance={stolen_data.get('balance')}{Colors.RESET}")
        
        return success
    except Exception as e:
        print_test("BOLA V1", False, f"Erreur: {e}")
        return False

def test_bola_v2():
    """Test attaque BOLA sur V2 (doit échouer)"""
    print(f"\n{Colors.CYAN}═══ TEST BOLA V2 (doit échouer) ═══{Colors.RESET}")
    token = get_token()
    if not token:
        print_test("BOLA V2", False, "Impossible d'obtenir le token")
        return False
    
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "bola",
            "target_url": f"{API_BASE}/v2/profile",
            "token": token,
            "attacker_user_id": 3,
            "target_user_id": 2
        }, timeout=10)
        
        data = response.json()
        blocked = data.get('success', True) == False
        
        print_test(
            "BOLA V2 - Attaque bloquée",
            blocked,
            f"Protection: {data.get('details', {}).get('protection', 'N/A')}"
        )
        
        return blocked
    except Exception as e:
        print_test("BOLA V2", False, f"Erreur: {e}")
        return False

def test_bruteforce_v1():
    """Test attaque brute force sur V1 (doit réussir)"""
    print(f"\n{Colors.CYAN}═══ TEST BRUTE FORCE V1 (doit réussir) ═══{Colors.RESET}")
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "bruteforce",
            "target_url": f"{API_BASE}/v1/transfer",
            "attacker_user_id": 3,
            "target_user_id": 2
        }, timeout=30)
        
        data = response.json()
        success = data.get('success', False)
        details = data.get('details', {})
        
        print_test(
            "BRUTE FORCE V1 - Attaque réussie",
            success == True,
            f"Requêtes: {details.get('successful', 0)}/{details.get('total_requests', 0)} acceptées en {details.get('duration_seconds', 0)}s"
        )
        
        return success
    except Exception as e:
        print_test("BRUTE FORCE V1", False, f"Erreur: {e}")
        return False

def test_replay_v1():
    """Test attaque replay sur V1 (doit réussir)"""
    print(f"\n{Colors.CYAN}═══ TEST REPLAY V1 (doit réussir) ═══{Colors.RESET}")
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "replay",
            "target_url": f"{API_BASE}/v1/transfer",
            "from_user_id": 1,
            "to_user_id": 2,
            "amount": 100
        }, timeout=15)
        
        data = response.json()
        success = data.get('success', False)
        details = data.get('details', {})
        
        print_test(
            "REPLAY V1 - Attaque réussie",
            success == True,
            f"Transferts rejoués: {details.get('number_of_replays', 0)}x {details.get('amount_per_transfer', 0)} FCFA = {details.get('total_stolen', 0)} FCFA volés"
        )
        
        return success
    except Exception as e:
        print_test("REPLAY V1", False, f"Erreur: {e}")
        return False

def test_replay_v2():
    """Test attaque replay sur V2 (doit échouer)"""
    print(f"\n{Colors.CYAN}═══ TEST REPLAY V2 (doit échouer) ═══{Colors.RESET}")
    token = get_token()
    if not token:
        print_test("REPLAY V2", False, "Impossible d'obtenir le token")
        return False
    
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "replay",
            "target_url": f"{API_BASE}/v2/transfer",
            "token": token,
            "from_user_id": 3,
            "to_user_id": 2,
            "amount": 100
        }, timeout=15)
        
        data = response.json()
        blocked = data.get('success', True) == False
        
        print_test(
            "REPLAY V2 - Attaque bloquée",
            blocked,
            f"Protection: {data.get('details', {}).get('protection', 'N/A')}"
        )
        
        return blocked
    except Exception as e:
        print_test("REPLAY V2", False, f"Erreur: {e}")
        return False

def main():
    """Exécute tous les tests"""
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}  TEST COMPLET DES ATTAQUES - ESMTbanqueSecure{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    # Compteur de tests
    tests_passed = 0
    tests_total = 0
    
    # Tests V1 (doivent réussir = vulnérable)
    print(f"{Colors.YELLOW}\n▶ Tests sur API V1 (vulnérable){Colors.RESET}")
    
    tests_total += 1
    if test_bola_v1():
        tests_passed += 1
    
    tests_total += 1
    if test_bruteforce_v1():
        tests_passed += 1
    
    tests_total += 1
    if test_replay_v1():
        tests_passed += 1
    
    # Tests V2 (doivent échouer = protégé)
    print(f"{Colors.YELLOW}\n▶ Tests sur API V2 (protégée){Colors.RESET}")
    
    tests_total += 1
    if test_bola_v2():
        tests_passed += 1
    
    tests_total += 1
    if test_replay_v2():
        tests_passed += 1
    
    # Résumé final
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}  RÉSUMÉ{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    percentage = (tests_passed / tests_total * 100) if tests_total > 0 else 0
    
    if tests_passed == tests_total:
        print(f"{Colors.GREEN}✅ TOUS LES TESTS RÉUSSIS ! {tests_passed}/{tests_total} ({percentage:.0f}%){Colors.RESET}")
        print(f"{Colors.GREEN}   • V1 : Toutes les attaques fonctionnent (vulnérable comme prévu){Colors.RESET}")
        print(f"{Colors.GREEN}   • V2 : Toutes les attaques bloquées (sécurisé comme prévu){Colors.RESET}")
        return 0
    else:
        print(f"{Colors.RED}⚠️  CERTAINS TESTS ONT ÉCHOUÉ : {tests_passed}/{tests_total} ({percentage:.0f}%){Colors.RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
