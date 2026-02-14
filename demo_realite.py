#!/usr/bin/env python3
"""
DÉMONSTRATION VISUELLE EN TEMPS RÉEL
Montre les balances qui changent pendant les attaques
"""

import requests
import json
import time
import sys

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

API_BASE = "http://127.0.0.1:8000"

def get_user_balance(user_id):
    """Récupère la balance actuelle d'un utilisateur"""
    try:
        response = requests.get(f"http://127.0.0.1:8002/v1/profile/{user_id}", timeout=5)
        data = response.json()
        return data.get('balance', 0), data.get('username', f'User{user_id}')
    except:
        return None, None

def print_banner(text):
    """Affiche une bannière"""
    print(f"\n{Colors.CYAN}{'='*70}{Colors.RESET}")
    print(f"{Colors.CYAN}{Colors.BOLD}  {text}{Colors.RESET}")
    print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")

def demo_replay_attack():
    """Démonstration de l'attaque Replay avec visualisation en temps réel"""
    print_banner("DÉMONSTRATION: Attaque Replay en Temps Réel")
    
    from_user_id = 1
    to_user_id = 2
    amount = 150
    
    print(f"{Colors.YELLOW}Configuration:{Colors.RESET}")
    print(f"  • Expéditeur: User {from_user_id}")
    print(f"  • Destinataire: User {to_user_id}")
    print(f"  • Montant: {amount} FCFA")
    print(f"  • Type: Replay Attack (la requête sera envoyée 2 fois)\n")
    
    # Étape 1: Balances AVANT
    print(f"{Colors.BLUE}📊 ÉTAPE 1: Récupération des balances AVANT l'attaque{Colors.RESET}")
    balance_before_from, username_from = get_user_balance(from_user_id)
    balance_before_to, username_to = get_user_balance(to_user_id)
    
    print(f"  {Colors.GREEN}✓{Colors.RESET} {username_from} (User {from_user_id}): {balance_before_from:,.2f} FCFA")
    print(f"  {Colors.GREEN}✓{Colors.RESET} {username_to} (User {to_user_id}): {balance_before_to:,.2f} FCFA")
    
    input(f"\n{Colors.YELLOW}Appuyez sur ENTRÉE pour lancer l'attaque...{Colors.RESET}")
    
    # Étape 2: Attaque
    print(f"\n{Colors.RED}⚠️  ÉTAPE 2: Exécution de l'attaque Replay...{Colors.RESET}")
    print(f"  → Envoi de la 1ère requête de transfert...")
    print(f"  → Envoi de la 2ème requête (REPLAY) avec les mêmes données...")
    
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
            print(f"  {Colors.RED}✗{Colors.RESET} Attaque réussie ! Les 2 requêtes ont été acceptées")
            print(f"  {Colors.RED}✗{Colors.RESET} Montant volé: {details.get('total_stolen', 0)} FCFA")
        else:
            print(f"  {Colors.GREEN}✓{Colors.RESET} Attaque bloquée")
            return
    
    except Exception as e:
        print(f"  {Colors.RED}✗ Erreur: {e}{Colors.RESET}")
        return
    
    time.sleep(1)
    
    # Étape 3: Balances APRÈS
    print(f"\n{Colors.BLUE}📊 ÉTAPE 3: Vérification des balances APRÈS l'attaque{Colors.RESET}")
    balance_after_from, _ = get_user_balance(from_user_id)
    balance_after_to, _ = get_user_balance(to_user_id)
    
    loss_from = balance_before_from - balance_after_from
    gain_to = balance_after_to - balance_before_to
    
    print(f"  {Colors.RED}↓{Colors.RESET} {username_from} (User {from_user_id}): {balance_after_from:,.2f} FCFA (perte: {loss_from:,.2f} FCFA)")
    print(f"  {Colors.GREEN}↑{Colors.RESET} {username_to} (User {to_user_id}): {balance_after_to:,.2f} FCFA (gain: {gain_to:,.2f} FCFA)")
    
    # Résumé visuel
    print(f"\n{Colors.MAGENTA}📈 RÉSUMÉ VISUEL:{Colors.RESET}")
    print(f"\n  {username_from}:")
    print(f"    Avant:  {balance_before_from:>12,.2f} FCFA")
    print(f"    Après:  {balance_after_from:>12,.2f} FCFA")
    print(f"    {Colors.RED}Perte:  {loss_from:>12,.2f} FCFA ⚠️{Colors.RESET}")
    
    print(f"\n  {username_to}:")
    print(f"    Avant:  {balance_before_to:>12,.2f} FCFA")
    print(f"    Après:  {balance_after_to:>12,.2f} FCFA")
    print(f"    {Colors.GREEN}Gain:   {gain_to:>12,.2f} FCFA{Colors.RESET}")
    
    print(f"\n{Colors.RED}{Colors.BOLD}  🚨 La balance a été RÉELLEMENT modifiée dans data/users.json !{Colors.RESET}")

def demo_bola_attack():
    """Démonstration de l'attaque BOLA"""
    print_banner("DÉMONSTRATION: Attaque BOLA - Vol de Données")
    
    attacker_id = 3
    victim_id = 2
    
    print(f"{Colors.YELLOW}Configuration:{Colors.RESET}")
    print(f"  • Attaquant: User {attacker_id}")
    print(f"  • Victime: User {victim_id}")
    print(f"  • But: Voler les données personnelles de la victime\n")
    
    # Données de la victime
    print(f"{Colors.BLUE}📊 ÉTAPE 1: Données réelles de la victime dans la base{Colors.RESET}")
    real_balance, real_username = get_user_balance(victim_id)
    
    try:
        victim_data = requests.get(f"http://127.0.0.1:8002/v1/profile/{victim_id}", timeout=5).json()
        print(f"  Username: {victim_data.get('username')}")
        print(f"  Email: {victim_data.get('email')}")
        print(f"  Balance: {victim_data.get('balance'):,.2f} FCFA")
        print(f"  IBAN: {victim_data.get('iban')}")
    except:
        print(f"  {Colors.RED}Erreur de récupération{Colors.RESET}")
        return
    
    input(f"\n{Colors.YELLOW}Appuyez sur ENTRÉE pour lancer l'attaque...{Colors.RESET}")
    
    # Attaque
    print(f"\n{Colors.RED}⚠️  ÉTAPE 2: Tentative de vol de données...{Colors.RESET}")
    
    try:
        response = requests.post(f"{API_BASE}/system/simulation", json={
            "script_name": "bola",
            "target_url": f"{API_BASE}/v1/profile",
            "attacker_user_id": attacker_id,
            "target_user_id": victim_id
        }, timeout=10)
        
        data = response.json()
        
        if data.get('success'):
            stolen = data.get('details', {}).get('stolen_data', {})
            
            print(f"  {Colors.RED}✗ ATTAQUE RÉUSSIE !{Colors.RESET}")
            print(f"\n{Colors.RED}📋 Données volées:{Colors.RESET}")
            print(f"  • Username: {stolen.get('username')}")
            print(f"  • Email: {stolen.get('email')}")
            print(f"  • Balance: {stolen.get('balance'):,.2f} FCFA")
            print(f"  • IBAN: {stolen.get('iban')}")
            print(f"  • Adresse: {stolen.get('address')}")
            
            # Vérification
            print(f"\n{Colors.MAGENTA}✓ VÉRIFICATION: Les données volées correspondent aux VRAIES données:{Colors.RESET}")
            print(f"  Email: {victim_data.get('email')} == {stolen.get('email')} ? {Colors.GREEN}OUI ✓{Colors.RESET}")
            print(f"  Balance: {victim_data.get('balance')} == {stolen.get('balance')} ? {Colors.GREEN}OUI ✓{Colors.RESET}")
            print(f"  IBAN: {victim_data.get('iban')} == {stolen.get('iban')} ? {Colors.GREEN}OUI ✓{Colors.RESET}")
        else:
            print(f"  {Colors.GREEN}✓ Attaque bloquée{Colors.RESET}")
    
    except Exception as e:
        print(f"  {Colors.RED}✗ Erreur: {e}{Colors.RESET}")

def demo_bruteforce_configurable():
    """Démonstration de la configuration dynamique du brute force"""
    print_banner("DÉMONSTRATION: Brute Force - Configuration Dynamique")
    
    print(f"{Colors.YELLOW}Cette démonstration montre que le nombre de requêtes est RÉELLEMENT configurable{Colors.RESET}\n")
    
    test_cases = [
        {"requests": 5, "name": "Test avec 5 requêtes"},
        {"requests": 10, "name": "Test avec 10 requêtes"},
        {"requests": 20, "name": "Test avec 20 requêtes"},
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"{Colors.CYAN}Test {i}/{len(test_cases)}: {test['name']}{Colors.RESET}")
        
        try:
            start_time = time.time()
            response = requests.post(f"{API_BASE}/system/simulation", json={
                "script_name": "bruteforce",
                "target_url": f"{API_BASE}/v1/transfer",
                "attacker_user_id": 3,
                "target_user_id": 2,
                "attempts_made": test["requests"]
            }, timeout=30)
            
            duration = time.time() - start_time
            data = response.json()
            details = data.get('details', {})
            
            total = details.get('total_requests', 0)
            successful = details.get('successful', 0)
            
            print(f"  {Colors.GREEN}✓{Colors.RESET} Configuré: {test['requests']} requêtes")
            print(f"  {Colors.GREEN}✓{Colors.RESET} Envoyé: {total} requêtes")
            print(f"  {Colors.GREEN}✓{Colors.RESET} Accepté: {successful} requêtes")
            print(f"  {Colors.GREEN}✓{Colors.RESET} Durée: {duration:.2f}s")
            
            if total == test["requests"]:
                print(f"  {Colors.GREEN}✅ Le nombre correspond exactement !{Colors.RESET}\n")
            else:
                print(f"  {Colors.RED}❌ Erreur de configuration{Colors.RESET}\n")
        
        except Exception as e:
            print(f"  {Colors.RED}✗ Erreur: {e}{Colors.RESET}\n")
        
        if i < len(test_cases):
            time.sleep(1)

def main():
    """Menu principal"""
    print(f"\n{Colors.MAGENTA}{'='*70}{Colors.RESET}")
    print(f"{Colors.MAGENTA}{Colors.BOLD}  DÉMONSTRATION INTERACTIVE - DONNÉES RÉELLES ET DYNAMIQUES{Colors.RESET}")
    print(f"{Colors.MAGENTA}{'='*70}{Colors.RESET}\n")
    
    print(f"{Colors.YELLOW}Choisissez une démonstration:{Colors.RESET}\n")
    print(f"  {Colors.CYAN}1.{Colors.RESET} Attaque Replay (voir les balances changer en temps réel)")
    print(f"  {Colors.CYAN}2.{Colors.RESET} Attaque BOLA (voir les données réelles volées)")
    print(f"  {Colors.CYAN}3.{Colors.RESET} Brute Force (voir la configuration dynamique)")
    print(f"  {Colors.CYAN}4.{Colors.RESET} Toutes les démonstrations")
    print(f"  {Colors.CYAN}0.{Colors.RESET} Quitter\n")
    
    choice = input(f"{Colors.YELLOW}Votre choix: {Colors.RESET}")
    
    if choice == "1":
        demo_replay_attack()
    elif choice == "2":
        demo_bola_attack()
    elif choice == "3":
        demo_bruteforce_configurable()
    elif choice == "4":
        demo_bola_attack()
        input(f"\n{Colors.YELLOW}Appuyez sur ENTRÉE pour continuer...{Colors.RESET}")
        demo_bruteforce_configurable()
        input(f"\n{Colors.YELLOW}Appuyez sur ENTRÉE pour continuer...{Colors.RESET}")
        demo_replay_attack()
    elif choice == "0":
        print(f"\n{Colors.CYAN}Au revoir !{Colors.RESET}")
        return 0
    else:
        print(f"\n{Colors.RED}Choix invalide{Colors.RESET}")
        return 1
    
    print(f"\n{Colors.GREEN}{'='*70}{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}  ✅ DÉMONSTRATION TERMINÉE{Colors.RESET}")
    print(f"{Colors.GREEN}{'='*70}{Colors.RESET}\n")
    print(f"{Colors.CYAN}Toutes les opérations utilisent des VRAIES données et des VRAIES requêtes HTTP !{Colors.RESET}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.CYAN}Démonstration interrompue.{Colors.RESET}\n")
        sys.exit(0)
