#!/usr/bin/env python3
"""
Test que le message d'audit affiche le nombre de requêtes correct
"""

import requests
import json
import sys
import time

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

API_BASE = "http://127.0.0.1:8000"
AUTH_BASE = "http://127.0.0.1:8001"

def get_token():
    """Récupère un token JWT"""
    try:
        response = requests.post(f"{AUTH_BASE}/login", json={
            "username": "marmoha",
            "password": "hacker123"
        }, timeout=5)
        data = response.json()
        return data.get('token', '')
    except Exception as e:
        print(f"{Colors.RED}Erreur login: {e}{Colors.RESET}")
        return None

def test_audit_with_different_request_counts():
    """Test que le message d'audit affiche le bon nombre de requêtes"""
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}  TEST AUDIT DYNAMIQUE - Nombre de Requêtes{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    test_cases = [
        {"requests": 5, "name": "Test avec 5 requêtes"},
        {"requests": 15, "name": "Test avec 15 requêtes"},
        {"requests": 35, "name": "Test avec 35 requêtes"},
    ]
    
    all_passed = True
    
    for test in test_cases:
        num_requests = test["requests"]
        
        print(f"{Colors.YELLOW}▶ {test['name']}{Colors.RESET}")
        
        try:
            # Étape 1: Exécuter l'attaque
            print(f"  Exécution de l'attaque brute force...")
            attack_response = requests.post(f"{API_BASE}/system/simulation", json={
                "script_name": "bruteforce",
                "target_url": f"{API_BASE}/v1/transfer",
                "attacker_user_id": 3,
                "target_user_id": 2,
                "attempts_made": num_requests
            }, timeout=30)
            
            attack_data = attack_response.json()
            details = attack_data.get('details', {})
            total = details.get('total_requests', 0)
            successful = details.get('successful', 0)
            
            # Étape 2: Récupérer l'audit
            print(f"  Récupération de l'audit de sécurité...")
            audit_response = requests.post(f"{API_BASE}/system/attack_audit", json={
                "attack_type": "bruteforce",
                "version": "v1",
                "details": {
                    "total_requests": total,
                    "successful": successful,
                    "rate_limited": 0
                }
            }, timeout=10)
            
            audit_data = audit_response.json()
            impact = audit_data.get('impact', {})
            requests_accepted = impact.get('requests_accepted', '')
            
            # Vérifier que le message contient le bon nombre
            expected_message = f"{successful}/{total} requêtes acceptées"
            
            if expected_message in requests_accepted:
                print(f"{Colors.GREEN}  ✅ Audit correct: \"{requests_accepted}\"{Colors.RESET}")
                print(f"     Attendu: {successful}/{total} requêtes")
                print(f"     Obtenu: {requests_accepted}\n")
            else:
                print(f"{Colors.RED}  ❌ Audit incorrect!{Colors.RESET}")
                print(f"     Attendu: {expected_message}")
                print(f"     Obtenu: {requests_accepted}\n")
                all_passed = False
        
        except Exception as e:
            print(f"{Colors.RED}  ❌ Erreur: {e}{Colors.RESET}\n")
            all_passed = False
        
        time.sleep(0.5)  # Pause entre les tests
    
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}")
    if all_passed:
        print(f"{Colors.GREEN}✅ TOUS LES TESTS D'AUDIT RÉUSSIS !{Colors.RESET}")
        print(f"{Colors.GREEN}   Le message d'audit est bien dynamique et affiche le nombre correct.{Colors.RESET}")
        return 0
    else:
        print(f"{Colors.RED}⚠️  CERTAINS TESTS ONT ÉCHOUÉ{Colors.RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(test_audit_with_different_request_counts())
