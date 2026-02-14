#!/usr/bin/env python3
"""
TEST COMPLET DE VÉRIFICATION DE LA RÉALITÉ DES DONNÉES
Ce script vérifie que TOUTES les attaques utilisent des données RÉELLES et DYNAMIQUES
"""

import requests
import json
import sys

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'

API_BASE = "http://127.0.0.1:8000"
AUTH_BASE = "http://127.0.0.1:8001"

def print_section(title):
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}  {title}{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")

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

def get_user_data_from_api(user_id):
    """Récupère les données réelles d'un utilisateur via l'API"""
    try:
        response = requests.get(f"http://127.0.0.1:8002/v1/profile/{user_id}", timeout=5)
        return response.json()
    except:
        return None

def test_1_real_database_data():
    """Test 1: Vérifier que les données proviennent de la vraie base"""
    print_section("TEST 1: DONNÉES RÉELLES DE LA BASE")
    
    print(f"{Colors.YELLOW}▶ Récupération des utilisateurs réels...{Colors.RESET}")
    
    # Récupérer les données de plusieurs utilisateurs
    users_to_test = [1, 2, 3, 4, 5]
    real_users = {}
    
    for uid in users_to_test:
        user_data = get_user_data_from_api(uid)
        if user_data:
            real_users[uid] = user_data
            print(f"  {Colors.GREEN}✓{Colors.RESET} User {uid}: {user_data.get('username')} - Balance: {user_data.get('balance')} FCFA")
        else:
            print(f"  {Colors.RED}✗{Colors.RESET} User {uid}: Erreur de récupération")
    
    if len(real_users) >= 4:
        print(f"\n{Colors.GREEN}✅ TEST 1 RÉUSSI: {len(real_users)} utilisateurs réels trouvés{Colors.RESET}")
        return True, real_users
    else:
        print(f"\n{Colors.RED}❌ TEST 1 ÉCHOUÉ: Pas assez d'utilisateurs{Colors.RESET}")
        return False, {}

def test_2_bola_uses_real_data(real_users):
    """Test 2: Vérifier que BOLA utilise des données réelles dynamiques"""
    print_section("TEST 2: ATTAQUE BOLA - DONNÉES DYNAMIQUES RÉELLES")
    
    print(f"{Colors.YELLOW}▶ Exécution de l'attaque BOLA...{Colors.RESET}")
    
    target_user_id = 2
    attacker_user_id = 3
    
    # Récupérer les balances AVANT l'attaque
    target_before = real_users.get(target_user_id)
    print(f"  Cible avant attaque: {target_before['username']} (Balance: {target_before['balance']} FCFA)")
    
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "bola",
            "target_url": f"{API_BASE}/v1/profile",
            "attacker_user_id": attacker_user_id,
            "target_user_id": target_user_id
        }, timeout=10)
        
        data = response.json()
        
        if data.get('success'):
            stolen_data = data.get('details', {}).get('stolen_data', {})
            
            # Vérifier que les données volées correspondent aux vraies données
            if (stolen_data.get('username') == target_before['username'] and 
                stolen_data.get('email') == target_before['email']):
                
                print(f"\n{Colors.GREEN}✅ TEST 2 RÉUSSI:{Colors.RESET}")
                print(f"  • Données volées correspondent aux vraies données de la base")
                print(f"  • Username volé: {stolen_data.get('username')}")
                print(f"  • Email volé: {stolen_data.get('email')}")
                print(f"  • Balance volée: {stolen_data.get('balance')} FCFA")
                print(f"  • IBAN volé: {stolen_data.get('iban')}")
                return True
            else:
                print(f"\n{Colors.RED}❌ TEST 2 ÉCHOUÉ: Données ne correspondent pas{Colors.RESET}")
                return False
        else:
            print(f"\n{Colors.RED}❌ TEST 2 ÉCHOUÉ: Attaque n'a pas réussi{Colors.RESET}")
            return False
    
    except Exception as e:
        print(f"\n{Colors.RED}❌ TEST 2 ÉCHOUÉ: {e}{Colors.RESET}")
        return False

def test_3_bruteforce_configurable():
    """Test 3: Vérifier que Brute Force est configurable et dynamique"""
    print_section("TEST 3: ATTAQUE BRUTE FORCE - CONFIGURATION DYNAMIQUE")
    
    test_values = [7, 13, 25]
    all_passed = True
    
    for num_requests in test_values:
        print(f"{Colors.YELLOW}▶ Test avec {num_requests} requêtes...{Colors.RESET}")
        
        try:
            response = requests.post(f"{API_BASE}/system/simulation", json={
                "script_name": "bruteforce",
                "target_url": f"{API_BASE}/v1/transfer",
                "attacker_user_id": 3,
                "target_user_id": 2,
                "attempts_made": num_requests
            }, timeout=30)
            
            data = response.json()
            details = data.get('details', {})
            total = details.get('total_requests', 0)
            
            if total == num_requests:
                print(f"  {Colors.GREEN}✓{Colors.RESET} {total}/{num_requests} requêtes envoyées")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} Attendu {num_requests}, obtenu {total}")
                all_passed = False
        
        except Exception as e:
            print(f"  {Colors.RED}✗{Colors.RESET} Erreur: {e}")
            all_passed = False
    
    if all_passed:
        print(f"\n{Colors.GREEN}✅ TEST 3 RÉUSSI: Nombre de requêtes est configurable dynamiquement{Colors.RESET}")
    else:
        print(f"\n{Colors.RED}❌ TEST 3 ÉCHOUÉ{Colors.RESET}")
    
    return all_passed

def test_4_replay_modifies_real_balances():
    """Test 4: Vérifier que Replay modifie réellement les balances"""
    print_section("TEST 4: ATTAQUE REPLAY - MODIFICATION RÉELLE DES BALANCES")
    
    from_user_id = 1
    to_user_id = 2
    amount = 100
    
    print(f"{Colors.YELLOW}▶ Récupération des balances avant l'attaque...{Colors.RESET}")
    
    # Balances AVANT
    from_user_before = get_user_data_from_api(from_user_id)
    to_user_before = get_user_data_from_api(to_user_id)
    
    if not from_user_before or not to_user_before:
        print(f"{Colors.RED}❌ Impossible de récupérer les balances{Colors.RESET}")
        return False
    
    balance_before_from = from_user_before['balance']
    balance_before_to = to_user_before['balance']
    
    print(f"  {from_user_before['username']}: {balance_before_from} FCFA")
    print(f"  {to_user_before['username']}: {balance_before_to} FCFA")
    
    print(f"\n{Colors.YELLOW}▶ Exécution de l'attaque Replay (2x {amount} FCFA)...{Colors.RESET}")
    
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "replay",
            "target_url": f"{API_BASE}/v1/transfer",
            "from_user_id": from_user_id,
            "to_user_id": to_user_id,
            "amount": amount
        }, timeout=15)
        
        data = response.json()
        
        if data.get('success'):
            details = data.get('details', {})
            
            # Balances APRÈS selon l'attaque
            balance_after_from = details.get('balance_after', 0)
            actual_loss = details.get('actual_loss', 0)
            
            # Vérifier avec l'API
            from_user_after = get_user_data_from_api(from_user_id)
            real_balance_after = from_user_after['balance']
            
            print(f"\n{Colors.BLUE}Résultats:{Colors.RESET}")
            print(f"  • Balance avant: {balance_before_from} FCFA")
            print(f"  • Balance après (selon attaque): {balance_after_from} FCFA")
            print(f"  • Balance après (API réelle): {real_balance_after} FCFA")
            print(f"  • Perte réelle: {actual_loss} FCFA")
            
            # Vérifier que les balances ont vraiment changé
            expected_balance = balance_before_from - (amount * 2)
            
            if abs(real_balance_after - expected_balance) < 1:
                print(f"\n{Colors.GREEN}✅ TEST 4 RÉUSSI:{Colors.RESET}")
                print(f"  • La balance a été RÉELLEMENT modifiée dans la base")
                print(f"  • 2x{amount} FCFA ont été transférés")
                return True
            else:
                print(f"\n{Colors.RED}❌ TEST 4 ÉCHOUÉ: Balance ne correspond pas{Colors.RESET}")
                return False
        else:
            print(f"\n{Colors.RED}❌ TEST 4 ÉCHOUÉ: Attaque n'a pas réussi{Colors.RESET}")
            return False
    
    except Exception as e:
        print(f"\n{Colors.RED}❌ TEST 4 ÉCHOUÉ: {e}{Colors.RESET}")
        return False

def test_5_audit_messages_dynamic():
    """Test 5: Vérifier que les messages d'audit sont dynamiques"""
    print_section("TEST 5: MESSAGES D'AUDIT - DYNAMIQUES ET RÉELS")
    
    test_cases = [
        {"requests": 8, "name": "8 requêtes"},
        {"requests": 17, "name": "17 requêtes"},
    ]
    
    all_passed = True
    
    for test in test_cases:
        print(f"{Colors.YELLOW}▶ Test audit avec {test['name']}...{Colors.RESET}")
        
        try:
            # Exécuter l'attaque
            attack_response = requests.post(f"{API_BASE}/system/simulation", json={
                "script_name": "bruteforce",
                "target_url": f"{API_BASE}/v1/transfer",
                "attacker_user_id": 3,
                "target_user_id": 2,
                "attempts_made": test["requests"]
            }, timeout=30)
            
            attack_data = attack_response.json()
            details = attack_data.get('details', {})
            
            # Récupérer l'audit
            audit_response = requests.post(f"{API_BASE}/system/attack_audit", json={
                "attack_type": "bruteforce",
                "version": "v1",
                "details": {
                    "total_requests": details.get('total_requests', 0),
                    "successful": details.get('successful', 0),
                    "rate_limited": 0
                }
            }, timeout=10)
            
            audit_data = audit_response.json()
            requests_accepted = audit_data.get('impact', {}).get('requests_accepted', '')
            
            if str(test["requests"]) in requests_accepted:
                print(f"  {Colors.GREEN}✓{Colors.RESET} Audit dynamique: \"{requests_accepted}\"")
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} Audit incorrect: {requests_accepted}")
                all_passed = False
        
        except Exception as e:
            print(f"  {Colors.RED}✗{Colors.RESET} Erreur: {e}")
            all_passed = False
    
    if all_passed:
        print(f"\n{Colors.GREEN}✅ TEST 5 RÉUSSI: Messages d'audit sont dynamiques{Colors.RESET}")
    else:
        print(f"\n{Colors.RED}❌ TEST 5 ÉCHOUÉ{Colors.RESET}")
    
    return all_passed

def main():
    """Exécute tous les tests de vérification"""
    print(f"\n{Colors.MAGENTA}{'='*70}{Colors.RESET}")
    print(f"{Colors.MAGENTA}  VÉRIFICATION COMPLÈTE DE LA RÉALITÉ DES DONNÉES{Colors.RESET}")
    print(f"{Colors.MAGENTA}  Est-ce que tout est RÉEL et DYNAMIQUE ?{Colors.RESET}")
    print(f"{Colors.MAGENTA}{'='*70}{Colors.RESET}")
    
    results = {}
    
    # Test 1: Base de données réelle
    results['database'], real_users = test_1_real_database_data()
    
    if not results['database']:
        print(f"\n{Colors.RED}⚠️  Impossible de continuer sans données de base{Colors.RESET}")
        return 1
    
    # Test 2: BOLA utilise des données réelles
    results['bola'] = test_2_bola_uses_real_data(real_users)
    
    # Test 3: Brute Force est configurable
    results['bruteforce'] = test_3_bruteforce_configurable()
    
    # Test 4: Replay modifie vraiment les balances
    results['replay'] = test_4_replay_modifies_real_balances()
    
    # Test 5: Audits sont dynamiques
    results['audit'] = test_5_audit_messages_dynamic()
    
    # Résumé final
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}  RÉSUMÉ FINAL{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    labels = {
        'database': 'Base de données réelle',
        'bola': 'BOLA avec données dynamiques',
        'bruteforce': 'Brute Force configurable',
        'replay': 'Replay modifie vraies balances',
        'audit': 'Audits dynamiques'
    }
    
    for key, value in results.items():
        status = f"{Colors.GREEN}✅{Colors.RESET}" if value else f"{Colors.RED}❌{Colors.RESET}"
        print(f"{status} {labels[key]}")
    
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    
    if passed == total:
        print(f"{Colors.GREEN}🎉 PARFAIT ! TOUT EST RÉEL ET DYNAMIQUE ! {passed}/{total} ({percentage:.0f}%){Colors.RESET}\n")
        print(f"{Colors.GREEN}✓ Toutes les attaques utilisent des données de la VRAIE base{Colors.RESET}")
        print(f"{Colors.GREEN}✓ Les balances sont RÉELLEMENT modifiées{Colors.RESET}")
        print(f"{Colors.GREEN}✓ Les paramètres sont CONFIGURABLES dynamiquement{Colors.RESET}")
        print(f"{Colors.GREEN}✓ Les audits affichent les VRAIES valeurs{Colors.RESET}")
        return 0
    else:
        print(f"{Colors.YELLOW}⚠️  RÉSULTAT: {passed}/{total} tests réussis ({percentage:.0f}%){Colors.RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
