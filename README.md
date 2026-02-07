# ESMTbanqueSecure - Architecture

## Vue d'ensemble du système

ESMTbanqueSecure est une plateforme transactionnelle basée sur une architecture microservices avec 5 services indépendants communicant via HTTP/REST à travers une passerelle API centralisée.

---

## API Distribuée - Définition et avantages

### Qu'est-ce qu'une API distribuée?

Une **API distribuée** est une architecture où les services sont logiquement séparés et communiquent entre eux via des protocoles standards (HTTP/REST, gRPC, etc.), indépendamment de leur localisation physique. Chaque service est autonome, a ses propres responsabilités et peut être développé/déployé indépendamment.

### Implémentations possibles

ESMT banqueSecure peut fonctionner de **deux façons**:

#### 1️⃣ Sur serveurs différents (Vraie distribution)

```
Serveur 1: Gateway:8000
Serveur 2: Auth Service:8001
Serveur 3: User Service:8002
Serveur 4: Transaction Service:8003
Serveur 5: Audit Service:8004
```

**Avantages:**
- ✅ **Scalabilité**: Augmenter les ressources d'un seul service sans toucher aux autres
- ✅ **Haute disponibilité**: Si un serveur tombe, les autres continuent
- ✅ **Isolation des défaillances**: Un service qui crash n'affecte pas les autres
- ✅ **Déploiements indépendants**: Mettre à jour Auth Service sans recompiler les autres
- ✅ **Performance**: Chaque service peut utiliser ses propres ressources CPU/RAM
- ✅ **Équipes multiples**: Chaque équipe gère son propre service
- ✅ **Load balancing**: Distribuer les requêtes entre plusieurs instances

**Inconvénients:**
- 🔴 Complexité réseau (latence, timeouts)
- 🔴 Coûts d'infrastructure plus élevés
- 🔴 Problèmes de synchronisation entre services

#### 2️⃣ Sur le même serveur (Micro-processus)

```
Serveur unique (localhost):
├── Process Gateway:8000
├── Process Auth:8001
├── Process User:8002
├── Process Transaction:8003
└── Process Audit:8004
```

**Avantages:**
- ✅ **Architecture microservices sans coûts** - Avantages logiques de la séparation
- ✅ **Séparation des responsabilités** - Chaque processus a un seul rôle
- ✅ **Facile à tester** - Isolation est réelle (processus indépendants)
- ✅ **Maintenabilité** - Code organisé par domaine métier
- ✅ **Évolutivité future** - Passer à plusieurs serveurs si nécessaire
- ✅ **Moins de coûts** - Un seul serveur pour développement/apprentissage
- ✅ **Déploiement simple** - Tout sur une machine

**Avantages par rapport à un monolithe traditionnel:**
```
Monolithe (bad)              vs    Microservices même serveur (good)
─────────────────────────────      ─────────────────────────────────
Une grosse application            5 petits services indépendants
Tout crashé si erreur            Un service crash ≠ tout tombe
Difficile à tester               Facile de tester chaque service
Un seul langage/framework        Chaque service peut être différent
Déploiement monolithique         Restart un service = pas tout redéployer
```

### Notre configuration actuelle

ESMTbanqueSecure utilise le **Mode 2** (même serveur, processus séparés) pour:
- 📚 **Apprentissage**: Comprendre l'architecture sans complexité réseau
- 💰 **Coûts**: Zéro coûts d'infrastructure
- 🔧 **Développement facile**: bash start_services.sh et c'est prêt
- 🧪 **Test**: Chaque service isolé et testable seul

### Schéma: Microservices même serveur

```
Localhost (127.0.0.1)
│
├─ Process 1: API Gateway (Port 8000)
│     └─ HTTP → Autres services localement
│
├─ Process 2: Auth Service (Port 8001)
│     └─ Reçoit requêtes Gateway
│
├─ Process 3: User Service (Port 8002)
│     └─ Reçoit requêtes Gateway
│
├─ Process 4: Transaction Service (Port 8003)
│     └─ Reçoit requêtes Gateway
│
└─ Process 5: Audit Service (Port 8004)
     └─ Reçoit requêtes Gateway
```

Même si tout est sur localhost, **l'avantage architectural réel** est présent:
- Chaque service est isolé
- Responsabilité unique
- Peut être redémarré seul
- Code organisé et maintenable

### Passage à la vrai distribution

Si vous deviez déployer sur plusieurs serveurs, **aucun changement de code**! Les services utilisent déjà HTTP/REST:

```bash
# Dev (même serveur)
# Changer juste les URLs dans gateway/main.py:
auth_service_url = "http://localhost:8001"

# Prod (serveurs différents)
# Changer juste les URLs:
auth_service_url = "http://auth-server.example.com:8001"
```

---

### Schéma d'architecture

```
┌─────────────────────────────────────────────────┐
│         API Gateway (Port 8000)                 │
│  - Routage des requêtes                         │
│  - Orchestration des services                   │
│  - Versionnement (v1/v2)                        │
└──────────────┬──────────────────────────────────┘
               │
    ┌──────────┼──────────┬──────────┬──────────┐
    │          │          │          │          │
    ▼          ▼          ▼          ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│ Auth   │ │ User   │ │Transac │ │ Audit  │ │Database│
│Service │ │Service │ │Service │ │Service │ │Storage │
│ 8001   │ │ 8002   │ │ 8003   │ │ 8004   │ └────────┘
└────────┘ └────────┘ └────────┘ └────────┘
```

## Services

### 1. API Gateway (Port 8000)

| Propriété | Valeur |
|-----------|--------|
| Fichier | gateway/main.py |
| Rôle | Point d'entrée unique, routage des requêtes |
| Endpoints | /v1/*, /v2/*, /system/* |
| Communication | HTTP vers services internes |

**Responsabilités:**
- Recevoir toutes les requêtes client (frontend, tests)
- Router vers les services appropriés
- Supporter deux versions (v1 vulnerable, v2 sécurisée)
- Endpoints système pour simulation d'attaques

**Endpoints clés:**
```
POST   /v1/auth/login           → Auth Service
GET    /v1/users/{user_id}      → User Service
POST   /v1/transactions         → Transaction Service
GET    /v1/audit/logs           → Audit Service

POST   /v2/auth/login           → Auth Service (v2)
GET    /v2/users/{user_id}      → User Service (v2)
POST   /v2/transactions         → Transaction Service (v2)

POST   /system/simulation       → Simuler attaques
```

---

### 2. Auth Service (Port 8001)

| Propriété | Valeur |
|-----------|--------|
| Fichier | services/auth_service/main.py |
| Rôle | Authentification et génération JWT |
| Technologies | FastAPI, python-jose, passlib |

**Fonctionnalités V1 (Vulnérable):**
- Accepte credentials sans limite de tentatives
- Génère JWT sans expiration
- Pas de validation du token aux endpoints

**Fonctionnalités V2 (Sécurisée):**
- Rate limiting: 5 requêtes par minute
- Expiration JWT: 1 heure
- Validation token strikte
- Hashage Bcrypt des mots de passe

**Endpoints:**
```
POST /users/{version}/auth/login
  Entrée:  { "username": "alice", "password": "password123" }
  Sortie:  { "access_token": "...", "token_type": "bearer" }
```

**Flux d'authentification:**
```
1. Client envoie credentials
2. Service hash le mot de passe
3. Compare avec Bcrypt(password_stocké)
4. Génère JWT si match
5. JWT inclut: sub (username), exp, iat
```

---

### 3. User Service (Port 8002)

| Propriété | Valeur |
|-----------|--------|
| Fichier | services/user_service/main.py |
| Rôle | Gestion des profils utilisateurs |
| Couche donnée | JSON (data/users.json) |

**Modèle utilisateur:**
```json
{
  "id": "user_001",
  "username": "alice",
  "password_hash": "$2b$12$...",
  "role": "admin",
  "balance": 5000.00,
  "profile": {
    "name": "Alice Admin",
    "email": "alice@esmt.fr"
  }
}
```

**Endpoints:**
```
GET /users/{version}/users/{user_id}
  Sortie: { "id", "username", "role", "balance", "profile" }

PUT /users/{version}/users/{user_id}
  Mise à jour du profil
```

**V1 vs V2:**
- **V1**: Aucune vérification du propriétaire (BOLA possible)
- **V2**: Vérification JWT + comparaison user_id du token

**Comptes réels du système:**
| ID | Username | Email | Role | Balance | Statut |
|----|---------|----|------|---------|--------|
| 1 | ibnou | ibnou@esmtbanque.sn | user | 1,005,470.00 FCFA | Actif |
| 2 | rachidatou | rachou.pro@gmail.com | user | 63,930.00 FCFA | Actif |
| 3 | marmoha | marmoha@darkweb.xyz | user | 5,500.00 FCFA | Actif |
| 4 | moussa | moussa@blocked.sn | user | 0.00 FCFA | Inactif |
| 5 | mahamadou | mahamadou@esmtbanque.sn | user | 205,000.00 FCFA | Actif |

---

### 4. Transaction Service (Port 8003)

| Propriété | Valeur |
|-----------|--------|
| Fichier | services/transaction_service/main.py |
| Rôle | Gestion des transferts monétaires |
| Couche donnée | JSON (data/transactions.json) |

**Modèle transaction:**
```json
{
  "transaction_id": "txn_001",
  "from_user": "user_001",
  "to_user": "user_002",
  "amount": 100.00,
  "timestamp": "2026-02-06T15:30:00Z",
  "status": "completed",
  "signature": "base64_signature"
}
```

**Endpoints:**
```
POST /transactions/{version}/transactions
  Entrée:  { "to_user": "user_002", "amount": 100.00 }
  Sortie:  { "transaction_id": "...", "status": "completed" }

GET /transactions/{version}/transactions/{txn_id}
  Affiche détails d'une transaction
```

**Sécurité V1 vs V2:**
- **V1**: Replay possible (pas de validation timestamp)
- **V2**: Timestamp validation, Réplayer la même requête = erreur

---

### 5. Audit Service (Port 8004)

| Propriété | Valeur |
|-----------|--------|
| Fichier | services/audit_service/main.py |
| Rôle | Logging et traçabilité |
| Couche donnée | JSON (logs/*.json) |

**Événements loggés:**
```
- Login attempts (success/failure)
- Accès aux ressources (user profiles, transactions)
- Transferts d'argent
- Erreurs d'authentification
- Tentatives non autorisées (403, 401)
```

**Endpoints:**
```
GET /audit/{version}/logs
  Retourne tous les événements

POST /audit/{version}/logs
  Crée une nouvelle entrée (utilisée par autres services)
```

---

## Communication inter-services

### Pattern 1: Synchrone (HTTP direct)

```
Client
  │
  ├─→ Gateway:8000
       └─→ Auth Service:8001
           (Récupère JWT)
       └─→ User Service:8002
           (Vérifie JWT)
       └─→ Audit Service:8004
           (Log l'accès)
```

### Pattern 2: Asynchrone (Logging post-action)

```
Requête
  ├─→ Service traite la requête
  ├─→ Log l'action dans Audit Service
  └─→ Retour réponse au client
```

---

## Flux complet: Transfert d'argent

```
1. Client appelle Gateway:8000
   POST /v2/transactions
   Headers: Authorization: Bearer {JWT_TOKEN}
   Body: { "to_user": "user_002", "amount": 100 }

2. Gateway reçoit, route vers Transaction Service:8003

3. Transaction Service:
   a) Extrait user_id du JWT
   b) Valide le timestamp (anti-replay)
   c) Vérifie le solde
   d) Effectue le transfert
   e) Crée transaction record
   f) Appelle Audit Service pour logger

4. Audit Service:
   - Ajoute entrée: user_001 → user_002, 100€

5. Réponse retournée au client
   { "transaction_id": "txn_001", "status": "completed" }
```

---

## Stockage des données

### Structure fichiers

```
data/
├── users.json          # Profils utilisateurs + hashes
├── transactions.json   # Historique complet

logs/
├── audit_logs.json     # Tous les événements
```

### Format données

**users.json:**
```json
{
  "users": [
    { "id": "user_001", "username": "alice", "password_hash": "...", ... },
    { "id": "user_002", "username": "bob", "password_hash": "...", ... }
  ]
}
```

**transactions.json:**
```json
{
  "transactions": [
    {
      "transaction_id": "txn_001",
      "from_user": "user_001",
      "to_user": "user_002",
      "amount": 100,
      "timestamp": "2026-02-06T15:30:00Z",
      "signature": "..."
    }
  ]
}
```

---

## Déploiement

### Démarrage des services

```bash
# Démarrer tous les services
bash start_services.sh

# Services disponibles:
#   Gateway:      http://localhost:8000
#   Auth:         http://localhost:8001
#   User:         http://localhost:8002
#   Transaction:  http://localhost:8003
#   Audit:        http://localhost:8004
```

### Arrêt des services

```bash
bash stop_services.sh
```

---

## Informations de contact

- **Projet**: ESMTbanqueSecure v2.0
- **Statut**: Opérationnel
- **Documentation**: Complète
