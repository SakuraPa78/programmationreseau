"""
============================================================================
STOCKAGE PARTAGÉ - ESMTbanqueSecure
============================================================================

Gestion centralisée des données pour garantir la cohérence entre microservices.
Utilise JSON pour la persistence et synchronise les changements.

Ce module remplace l'utilisation directe du dictionnaire fake_users pour éviter
les problèmes de synchronisation entre processus.
"""

import json
import os
import threading
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
USERS_FILE = os.path.join(STORAGE_DIR, "users.json")
TRANSACTIONS_FILE = os.path.join(STORAGE_DIR, "transactions.json")

# Lock pour éviter les conditions de course
_lock = threading.Lock()

# ============================================================================
# INITIALISATION DU STOCKAGE
# ============================================================================

def _ensure_storage_exists():
    """Crée le dossier de stockage et les fichiers s'ils n'existent pas"""
    Path(STORAGE_DIR).mkdir(parents=True, exist_ok=True)
    
    # Données initiales
    initial_users = {
        "1": {
            "id": 1,
            "username": "ibnou",
            "password": "$2b$12$Lp7QvSHlVzvHjy1XFi/1cOhuoql0aesPq0e2yRj8kFZwPSE401rbm",
            "role": "user",
            "balance": 1000000,
            "is_active": True,
            "email": "ibnou@esmtbanque.sn",
            "address": "ESMT Dakar, Senegal",
            "iban": "SN76 0000 1111 2222"
        },
        "2": {
            "id": 2,
            "username": "rachidatou",
            "password": "$2b$12$WnNogvCRNaays1FCfizV9Ofx66z/GV3eCBlrPOBeotb6W0nMU4Sqi",
            "role": "user",
            "balance": 75000,
            "is_active": True,
            "email": "rachou.pro@gmail.com",
            "address": "Villa 145, Sicap Liberté, Dakar",
            "iban": "SN76 1234 5678 9012"
        },
        "3": {
            "id": 3,
            "username": "marmoha",
            "password": "$2b$12$JhhFlqm79wBWLvGEhQZnWuFaI5.7sQrck/DwyOswSfKeKex6/Vvh2",
            "role": "user",
            "balance": 500,
            "is_active": True,
            "email": "marmoha@darkweb.xyz",
            "address": "Unknown Location",
            "iban": "SN76 9999 8888 7777"
        },
        "4": {
            "id": 4,
            "username": "moussa",
            "password": "$2b$12$rHGvRfs6HP.Q1mbuQfaL3.SaL90dh4pCEYKmgJPx/VvjKo0kOrHze",
            "role": "user",
            "balance": 0,
            "is_active": False,
            "email": "moussa@blocked.sn",
            "address": "Banned Address",
            "iban": "SN76 0000 0000 0000"
        },
        "5": {
            "id": 5,
            "username": "mahamadou",
            "password": "$2b$12$lDvDeugu4Iu7MJ5Bo6.z9OZ0vp0ys7l1I7sicdd2BabaU4z5GXzvm",
            "role": "user",
            "balance": 200000,
            "is_active": True,
            "email": "mahamadou@esmtbanque.sn",
            "address": "Dakar City Center",
            "iban": "SN76 5555 4444 3333"
        }
    }
    
    initial_transactions = {
        "1": [
            {"date": "2026-01-15", "description": "Salary Deposit", "amount": 500000},
            {"date": "2026-01-20", "description": "Transfer to Rachidatou", "amount": -50000}
        ],
        "2": [
            {"date": "2026-01-10", "description": "Orange Money Transfer", "amount": -5000},
            {"date": "2026-01-25", "description": "Netflix Subscription", "amount": -8000}
        ],
        "3": [],
        "4": [],
        "5": []
    }
    
    # Créer les fichiers s'ils n'existent pas
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(initial_users, f, indent=2, ensure_ascii=False)
    
    if not os.path.exists(TRANSACTIONS_FILE):
        with open(TRANSACTIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(initial_transactions, f, indent=2, ensure_ascii=False)

# ============================================================================
# FONCTIONS DE LECTURE/ÉCRITURE
# ============================================================================

def _load_users():
    """Charge les utilisateurs depuis le fichier JSON"""
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def _save_users(users):
    """Sauvegarde les utilisateurs dans le fichier JSON"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def _load_transactions():
    """Charge les transactions depuis le fichier JSON"""
    try:
        with open(TRANSACTIONS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def _save_transactions(transactions):
    """Sauvegarde les transactions dans le fichier JSON"""
    with open(TRANSACTIONS_FILE, 'w', encoding='utf-8') as f:
        json.dump(transactions, f, indent=2, ensure_ascii=False)

# ============================================================================
# API PUBLIQUE
# ============================================================================

def get_user(user_id):
    """Récupère un utilisateur par ID"""
    _ensure_storage_exists()
    with _lock:
        users = _load_users()
        return users.get(str(user_id))

def update_user_balance(user_id, new_balance):
    """Met à jour le solde d'un utilisateur"""
    _ensure_storage_exists()
    with _lock:
        users = _load_users()
        if str(user_id) in users:
            users[str(user_id)]["balance"] = new_balance
            _save_users(users)
            return True
        return False

def get_all_users():
    """Récupère tous les utilisateurs"""
    _ensure_storage_exists()
    with _lock:
        return _load_users()

def get_user_transactions(user_id):
    """Récupère les transactions d'un utilisateur"""
    _ensure_storage_exists()
    with _lock:
        transactions = _load_transactions()
        return transactions.get(str(user_id), [])

def add_user_transaction(user_id, transaction):
    """Ajoute une transaction pour un utilisateur"""
    _ensure_storage_exists()
    with _lock:
        transactions = _load_transactions()
        if str(user_id) not in transactions:
            transactions[str(user_id)] = []
        transactions[str(user_id)].append(transaction)
        _save_transactions(transactions)

# ============================================================================
# INITIALISATION
# ============================================================================

_ensure_storage_exists()
