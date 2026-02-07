# ESMTbanqueSecure - Concepts de Sécurité

## Définitions fondamentales

### Qu'est-ce que la sécurité API?

La **sécurité API** (Application Programming Interface) est l'ensemble des mesures et des protocoles qui protègent les données transmises entre applications. Une API insécurisée peut permettre aux attaquants d'accéder à des informations sensibles, de modifier des données ou de paralyser les services.

Les APIs modernes utilisent plusieurs couches de sécurité:
- **Authentification**: Vérifier l'identité de l'utilisateur (qui êtes-vous?)
- **Autorisation**: Vérifier les permissions (avez-vous le droit d'accéder?)
- **Chiffrement**: Protéger les données en transit
- **Audit**: Tracer toutes les actions pour détection de fraude

### Vulnérabilité vs Sécurité

**Vulnérabilité**: Un défaut dans le code ou la configuration qui permet une attaque
- Exemple: Pas de vérification du propriétaire dans BOLA

**Sécurité**: Les contrôles pour prévenir les vulnérabilités
- Exemple: Vérifier que l'utilisateur accède uniquement à ses données

---

## 1. JWT (JSON Web Tokens)

### Définition

**JWT** (RFC 7519) est un standard ouvert pour représenter des informations sécurisées de manière compacte et auto-contenue entre deux parties. C'est un format de *token* (jeton d'authentification) signé numériquement.

### Termes fondamentaux

**Token**: Un jeton est une chaîne de caractères sécurisée qui prouve l'identité d'un utilisateur. Pourquoi pas les mots de passe? Les tokens expirent et peuvent être révoqués, contrairement aux mots de passe qui sont permanents.

**Signature**: Un code mathématique qui prouve que le token n'a pas été modifié. Si quelqu'un change ne serait-ce qu'un caractère du token, la signature devient invalide.

**Claim**: Une affirmation sur l'utilisateur encodée dans le token. Exemple: `sub` = "ibnou" signifie "le sujet de ce token est ibnou".

### Pourquoi utiliser JWT?

| Problème | Solution JWT |
|----------|-------------|
| Mots de passe envoyés à chaque requête | Token à durée limitée |
| Serveur doit chercher en base de données | Données intégrées au token |
| Impossible de revoquer l'accès rapidement | Expiration automatique (1h) |



```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJzdWIiOiJhbGljZSIsImV4cCI6MTcwMTUwMDAwMH0.
TJVA95OrM7E2cBab30RMHrHDcEfxjoYZgeFONFh7HgQ

│─────────┬──────────────┬──────────────┬───────────────┤
│ Header  │   Payload    │  Signature   │    Base64url  │
│─────────┴──────────────┴──────────────┴───────────────┤
```

### Composants

**Header:**
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload (Claims):**
```json
{
  "sub": "alice",              // Subject (username)
  "exp": 1701500000,           // Expiration time
  "iat": 1701496400,           // Issued at
  "role": "admin"              // Custom claim
}
```

**Signature:**
```
HMACSHA256(
  base64UrlEncode(header) + "." + base64UrlEncode(payload),
  secret_key
)
```

### Implémentation dans le projet

**Génération (Auth Service):**
```python
# V1 (Vulnérable): Pas d'expiration
token = create_access_token(data={"sub": username})
# Token valide indéfiniment!

# V2 (Sécurisé): Expiration 1 heure
expires = datetime.utcnow() + timedelta(hours=1)
token = create_access_token(data={"sub": username}, expires_delta=expires)
```

**Utilisation (User Service):**
```python
# Client: Authorization: Bearer {TOKEN}

# Serveur V1: Pas de vérification
def get_user_v1(user_id):
    return users[user_id]  # N'importe qui peut accéder!

# Serveur V2: Vérification JWT
def get_user_v2(current_user: str, user_id: str):
    if current_user != user_id:  # Comparaison utilisateur
        raise HTTPException(status_code=403, detail="Forbidden")
    return users[user_id]
```

### Cycle de vie JWT

```
1. Login → Auth Service génère JWT
   POST /auth/login
   ↓
2. JWT contient: usuario, expiration, signature
   ↓
3. Client envoie JWT à chaque requête
   Headers: Authorization: Bearer {JWT}
   ↓
4. Service vérifie signature + expiration
   ↓
5. Si valide → Requête acceptée
   Si expiré → 401 Unauthorized
```

### Sécurité JWT dans ESMTbanqueSecure

| Aspect | V1 | V2 |
|--------|----|----|
| Génération | Sans expiration | 1 heure |
| Stockage | Client (localStorage) | Client (localStorage) |
| Transmission | Authorization header | Authorization header |
| Vérification | Aucune | Signature + Expiration |
| Revocation | Impossible | Possible (blacklist) |

---

## 2. Bcrypt - Hashage sécurisé des mots de passe

### Définition fondamentale

**Hachage (Hashing)**: Une fonction mathématique unidirectionnelle qui transforme un mot de passe en une chaîne impossible à inverser.

```
Mot de passe: "password123"
    ↓ HASH (unidirectionnel)
Résultat: "$2b$12$XL.Z6BZSqYbkAh6f0y3be..."
    ↓
Impossible de retrouver "password123" à partir du résultat!
```

**Pourquoi pas SHA256 ou MD5?**
- MD5: Rapide = dangereux. Un attaquant peut tester 100 milliards de combinaisons par seconde
- SHA256: Rapide = dangereux. Pas prévu pour les mots de passe
- **Bcrypt**: Lent par conception = sûr. Prend ~100ms par hachage

### Termes clés

**Salt (Sel)**: Une chaîne aléatoire ajoutée au mot de passe avant hachage. Empêche les attaques par *rainbow tables* (tables précalculées).

```
Rainbow Table (mauvais):
password123 → 482c811da5d5b4bc6d497ffa98491e38  (MD5 précalculé)

Avec Salt (bon):
password123 + RandomSalt47 → Impossible de précalculer!
```

**Cost Factor**: Le nombre d'itérations (2^12 = 4096). Plus élevé = plus lent = plus sûr.

```
Plaintext Password
        ↓
    [SALT]
        ↓
    [HASH x 2^12 iterations]
        ↓
    Stored Hash
    
$2b$12$XL.Z6BZSqYbkAh6f0y3be.gFVlPXlyV9jx2/HvTVXEcsMMzVpGfIi
│ ││ │  │                      │
│ ││ │  │                      └─ Hash (31 chars)
│ ││ │  └─ Salt (22 chars)
│ ││ └──── Cost factor (12 = 2^12 iterations)
│ │└────── Version (2b)
│ └─────── Algorithm (2 = Bcrypt)
└────────── Prefix
```

### Implémentation dans le projet

**Stockage du mot de passe:**
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# À la création d'utilisateur
hashed_password = pwd_context.hash("password123")
# $2b$12$XL.Z6BZSqYbkAh6f0y3be.gFVlPXlyV9jx2/HvTVXEcsMMzVpGfIi

# Stocké dans users.json avec:
{
  "id": "user_001",
  "username": "alice",
  "password_hash": "$2b$12$XL.Z6BZSqYbkAh6f0y3be.gFVlPXlyV9jx2/HvTVXEcsMMzVpGfIi"
}
```

**Vérification au login:**
```python
# Client envoie: plaintext "password123"
# Serveur récupère: hash stocké "$2b$12$..."

is_valid = pwd_context.verify("password123", stored_hash)
if is_valid:
    # Génère JWT
else:
    # Reject login
```

### Comparaison des méthodes

| Méthode | Hashable | Rainbow Table | Temps | Sécurité |
|---------|----------|--------------|-------|----------|
| Plaintext | Non | N/A | 0ms | 🔴 CRITIQUE |
| MD5 | Oui | Oui | 0.001ms | 🔴 Faible |
| SHA256 | Oui | Oui | 0.01ms | 🟠 Moyen |
| Bcrypt (12) | Oui | Non | 100ms | 🟢 Fort |

**Pourquoi 100ms c'est bon:**
- Pour utilisateur légitime: imperceptible (une fois par session)
- Pour attaquant: 1M tentatives = 100K secondes = 28 heures

---

## 3. Rate Limiting - Protection contre les attaques par force brute

### Définitions

**Brute Force Attack**: Une attaque où l'attaquant essaie tous les mots de passe possibles jusqu'à en trouver un valide.

```
Attaquant essaie:
1. password123 ✗
2. password456 ✗
3. passwor1000 ✗
...
10000. correctpassword ✓ TROUVÉ!
```

**Rate Limiting**: Limiter le nombre de requêtes qu'un utilisateur/IP peut faire dans une fenêtre de temps. 

**Throttling**: Ralentir les requêtes au lieu de les rejeter. Moins agressif que le rate limiting.

### Pourquoi c'est essentiel

Sans rate limiting → facile de casser les mots de passe:
```
10 tentatives/seconde = 600 mots de passe testés/minute
```

Avec rate limiting (5 req/minute):
```
5 tentatives/60sec = 1 tentative/12 secondes
= 7200 secondes pour 10000 tentatives = 2 heures!
```

### Types de rate limiting

```python
# slowapi library
limiter = Limiter(key_func=get_remote_address)

@app.post("/users/{version}/auth/login")
@limiter.limit("5/minute")  # 5 requêtes par minute
async def login(credentials):
    # Logique login
```

### Schéma temporel

**Hypothèse: Limite 5 req/minute**

```
Minute 1 (00:00 - 01:00)
├── 00:05 - Requête 1 ✓
├── 00:10 - Requête 2 ✓
├── 00:15 - Requête 3 ✓
├── 00:20 - Requête 4 ✓
├── 00:25 - Requête 5 ✓
├── 00:26 - Requête 6 ✗ 429 Too Many Requests
└── 00:30 - Requête 7 ✗ 429 Too Many Requests

Minute 2 (01:00 - 02:00)
├── 01:05 - Requête 8 ✓ (compteur reset)
```

### Impact sur les attaques

**Brute Force (20 mots de passe):**

Sans rate limiting:
```
10 tentatives/sec = 20 tentatives = 2 secondes
```

Avec rate limiting (5/minute):
```
5 tentatives/60 sec = 20 tentatives = 240 secondes (4 minutes)
└─ Temps suffisant pour détecter + bloquer
```

### Implémentation dans le projet

**V1 (Pas de limite):**
```python
@app.post("/users/v1/auth/login")
async def login_v1(credentials):  # Sans @limiter.limit()
    return generate_token(credentials)  # Brute force possible
```

**V2 (Protégé):**
```python
@app.post("/users/v2/auth/login")
@limiter.limit("5/minute")  # Limite appliquée
async def login_v2(credentials):
    return generate_token(credentials)  # Attaques ralentis
```

---

## 4. Anti-Replay (Timestamp Validation)

### Définitions fondamentales

**Replay Attack**: Une attaque où l'attaquant enregistre une requête légitime et la rejoue ultérieurement pour obtenir le même effet.

```
Scénario réel:
1. Alice transfère 100€ à Bob (requête observée par attaquant)
2. Attaquant enregistre la requête en toute (la capture)
3. Attaquant relit la même requête plusieurs fois
4. Résultat: Alice perd 1000€ au lieu de 100€
```

**Timestamp**: Une marque temporelle (date/heure) qui prouve quand la requête a été créée. Format ISO 8601: `2026-02-06T15:30:00Z`

**Nonce** (Number used once): Une valeur aléatoire qui ne peut être utilisée qu'une seule fois. Empêche les replays.

**Idempotence**: Une propriété où faire la même action plusieurs fois produit le même résultat qu'une seule fois (sûr pour les replays).

### Pourquoi Timestamp validation?

| Approche | Avantages | Inconvénients |
|----------|-----------|---------------|
| Nonce unique | Parfait, rejette totalement | Faut stocker tous les nonces |
| Timestamp | Simple, léger | Fenêtre 5min laisse replay court |
| Signature digitale | Prouve l'auteur | Plus complexe |

ESMTbanqueSecure utilise: **Timestamp + vérification logs** (fenêtre 5 minutes)

```
Requête 1: Transfer 100€ from Alice to Bob (Timestamp: 15:30:00)
          ↓ (Interceptée)
Attaquant envoie à nouveau la même requête
Requête 2: Transfer 100€ from Alice to Bob (Timestamp: 15:30:00)
          ↓
Alice perd 200€ au lieu de 100€!
```

### Solution: Timestamp Validation

Chaque requête inclut un timestamp, rejecter les requêtes anciennes.

### Logique

```
Client envoie requête:
{
  "to_user": "bob",
  "amount": 100,
  "timestamp": "2026-02-06T15:30:00Z"
}

Serveur vérifie:
├─ Timestamp est dans les 5 dernières minutes?
│  └─ OUI → Accepter
│  └─ NON → Rejeter (Replay détecté)
```

### Implémentation dans le projet

**V1 (Vulnérable - Pas de timestamp check):**
```python
@app.post("/transactions/v1/transactions")
async def transfer_v1(transfer_data):
    # Pas de vérification de timestamp
    execute_transfer(transfer_data)  # Replay possible!
```

**V2 (Sécurisé - Timestamp validation):**
```python
@app.post("/transactions/v2/transactions")
async def transfer_v2(transfer_data):
    # Vérifier timestamp
    request_time = datetime.fromisoformat(transfer_data["timestamp"])
    current_time = datetime.utcnow()
    
    # Rejeter si > 5 minutes d'écart
    if (current_time - request_time).total_seconds() > 300:
        raise HTTPException(status_code=400, detail="Request too old")
    
    # Rejeter si dans les logs (double-spend)
    if transaction_in_logs(transfer_data):
        raise HTTPException(status_code=400, detail="Duplicate transaction")
    
    execute_transfer(transfer_data)  # Sûr
```

### Impact sur les attaques

**Replay Attack (même requête 10 fois):**

Sans anti-replay (V1):
```
Requête timecode 15:30:00
  ├── Tentative 1 (15:30:05) ✓ Valide, transfer exécuté
  ├── Tentative 2 (15:30:10) ✓ Valide, transfer exécuté
  ├── Tentative 3 (15:30:15) ✓ Valide, transfer exécuté
  └── ... 10× = 1000€ transféré au lieu de 100€
```

Avec anti-replay (V2):
```
Requête timecode 15:30:00
  ├── Tentative 1 (15:30:05) ✓ Valide (< 5 min), transfer exécuté
  ├── Tentative 2 (15:30:10) ✗ Duplicate transaction détecté
  ├── Tentative 3 (15:30:15) ✗ Duplicate transaction détecté
  └── ... = 100€ transféré seulement ✓
```

---

## 5. BOLA (Broken Object Level Authorization)

### Définitions fondamentales

**BOLA** (Broken Object-Level Authorization): Une vulnérabilité API où un utilisateur peut accéder aux objets/ressources d'autres utilisateurs en modifiant simplement l'ID dans l'URL.

**Object**: Une ressource identifiée par un ID unique (profil utilisateur, transaction, document)
- Exemple: `/users/1` = Profil d'ibnou (object avec ID=1)

**Authorization**: Vérifier si l'utilisateur courant a le droit d'accéder à cette ressource
- Droit: "Accès autorisé" (200 OK)
- Refus: "Accès refusé" (403 Forbidden)

**Ownership**: La propriété d'une ressource - ce qu'elle appartient à quel utilisateur
- Exemple: Profil de ibnou appartient à ibnou
- C'est la clé pour éviter BOLA

### Le problème réel

```
Scenario ESMTbanqueSecure:

ibnou se connecte et obtient son JWT
Puis essaie: GET /v1/users/2  (ID de rachidatou)

V1 (Vulnérable): Retourne les données de rachidatou ✗
  {
    "id": 2,
    "username": "rachidatou",
    "balance": 63930.00,  ← ibnou peut voir!
    "email": "rachou.pro@gmail.com"
  }

V2 (Sécurisé): Rejette avec 403 Forbidden ✓
  {
    "error": "You can only access your own profile"
  }
```

### Énumération d'IDs - Comment découvrir tous les users

```
Attaquant teste tous les IDs:
GET /v1/users/1  →  {"username": "ibnou", "balance": 1005470} ✓ Existe
GET /v1/users/2  →  {"username": "rachidatou", "balance": 63930} ✓ Existe
GET /v1/users/3  →  {"username": "marmoha", "balance": 5500} ✓ Existe
GET /v1/users/4  →  {"username": "moussa", "balance": 0} ✓ Existe (inactif)
GET /v1/users/5  →  {"username": "mahamadou", "balance": 205000} ✓ Existe
GET /v1/users/6  →  404 Not Found ✗
...

En 30 secondes, attaquant a mapper TOUS les utilisateurs du système!
```

### Variantes de BOLA

| Variante | Exemple | Impact |
|----------|---------|--------|
| **Ressource directe** | GET /users/2 | Lire données d'autrui |
| **Modification** | PUT /users/2 {balance: 9999999} | Modifier données d'autrui |
| **Suppression** | DELETE /users/2 | Supprimer comptes |
| **Énumération** | GET /users/1,2,3,4,5 | Mapper tous les users |
...
GET /users/999       → Admin user?

Attaquant découvre tous les users en itérant les IDs!
```

### Implémentation dans le projet

**V1 (Vulnérable):**
```python
@app.get("/users/v1/users/{user_id}")
async def get_user_v1(user_id: int):
    # Pas de vérification de qui appelle
    return users[user_id]  # N'importe qui accède à n'importe quel user!
```

**Exploitation réelle:**
```bash
# ibnou s'authentifie avec ses credentials
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "ibnou", "password": "..."}' 
# Reçoit: {"access_token": "JWT_IBNOU"}

# ibnou utilise son token pour accéder au profil de rachidatou (ID=2)
curl -H "Authorization: Bearer JWT_IBNOU" \
     http://localhost:8000/v1/users/2

# Retourne les données secrètes de rachidatou! ✗ BOLA
{
  "id": 2,
  "username": "rachidatou",
  "balance": 63930.00,  ← Solde visible!
  "email": "rachou.pro@gmail.com",
  "address": "Villa 145, Sicap Liberté, Dakar"
}
```

**V2 (Sécurisé):**
```python
@app.get("/users/v2/users/{user_id}")
async def get_user_v2(
    user_id: int,
    current_user_id: int = Depends(get_current_user_id)  # JWT validation
):
    # CRUCIAL: Vérifier l'ownership
    if current_user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    return users[user_id]
```

**Sécurité en V2:**
```bash
# ibnou s'authentifie
JWT_IBNOU décode en: {"sub": 1, "exp": ...}

# Essai accès au profil de rachidatou (ID=2)
curl -H "Authorization: Bearer JWT_IBNOU" \
     http://localhost:8000/v2/users/2

# Rejette avec 403 Forbidden ✓ Accès refusé
{
  "detail": "Forbidden"
}

# Accès propre profil fonctionne (ID=1)
curl -H "Authorization: Bearer JWT_IBNOU" \
     http://localhost:8000/v2/users/1

# Retourne données d'ibnou ✓
{
  "id": 1,
  "username": "ibnou",
  "balance": 1005470.00,
  "email": "ibnou@esmtbanque.sn"
}
```

### Matrice de sécurité

| Concept | V1 | V2 |
|---------|----|----|
| **JWT** | Pas d'expiration | 1 heure |
| **Bcrypt** | Mots de passe hashés | Bcrypt avec salt |
| **Rate Limiting** | Non | 5 req/minute |
| **Anti-Replay** | Non | Timestamp validation |
| **BOLA** | Vulnérable | Vérification ownership |
| **Audit** | Non | Tous les logs |

---

## Résumé des vulnérabilités et corrections

### V1 → V2: Chemins de sécurisation

```
Vulnérabilité V1              Correction V2
────────────────────────────────────────────

JWT sans expiration        →  Expiration 1h
                               + Vérification signature

Pas de rate limit          →  5 req/minute
                               + Détection attaques

Aucune validation replay   →  Timestamp checking
                               + Logs de transactions

BOLA (access n'import qui) →  Vérification user_id
                               + Reject cross-user access

Pas d'audit                →  Logging complet
                               + Traçabilité actions
```

---

## Glossaire complet des termes de sécurité

### Concepts généraux

**API (Application Programming Interface)**: Interface de programmation qui permet à deux applications de communiquer. Exemple: Gateway communique avec Auth Service via une API HTTP.

**HTTP**: Protocole de communication web. Les services ESMTbanqueSecure utilisent HTTP sur les ports 8000-8004.

**Endpoint**: Une URL spécifique sur une API. Exemple: `POST /v2/auth/login` = un endpoint pour se connecter.

**Request**: Une demande envoyée au serveur. Contient: URL, headers, body (données).

**Response**: La réponse du serveur. Contient: status code (200, 403, 401), headers, body (données retournées).

**Status Codes**:
- `200 OK`: Succès
- `400 Bad Request`: Données malformées
- `401 Unauthorized`: Pas authentifié (besoin login)
- `403 Forbidden`: Authentifié mais pas autorisé
- `404 Not Found`: Ressource n'existe pas
- `429 Too Many Requests`: Rate limit dépassé

---

### Authentication & Authorization

**Authentication**: Vérifier l'identité d'un utilisateur (qui êtes-vous?). Réponse: "Vous êtes ibnou"

**Authorization**: Vérifier les permissions (avez-vous le droit?). Réponse: "Vous avez accès à votre profil"

**Credentials**: Les informations pour prouver l'identité (username + password)

**Session**: Une période pendant laquelle un utilisateur reste connecté. JWT remplace les sessions traditionnelles.

**Token**: Un jeton d'authentification qui prouve l'identité sans renvoyer le mot de passe.

**Bearer Token**: Un token envoyé dans le header `Authorization: Bearer {TOKEN}`

---

### Cryptographie et Hachage

**Cryptographie**: Science de cacher les informations par des codes secrets (chiffrement).

**Chiffrement**: Transformer du texte lisible en texte illisible. Peut être reversé (déchiffrement).
```
Plaintext: "bonjour"  →  [ENCRYPT]  →  Ciphertext: "x7$9#@!"  →  [DECRYPT]  →  "bonjour"
```

**Hachage**: Transformer des données en une chaîne impossible à reverser (unidirectionnel).
```
Plaintext: "password123"  →  [HASH]  →  "$2b$12$XL.Z6BZSq..."  (impossible de retrouver)
```

**Hash**: Le résultat du hachage. Toujours la même longueur même si l'input change.

**Collision**: Deux inputs différents produisent le même hash (très rare avec de bons algorithms).

**Salt**: Données aléatoires ajoutées avant hachage pour éviter les rainbow tables.

**Rainbow Table**: Table pré-calculée avec millions de hashes (plaintext → hash).

---

### Tokens et JWT

**Payload**: Les données (claims) encodes dans le token. Exemple: `{"sub": "ibnou", "exp": 1234567890}`

**Claims**: Affirmations sur l'utilisateur dans le token.
- `sub` (subject): L'ID de l'utilisateur (1)
- `exp` (expiration): Quand le token expire (timestamp Unix)
- `iat` (issued at): Quand le token a été créé
- `role`: Rôle de l'utilisateur (user, admin)

**Subject**: La cible du token (généralement l'utilisateur)

**Signature digitale**: Code mathématique qui prouve que le token n'a pas été modifié.

**Base64url**: Encodage spécial pour URLs (sans caractères problématiques)

---

### Attaques et vulnérabilités

**Brute Force Attack**: Essayer tous les mots de passe/IDs possibles jusqu'à en trouver un valide.

**Dictionary Attack**: Brute force utilisant une liste de mots de passe courants (password123, admin, etc)

**Replay Attack**: Enregistrer une requête valide et la renvoyer ultérieurement pour le même effet.

**Man-in-the-Middle (MITM)**: Intercepter la communication entre client et serveur pour voler ou modifier les données.

**Privilege Escalation**: Un utilisateur obtient des permissions à un niveau supérieur que le sien (user → admin)

**BOLA (Broken Object Level Authorization)**: Accès non autorisé à des objets/ressources d'autres utilisateurs.

**API Injection**: Injecter du code malveillant dans les paramètres d'une API.

**DDoS (Distributed Denial of Service)**: Surcharger un serveur avec des millions de requêtes pour le paralyser.

---

### Logging et Audit

**Audit**: Tracer toutes les actions pour compliance et détection de fraude.

**Log Entry**: Un enregistrement d'une action (qui, quoi, quand, résultat).

**Audit Trail**: L'historique complet de toutes les actions.

**Compliance**: Respecter les régulations (conformité légale).

**Non-repudiation**: Impossibilité de nier avoir fait une action (logs le prouvent)

---

### Sécurité au contexte du projet

**Microservices**: Architecture où le système est divisé en services indépendants (5 dans ESMTbanqueSecure).

**Gateway**: Point d'entrée central qui route les requêtes vers les services appropriés.

**Service-to-Service Communication**: Communication entre services via HTTP/REST.

**Database Storage**: Où les données persistantes sont stockées (data/ folder avec JSON).

**Version Control (V1/V2)**: Deux implémentations du même système (une vulnérable, une sécurisée).

**Backward Compatibility**: Maintenir l'ancienne API (V1) tout en supportant la nouvelle (V2).

---

## Utilisateurs du système ESMTbanqueSecure

| ID | Username | Email | Profil | Solde | Statut |
|----|----------|-------|--------|-------|--------|
| 1 | ibnou | ibnou@esmtbanque.sn | Utilisateur avec balance élevée | 1,005,470.00 FCFA | ✓ Actif |
| 2 | rachidatou | rachou.pro@gmail.com | Utilisateur actif | 63,930.00 FCFA | ✓ Actif |
| 3 | marmoha | marmoha@darkweb.xyz | Utilisateur suspecte (test attaquant) | 5,500.00 FCFA | ✓ Actif |
| 4 | moussa | moussa@blocked.sn | Compte suspendu | 0.00 FCFA | ✗ Inactif |
| 5 | mahamadou | mahamadou@esmtbanque.sn | Utilisateur standard | 205,000.00 FCFA | ✓ Actif |

---

## Ressources et références

- **JWT**: https://tools.ietf.org/html/rfc7519
- **Bcrypt**: https://en.wikipedia.org/wiki/Bcrypt
- **OWASP API Security Top 10**: https://owasp.org/www-project-api-security/
- **Rate Limiting**: https://en.wikipedia.org/wiki/Rate_limiting
- **FastAPI**: https://fastapi.tiangolo.com
