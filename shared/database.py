"""
============================================================================
BASE DE DONNÉES MOCK - ESMTbanqueSecure
============================================================================

Ce fichier contient une base de données fictive (en mémoire) pour la démonstration.

ARCHITECTURE:
- fake_users: Dictionnaire contenant 5 utilisateurs de test
- fake_transactions: Historique des transactions pour chaque utilisateur

OBJECTIF PÉDAGOGIQUE:
Permet de tester les vulnérabilités sans utiliser une vraie base de données.
Les mots de passe sont pré-hashés avec Bcrypt pour la sécurité.
"""

# ============================================================================
# UTILISATEURS DE TEST
# ============================================================================

fake_users = {
    1: {
        "id": 1,
        "username": "ibnou",
        # Password hashé: "admin123" (utilise Bcrypt pour la sécurité)
        "password": "$2b$12$Lp7QvSHlVzvHjy1XFi/1cOhuoql0aesPq0e2yRj8kFZwPSE401rbm",
        "role": "user",
        "balance": 1000000,
        "is_active": True,
        "email": "ibnou@esmtbanque.sn",
        "address": "ESMT Dakar, Senegal",
        "iban": "SN76 0000 1111 2222"
    },
    2: {
        "id": 2,
        "username": "rachidatou",
        # Password: "user123"
        "password": "$2b$12$WnNogvCRNaays1FCfizV9Ofx66z/GV3eCBlrPOBeotb6W0nMU4Sqi",
        "role": "user",
        "balance": 75000,
        "is_active": True,
        # DONNÉES SENSIBLES PII (Personally Identifiable Information)
        # Ces données seront ciblées par l'attaque BOLA
        "email": "rachou.pro@gmail.com",
        "address": "Villa 145, Sicap Liberté, Dakar",  # ⚠️ Information sensible
        "iban": "SN76 1234 5678 9012"  # ⚠️ Hautement sensible
    },
    3: {
        "id": 3,
        "username": "marmoha",
        # Password: "hacker123"
        "password": "$2b$12$JhhFlqm79wBWLvGEhQZnWuFaI5.7sQrck/DwyOswSfKeKex6/Vvh2",
        "role": "user",
        "balance": 500,
        "is_active": True,
        "email": "marmoha@darkweb.xyz",
        "address": "Unknown Location",
        "iban": "SN76 9999 8888 7777"
    },
    4: {
        "id": 4,
        "username": "moussa",
        # Password: "banned123"
        "password": "$2b$12$rHGvRfs6HP.Q1mbuQfaL3.SaL90dh4pCEYKmgJPx/VvjKo0kOrHze",
        "role": "user",
        "balance": 0,
        # ⚠️ COMPTE BANNI - Utilisé pour tester la vérification is_active
        "is_active": False,
        "email": "moussa@blocked.sn",
        "address": "Banned Address",
        "iban": "SN76 0000 0000 0000"
    },
    5: {
        "id": 5,
        "username": "mahamadou",
        # Password: "auditor123"
        "password": "$2b$12$lDvDeugu4Iu7MJ5Bo6.z9OZ0vp0ys7l1I7sicdd2BabaU4z5GXzvm",
        "role": "user",
        "balance": 200000,
        "is_active": True,
        "email": "mahamadou@esmtbanque.sn",
        "address": "Dakar City Center",
        "iban": "SN76 5555 4444 3333"
    }
}

# ============================================================================
# HISTORIQUE DES TRANSACTIONS
# ============================================================================

fake_transactions = {
    1: [
        {"date": "2026-01-15", "description": "Salary Deposit", "amount": 500000},
        {"date": "2026-01-20", "description": "Transfer to Rachidatou", "amount": -50000},
    ],
    2: [
        # Transactions de Rachidatou (la victime)
        # Ces données sont sensibles et seront ciblées par les attaques
        {"date": "2026-01-10", "description": "Orange Money Transfer", "amount": -5000},
        {"date": "2026-01-25", "description": "Netflix Subscription", "amount": -8000},
        {"date": "2026-02-01", "description": "Salary Credit", "amount": 45000},
        {"date": "2026-02-03", "description": "Shopping at Carrefour", "amount": -12000},
    ],
    3: [
        {"date": "2026-01-30", "description": "Dark Web Purchase", "amount": -200},
    ],
    4: [],  # Moussa n'a pas de transactions (compte banni)
    5: [
        {"date": "2026-01-05", "description": "Audit Fee", "amount": 50000},
    ]
}

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def get_user_by_username(username: str):
    """
    Recherche un utilisateur par son nom d'utilisateur
    
    Args:
        username: Le nom d'utilisateur à rechercher
    
    Returns:
        dict: L'objet utilisateur si trouvé, None sinon
    
    Utilisation: Lors de la connexion pour vérifier les identifiants
    """
    for user in fake_users.values():
        if user["username"] == username:
            return user
    return None

def get_user_by_id(user_id: int):
    """
    Recherche un utilisateur par son ID
    
    Args:
        user_id: L'ID de l'utilisateur
    
    Returns:
        dict: L'objet utilisateur si trouvé, None sinon
    
    Utilisation: Pour récupérer les informations de profil
    """
    return fake_users.get(user_id)

def get_transactions(user_id: int):
    """
    Récupère l'historique des transactions d'un utilisateur
    
    Args:
        user_id: L'ID de l'utilisateur
    
    Returns:
        list: Liste des transactions, ou liste vide si aucune
    
    Utilisation: Pour afficher l'historique bancaire
    """
    return fake_transactions.get(user_id, [])
def add_transaction(from_user_id: int, to_user_id: int, amount: float, description: str = "Transfer"):
    """
    Ajoute une transaction à l'historique
    
    Args:
        from_user_id: ID de l'utilisateur qui envoie
        to_user_id: ID de l'utilisateur qui reçoit
        amount: Montant transféré
        description: Description de la transaction
    
    Returns:
        None
    
    Utilisation: Enregistrer les transferts dans l'historique
    """
    from datetime import datetime
    
    now = datetime.utcnow().isoformat().split('.')[0]
    
    # Enregistrer pour l'expéditeur (négatif)
    if from_user_id not in fake_transactions:
        fake_transactions[from_user_id] = []
    fake_transactions[from_user_id].append({
        "date": now,
        "description": f"Transfer to user {to_user_id}: {description}",
        "amount": -amount
    })
    
    # Enregistrer pour le destinataire (positif)
    if to_user_id not in fake_transactions:
        fake_transactions[to_user_id] = []
    fake_transactions[to_user_id].append({
        "date": now,
        "description": f"Transfer from user {from_user_id}: {description}",
        "amount": amount
    })