# 🔓 ESMTbanqueSecure - Demonstrations d'Attaques de Sécurité

## 📋 Vue d'ensemble

Ce dossier contient des démonstrations **DYNAMIQUES** et **RÉELLES** de 3 vulnérabilités de sécurité courantes:

- **BOLA** (Broken Object Level Authorization) - Accès non-autorisé aux données d'autres utilisateurs
- **Brute Force** (Attaques par force brute) - Deviner les mots de passe par essai-erreur
- **Replay** (Rejeu de requêtes) - Dupliquer des transactions légales

> ✅ **IMPORTANT**: Ces scripts utilisent les **VRAIS utilisateurs et VRAIES données** du système. Tous les transferts, mots de passe testés et accès sont contre l'API réelle.

---

## 🚀 Démarrage rapide

### 1. Démarrer les services
```bash
cd ..
./start_services.sh
```

### 2. Lancer une attaque
```bash
cd attacks

python3 run_bola.py        # BOLA - Accès non-autorisé
python3 run_replay.py      # Replay - Transaction dupliquée
python3 run_bruteforce.py  # Brute Force - Deviner le mot de passe
```

---

## 🔐 1. BOLA - Broken Object Level Authorization

### 📚 Concept
Une implémentation incorrecte du contrôle d'accès qui permet à un utilisateur d'accéder aux ressources d'autres utilisateurs simplement en modifiant l'ID dans l'URL.

### 🎯 Comment ça marche

```
Vous êtes user 3 (marmoha)
Vous accédez: GET /v1/profile/1  (sans authentification)
✗ Vous voyez le profil de user 1 (ibnou)!
```

### 📊 Ce que vous pouvez voir
- ✗ Solde bancaire complet
- ✗ Email personnel
- ✗ Adresse complète
- ✗ IBAN complet

### 🧪 Lancer l'attaque
```bash
python3 run_bola.py

# 1. Choisissez votre user ID
# 2. Le script teste l'accès à TOUS les autres profils
# 3. Observez les données sensibles exposées
```

### 📈 Résultats
```
🚨 VULNÉRABILITÉ CONFIRMÉE!

✗ Accès non-autorisé à 4/4 autres comptes
✗ Données sensibles exposées: balance, email, IBAN

Comptes compromis:
  📋 ibnou (user 1)
     Balance: 830,212 FCFA
     Email: ibnou@esmtbanque.sn
     IBAN: SN76 0000 1111 2222
  ...
```

---

## 🔓 2. Brute Force - Attaques par force brute

### 📚 Concept
Essayer automatiquement de nombreux mots de passe jusqu'à en trouver un qui marche.

### 🎯 Comment ça marche

```
Cible: moussa

Tentative  1: password123     ❌ Échoué
Tentative  2: qwerty          ❌ Échoué
Tentative  3: hacker123       ✅ SUCCÈS!

Token JWT reçu → Compte compromis!
```

### 🧪 Lancer l'attaque
```bash
python3 run_bruteforce.py

# 1. Sélectionnez un utilisateur cible
# 2. Le script teste 28 mots de passe courants
# 3. Observe l'efficacité en V1 vs V2
```

### 📊 Mots de passe testés
```
password, 12345678, qwerty, abc123, password123, hacker123,
admin, letmein, welcome, monkey, dragon, master, sunshine,
love, freedom, football, baseball, iloveyou, princess,
superuser, test123, pass, test, et plus...
```

### 📈 Résultats

**En V1 (Sans protection):**
```
❌ Tentative 25: hacker123 → ✅ SUCCESS!

🚨 COMPTE COMPROMIS!
   Token JWT: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   Compte moussa est maintenant compromis!
```

**En V2 (Avec protection):**
```
❌ Tentative  6: Erreur 429 (Too Many Requests)
❌ Tentative 10+: Erreur 429 (Rate limited)

✅ RÉSISTANT AU BRUTEFORCE
   Rate limiting bloque après 5 tentatives/minute
```

---

## 🔄 3. Replay - Rejeu de requêtes

### 📚 Concept
Capturer une requête valide, puis la rejouer plus tard pour dupliquer l'action.

### 🎯 Comment ça marche

```
1️⃣  Transfert original
    User 1 → User 3: 50 FCFA
    POST /v1/transfer [Requête capturée]
    ✓ Acceptée | Soldes changent

12 secondes plus tard

2️⃣  Rejeu de la MÊME requête
    [Requête identical envoyée à nouveau]
    ✓ Acceptée À NOUVEAU! (Problème!)
    
Résultat: 100 FCFA au total!
```

### 🧪 Lancer l'attaque
```bash
python3 run_replay.py

# 1. Sélectionnez user attaquant
# 2. Sélectionnez user destinataire  
# 3. Montant du transfert
# 4. Le script va:
#    - Faire un transfert RÉEL
#    - Capturer la requête
#    - Attendre 12 secondes
#    - Rejouer la requête
#    - Vérifier les soldes
```

### 📈 Résultats

**En V1 (Sans protection):**
```
1️⃣  Premier transfert: 50 FCFA
    ✓ Accepté
    User 1: 830312 → 830262
    User 3:   59676 →   59726

6️⃣  Rejeu de la MÊME requête
    ✓ Accepté (PROBLÈME!)

8️⃣  Soldes après rejeu:
    User 1: 830262 → 830212 (-50 supplémentaires!)
    User 3:   59726 →   59776 (+50 supplémentaires!)

🚨 RÉSULTAT: 100 FCFA avec UNE SEULE action!
```

**En V2 (Avec protection):**
```
1️⃣  Premier transfert: 50 FCFA
    ✓ Accepté + nonce généré

6️⃣  Rejeu avec MÊME nonce
    ❌ Rejeté! "Nonce déjà utilisé"

✅ PROTECTION FONCTIONNELLE
   Chaque requête a nonce unique + timestamp
```

---

## 📊 Données réelles utilisées

Tous les scripts chargent les **VRAIS utilisateurs** de la base de données:

| ID | Username | Balance | Email | IBAN |
|----|----------|---------|-------|------|
| 1 | ibnou | 830,212 FCFA | ibnou@esmtbanque.sn | SN76 0000 1111 2222 |
| 2 | rachidatou | 56,530 FCFA | rachou.pro@gmail.com | SN76 1234 5678 9012 |
| 3 | marmoha | 59,726 FCFA | marmoha@darkweb.xyz | SN76 9999 8888 7777 |
| 4 | moussa | 33,000 FCFA | moussa@blocked.sn | SN76 0000 0000 0000 |
| 5 | mahamadou | 301,332 FCFA | mahamadou@esmtbanque.sn | SN76 5555 4444 3333 |

**Mot de passe partagé pour tests**: `hacker123`

---

## 🔄 Versions V1 vs V2

| Fonctionnalité | V1 | V2 |
|---|---|---|
| **Accès profil** | ❌ Pas d'auth | ✅ JWT requis |
| **Rate limiting** | ❌ Aucun | ✅ 5 req/minute |
| **Nonce** | ❌ Absent | ✅ Unique + temporal |
| **BOLA** | 🚨 Vulnérable | ✅ Protégée |
| **Brute Force** | 🚨 Vulnérable | ✅ Protégée |
| **Replay** | 🚨 Vulnérable | ✅ Protégée |

---

## 🎓 Utilisations recommandées

### Pour l'enseignement
```bash
# Terminal 1: Lancer les services
./start_services.sh

# Terminal 2: Démonstration
python3 attacks/run_bola.py        # Montrer accès non-autorisé
python3 attacks/run_replay.py      # Montrer transaction dupliquée
python3 attacks/run_bruteforce.py  # Montrer faiblesse des mots de passe
```

### Pour la vérification de sécurité
```bash
# Tester que V2 bloque les attaques
python3 attacks/run_bola.py        # ✅ Doit échouer
python3 attacks/run_bruteforce.py  # ✅ Doit échouer (429)
python3 attacks/run_replay.py      # ✅ Doit échouer (timestamp)
```

---

## 📝 Notes importantes

### 1. Données réelles
- Scripts chargent les **VRAIS utilisateurs** de `data/users.json`
- Les transferts **MODIFIENT réellement** les soldes
- Les mots de passe **tests contre l'API réelle**
- Les accès **affichent les VRAIES données**

### 2. Environnement sûr
- Base de données réinitialisée à chaque `./start_services.sh`
- Pas de données réelles en production
- Pour l'éducation et les tests locaux uniquement

### 3. Audit trail
- Tous les accès et transferts sont loggés
- Vérifiable dans `logs/audit_logs.json`
- Traces des attaques conservées

---

## 🛡️ Protections recommandées

### Contre BOLA
- ✅ Authentification JWT obligatoire
- ✅ Vérifier l'identité pour chaque accès
- ✅ Role-based access control (RBAC)

### Contre Brute Force
- ✅ Rate limiting (5 requests/minute)
- ✅ Délai progressif entre tentatives
- ✅ Blocage après 10 échoues
- ✅ CAPTCHA pour comptes suspects

### Contre Replay
- ✅ Nonce aléatoire unique par requête
- ✅ Timestamp avec validité limitée
- ✅ Signature cryptographique
- ✅ Hashing de la requête complète

---

## 📞 Dépannage

### Les services ne répondent pas
```bash
curl http://127.0.0.1:8000/health
# État des services
```

### Relancer les services
```bash
./stop_services.sh
sleep 2
./start_services.sh
```

### Vérifier les logs
```bash
curl -s http://127.0.0.1:8000/audit/logs | python3 -m json.tool | head -30
```

---

**Version**: 2.0 (Dynamique - Vraies données)  
**Statut**: ✅ Opérationnel  
**Dernière mise à jour**: 2024
