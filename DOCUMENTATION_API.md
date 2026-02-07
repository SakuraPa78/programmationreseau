# Documentation API - ESMTbanqueSecure

## Vue d'ensemble

ESMTbanqueSecure est une plateforme pédagogique de démonstration des vulnérabilités de sécurité dans les APIs. Elle compare deux versions:
- **API V1**: Vulnérable aux attaques (BOLA, force brute, replay)
- **API V2**: Sécurisée avec protections (JWT, rate limiting, validation de tokens)

## Architecture

### 1. Microservices

L'architecture est basée sur 5 microservices indépendants:

```
Gateway (8000)
├── Auth Service (8001)
├── User Service (8002)
├── Transaction Service (8003)
└── Audit Service (8004)

Frontend (3000)
```

### 2. Services Détail

#### Gateway (Port 8000)
**Responsabilité**: Routage des requêtes, orchestration, endpoints de démonstration

Endpoints principaux:
- `POST /login` - Génère JWT pour l'authentification
- `POST /system/simulate` - Lance une attaque simulée
- `POST /system/attack_audit` - Retourne les infos d'audit par type d'attaque
- `POST /system/tests` - Exécute et retourne les tests de sécurité
- `GET /health` - Vérification de l'état de tous les services

#### Auth Service (Port 8001)
**Responsabilité**: Gestion des authentifications et tokens JWT

Endpoints:
- `POST /login` - Authentification utilisateur
- `POST /register` - Création de compte
- `POST /verify` - Vérification de JWT

**Algorithme**: HS256 (HMAC-SHA256)

#### User Service (Port 8002)
**Responsabilité**: Gestion des profils utilisateur

Endpoints:
- `GET /v1/profile/{user_id}` - Récupère le profil (V1: NON SÉCURISÉ - pas de JWT)
- `GET /v2/profile` - Récupère le profil (V2: SÉCURISÉ - JWT requis + vérification propriété)

**Structure Profil**:
```json
{
  "user_id": "string",
  "name": "string",
  "email": "string",
  "username": "string",
  "iban": "string",
  "balance": number
}
```

#### Transaction Service (Port 8003)
**Responsabilité**: Gestion des transferts d'argent

Endpoints:
- `POST /v1/transfer` - Transfert (V1: NON SÉCURISÉ - pas de validation timestamp)
- `POST /v2/transfer` - Transfert (V2: SÉCURISÉ - validation timestamp 10s)

**Payload Transfer**:
```json
{
  "from_user": "string",
  "to_user": "string",
  "amount": number,
  "timestamp": number (Unix timestamp)
}
```

#### Audit Service (Port 8004)
**Responsabilité**: Enregistrement et audit des opérations

Endpoints:
- `POST /log` - Enregistre une opération
- `GET /logs/{user_id}` - Récupère l'historique

---

## Types d'Attaques Démontrées

### 1. BOLA (Broken Object Level Authorization)

**Concept**: Un attaquant accède aux ressources d'autres utilisateurs sans autorisation.

#### V1 - Vulnérable
```
GET /v1/profile/2
```
- Pas de JWT requis
- Pas de vérification propriété
- **Résultat**: Données sensibles accessibles (IBAN, solde, email)

#### V2 - Sécurisé
```
GET /v2/profile
Authorization: Bearer <JWT_TOKEN>
```
- JWT obligatoire
- Vérification que l'utilisateur demande son propre profil
- Données sensibles enmasquées ou supprimées
- **Résultat**: Accès refusé à données d'autres utilisateurs

---

### 2. Brute Force (Rate Limiting)

**Concept**: Un attaquant envoie des milliers de requêtes pour deviner un mot de passe.

#### V1 - Vulnérable
- Aucune limite de requêtes
- Accepte 20+ requêtes par seconde
- **Résultat**: Compte compromise en quelques secondes

#### V2 - Sécurisé
- Limite: 5 requêtes par minute
- HTTP 429 (Too Many Requests) après dépassement
- **Résultat**: Protection contre attaques brute force

---

### 3. Replay Attack (Timestamp Validation)

**Concept**: Un attaquant capture une transaction valide et la rejoue plusieurs fois.

#### V1 - Vulnérable
```json
{
  "from_user": "user1",
  "to_user": "attacker",
  "amount": 100,
  "timestamp": 1704067200  // Timestamp du 1er janvier 2024
}
```
- Pas de vérification du timestamp
- Transactions anciennes accepted
- **Résultat**: Double dépense, transferts non autorisés

#### V2 - Sécurisé
- Validation: timestamp doit être dans les 10 dernières secondes
- HTTP 403 (Forbidden) si expiré
- **Résultat**: Replay impossible, transactions valides seulement si récentes

---

## Authentification et Autorisation

### JWT Token Structure

**Header**:
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload**:
```json
{
  "sub": "3",           // Subject (user_id)
  "role": "user",       // Role utilisateur
  "exp": 1704153600     // Expiration (unix timestamp)
}
```

**Signature**: HS256 avec secret key

### Flows

#### 1. Login
```
POST /login
{
  "username": "marmoha",
  "password": "hacker123"
}

Response:
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": "3",
  "role": "user"
}
```

#### 2. Utilisez le token
```
GET /v2/profile
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3. Vérification Gateway
- Extrait le token du header Authorization
- Vérifie la signature HS256
- Vérifie l'expiration
- Transmet le token au service cible

---

## Pipeline de Tests

### Endpoint
```
POST /system/tests
{
  "version": "v1"  ou "v2"
}
```

### Réponse

#### V1 (6 tests de vulnérabilités)
```json
{
  "report": {
    "version": "v1",
    "total_tests": 6,
    "passed": 6,
    "tests": [
      {
        "name": "test_bola_v1_sin_autenticacion",
        "outcome": "passed",
        "duration": 0.45,
        "file": "tests/test_security_v1.py"
      },
      // ... 5 autres tests montrant les vulnérabilités
    ]
  }
}
```

#### V2 (7 tests de protections)
```json
{
  "report": {
    "version": "v2",
    "total_tests": 7,
    "passed": 7,
    "tests": [
      {
        "name": "test_bola_v2_requiere_jwt",
        "outcome": "passed",
        "duration": 0.47,
        "file": "tests/test_security_v2.py"
      },
      // ... 6 autres tests montrant les protections
    ]
  }
}
```

---

## Simulation d'Attaques

### Endpoint
```
POST /system/simulate
{
  "attack_type": "bola|bruteforce|replay",
  "api_version": "v1|v2"
}
```

### Résultats

#### BOLA v1
```json
{
  "success": true,
  "target_user_id": "2",
  "stolen_data": {
    "name": "Autre Utilisateur",
    "email": "user2@example.com",
    "iban": "FR1420041010050500013M02606",
    "balance": 5000
  }
}
```

#### BOLA v2
```json
{
  "success": false,
  "error": "JWT required"
}
```

---

## Audit de Sécurité

### Endpoint
```
POST /system/attack_audit
{
  "attack_type": "bola|bruteforce|replay",
  "api_version": "v1|v2"
}
```

### Exemple: BOLA V1
```json
{
  "title": "BOLA - Acces sans Authentification",
  "severity": "CRITIQUE",
  "description": "L'API V1 n'exige PAS de JWT...",
  "impact": {
    "data_stolen": ["IBAN", "Adresse", "Email", "Solde"],
    "risk_level": "CRITIQUE"
  },
  "root_causes": [
    "Pas de JWT",
    "Pas de verification propriete",
    "Parametrage du chemin expose les donnees"
  ],
  "remediation": [
    "Exiger JWT pour tous les endpoints",
    "Verifier que l'utilisateur demande ses propres donnees",
    "Utiliser IDs internes, pas exposes en URL"
  ]
}
```

---

## Base de Données

### Utilisateurs par défaut

| user_id | username | password | balance |
|---------|----------|----------|---------|
| 1 | admin | admin123 | 10000 |
| 2 | user2 | user2pass | 5000 |
| 3 | marmoha | hacker123 | 2000 |
| 4 | alice | alice123 | 3000 |
| 5 | bob | bob123 | 1500 |

---

## Scénarios d'Apprentissage

### Scénario 1: Exploitation BOLA V1
1. Connectez-vous avec `marmoha / hacker123`
2. Lancez "Simulation BOLA" sur V1
3. Observez: Données d'autres utilisateurs volées
4. Testez avec V2: Accès refusé

### Scénario 2: Détection Rate Limiting
1. Lancez "Simulation Brute Force" sur V1
2. Observez: 20+ requêtes acceptées
3. Lancez sur V2: Bloqué après 5 requêtes (HTTP 429)

### Scénario 3: Replay Attack
1. Lancez "Simulation Replay" sur V1
2. Observez: Transaction ancienne acceptée (double dépense)
3. Lancez sur V2: Bloqué due timestamp expiré (HTTP 403)

---

## Endpoints de Support

### Health Check
```
GET /health

Response:
{
  "gateway": "healthy",
  "services": {
    "auth_service": {"status": "healthy"},
    "user_service": {"status": "healthy"},
    "transaction_service": {"status": "healthy"},
    "audit_service": {"status": "healthy"}
  }
}
```

### Service Discovery
```
GET /services

Response:
{
  "gateway": {...},
  "services": {...}
}
```

### Documentation API
```
GET /docs

(Swagger/OpenAPI interactive documentation)
```

---

## Configuration Sécurité

### V1 - Configuration Dangereuse
```python
# Pas d'authentification pour /v1/profile/{id}
# Pas de rate limiting
# Pas de validation timestamp
```

### V2 - Configuration Sécurisée
```python
# JWT obligatoire
# Vérification propriété utilisateur
# Rate limiting 5 req/min
# Validation timestamp 10s maximum
# Données sensibles enmasquées
```

---

## Fichiers du Projet

```
app/
  ├── database.py          # Simulated database
  ├── main.py             # Gateway orchestration
  ├── core/
  │   ├── auth.py         # JWT verification
  │   └── security.py     # Rate limiting, validation
  └── routers/
      ├── system.py       # System endpoints (audit, tests)
      ├── v1_insecure.py  # V1 vulnerable endpoints
      └── v2_secure.py    # V2 protected endpoints

attacks/
  ├── attack_bola.py      # BOLA simulation
  ├── attack_bruteforce.py # Rate limiting test
  └── attack_replay.py    # Replay attack test

frontend/
  ├── index.html         # Interface
  ├── script.js          # Interactions
  └── style.css          # Styling

tests/
  ├── test_security_v1.py # V1 vulnerability tests
  └── test_security_v2.py # V2 protection tests
```

---

## Erreurs Courantes

### 401 Unauthorized
- Cause: JWT invalide ou manquant
- Solution: Connectez-vous via `/login` pour obtenir un JWT valide

### 403 Forbidden
- Cause: Timestamp expiré (Replay Attack V2)
- Solution: Utilisez un timestamp récent (moins de 10 secondes)

### 429 Too Many Requests
- Cause: Limite de requêtes dépassée
- Solution: Attendez 1 minute avant reessayer

### 404 Not Found
- Cause: Endpoint incorrect
- Solution: Vérifiez le chemin de l'endpoint

---

## Ressources Pédagogiques

- **OWASP API Security**: https://owasp.org/www-project-api-security/
- **JWT Best Practices**: https://tools.ietf.org/html/rfc7519
- **Rate Limiting**: https://en.wikipedia.org/wiki/Rate_limiting
- **BOLA Vulnerabilities**: https://owasp.org/API-Security/API3_2019-Broken_Object_Level_Authorization

---

## Support et Feedback

Pour des questions ou améliorations:
- Consultez les logs Gateway: `/tmp/gateway.log`
- Vérifiez la santé des services: `GET /health`
- Revoyez les tests: `POST /system/tests`

---

**Version**: 1.0  
**Date**: 7 Février 2026  
**Plateforme**: ESMTbanqueSecure Educational Platform
