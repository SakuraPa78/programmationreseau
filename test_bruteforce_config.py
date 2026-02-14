#!/usr/bin/env python3
"""
Test de la configuration dynamique du nombre de requêtes pour le brute force
"""

import requests
import json
import sys

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

API_BASE = "http://127.0.0.1:8000"

def test_bruteforce_with_custom_attempts():
    """Test que le nombre de requêtes est bien configurable"""
    print(f"\n{Colors.CYAN}═══ TEST CONFIGURATION DYNAMIQUE BRUTE FORCE ═══{Colors.RESET}\n")
    
    test_cases = [
        {"attempts": 5, "name": "5 requêtes"},
        {"attempts": 10, "name": "10 requêtes"},
        {"attempts": 30, "name": "30 requêtes"},
    ]
    
    all_passed = True
    
    for test in test_cases:
        try:
            response = requests.post(f"{API_BASE}/system/simulation", json={
                "script_name": "bruteforce",
                "target_url": f"{API_BASE}/v1/transfer",
                "attacker_user_id": 3,
                "target_user_id": 2,
                "attempts_made": test["attempts"]
            }, timeout=30)
            
            data = response.json()
            details = data.get('details', {})
            total = details.get('total_requests', 0)
            
            # Vérifier que le nombre de requêtes envoyé correspond au nombre configuré
            if total == test["attempts"]:
                print(f"{Colors.GREEN}✅ {test['name']}: {total}/{test['attempts']} requêtes envoyées{Colors.RESET}")
                print(f"   Réussies: {details.get('successful', 0)}, Durée: {details.get('duration_seconds', 0):.2f}s")
            else:
                print(f"{Colors.RED}❌ {test['name']}: Attendu {test['attempts']}, obtenu {total}{Colors.RESET}")
                all_passed = False
        
        except Exception as e:
            print(f"{Colors.RED}❌ {test['name']}: Erreur - {e}{Colors.RESET}")
            all_passed = False
    
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    if all_passed:
        print(f"{Colors.GREEN}✅ TOUS LES TESTS DE CONFIGURATION RÉUSSIS !{Colors.RESET}")
        print(f"{Colors.GREEN}   Le nombre de requêtes est bien configurable dynamiquement.{Colors.RESET}")
        return 0
    else:
        print(f"{Colors.RED}⚠️  CERTAINS TESTS ONT ÉCHOUÉ{Colors.RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(test_bruteforce_with_custom_attempts())
