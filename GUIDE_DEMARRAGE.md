# 🚀 GUIDE DE DÉMARRAGE RAPIDE - ESMTbanqueSecure

## ✅ État Actuel du Système

Tous les services sont **opérationnels** et les attaques fonctionnent correctement !

---

## 📍 URLs d'Accès

| Service | URL | Statut |
|---------|-----|--------|
| **Frontend** | http://127.0.0.1:3000 | ✅ |
| **Gateway** | http://127.0.0.1:8000 | ✅ |
| **Auth Service** | http://127.0.0.1:8001 | ✅ |
| **User Service** | http://127.0.0.1:8002 | ✅ |
| **Transaction Service** | http://127.0.0.1:8003 | ✅ |
| **Audit Service** | http://127.0.0.1:8004 | ✅ |
| **Documentation API** | http://127.0.0.1:8000/docs | ✅ |

---

## 🎮 Utilisation du Frontend

### 1. Ouvrir l'Interface Web
```bash
# Dans votre navigateur :
http://127.0.0.1:3000
```

### 2. Se Connecter

**Utilisateurs de Test :**
| Username | Password | User ID | Rôle |
|----------|----------|---------|------|
| ibnou | admin123 | 1 | admin |
| rachidatou | secure456 | 2 | user |
| marmoha | hacker123 | 3 | user |
| cheikhna | test789 | 4 | user |
| aicha | pass000 | 5 | user |

**Exemple :**
1. Cliquer sur "Sélectionner Version API" → Choisir **V1** ou **V2**
2. Username : `marmoha`
3. Password : `hacker123`
4. Cliquer sur "Se Connecter"

### 3. Tester les Fonctionnalités

#### A. Consulter le Profil
- Cliquer sur "Afficher mon Profil"
- **V1** : Affiche TOUTES les données (IBAN, adresse, email)
- **V2** : Affiche uniquement les données nécessaires (sécurisé)

#### B. Faire un Transfert
1. Sélectionner un destinataire dans le menu déroulant
2. Entrer un montant (ex: 1000)
3. Cliquer sur "Transférer"
- **V1** : Transfert instantané (pas de vérification)
- **V2** : Transfert avec JWT et timestamp (sécurisé)

#### C. Lancer des Attaques

**BOLA/IDOR Attack :**
1. Sélectionner une victime (ex: rachidatou - User ID 2)
2. Cliquer sur "Lancer Attaque BOLA"
- **V1** : ❌ Attaque réussie (données volées)
- **V2** : ✅ Attaque bloquée (protection JWT)

**Brute Force Attack :**
1. Sélectionner une cible
2. Entrer le nombre de requêtes (ex: 20)
3. Cliquer sur "Lancer Attaque Force Brute"
- **V1** : ❌ Toutes les requêtes acceptées
- **V2** : ✅ Rate limiting actif

**Replay Attack :**
1. D'abord faire un transfert normal
2. Cliquer sur "Lancer Attaque Replay"
- **V1** : ❌ Transfert rejoué 2 fois
- **V2** : ✅ Timestamp expiré, attaque bloquée

---

## 🧪 Tests en Ligne de Commande

### Test Rapide - BOLA Attack V1
```bash
curl -X POST http://127.0.0.1:8000/system/simulation \
  -H 'Content-Type: application/json' \
  -d '{
    "script_name": "bola",
    "target_url": "http://127.0.0.1:8000/v1/profile",
    "attacker_user_id": 3,
    "target_user_id": 2
  }' | python3 -m json.tool
```

**Résultat attendu :**
```json
{
  "success": true,
  "message": "🚨 BOLA ATTACK SUCCESSFUL! Attacker stole data from rachidatou!",
  "details": {
    "stolen_data": {
      "username": "rachidatou",
      "balance": 68993.0
    }
  }
}
```

### Test Complet Automatisé
```bash
python3 test_all_attacks.py
```

**Résultat attendu :**
```
✅ TOUS LES TESTS RÉUSSIS ! 5/5 (100%)
   • V1 : Toutes les attaques fonctionnent (vulnérable)
   • V2 : Toutes les attaques bloquées (sécurisé)
```

---

## 🔧 Gestion des Services

### Démarrer Tous les Services
```bash
bash start_services.sh
```

### Arrêter Tous les Services
```bash
bash stop_services.sh
```

### Redémarrer le Gateway Uniquement
```bash
lsof -i :8000 | tail -1 | awk '{print $2}' | xargs kill -9 2>/dev/null
cd /Users/ibnou/Downloads/Projet_Esmt_Network
python3 gateway/main.py > logs/gateway.log 2>&1 &
```

### Vérifier l'État des Services
```bash
curl http://127.0.0.1:8000/health | python3 -m json.tool
```

**Résultat attendu :**
```json
{
  "gateway": "healthy",
  "auth_service": "healthy",
  "user_service": "healthy",
  "transaction_service": "healthy",
  "audit_service": "healthy"
}
```

---

## 📊 Surveillance et Logs

### Voir les Logs en Temps Réel

**Gateway :**
```bash
tail -f logs/gateway.log
```

**User Service :**
```bash
tail -f logs/user_service.log
```

**Transaction Service :**
```bash
tail -f logs/transaction_service.log
```

**Tous les logs :**
```bash
tail -f logs/*.log
```

### Vérifier les Ports Occupés
```bash
lsof -i :8000  # Gateway
lsof -i :8001  # Auth
lsof -i :8002  # User
lsof -i :8003  # Transaction
lsof -i :8004  # Audit
lsof -i :3000  # Frontend
```

---

## 🎯 Scénarios de Démonstration

### Scénario 1 : Vulnérabilité BOLA (V1)
1. Se connecter avec **marmoha** (user_id: 3)
2. Aller sur l'onglet "Attaques"
3. Sélectionner **rachidatou** comme victime
4. Lancer l'attaque BOLA
5. **Résultat :** Toutes les données de rachidatou sont volées (balance, IBAN, email)

### Scénario 2 : Protection BOLA (V2)
1. Basculer sur **V2**
2. Se connecter avec **marmoha**
3. Lancer la même attaque BOLA
4. **Résultat :** ✅ Attaque bloquée - JWT vérifie l'ownership

### Scénario 3 : Brute Force (V1 vs V2)
1. **Sur V1 :** Lancer 20 requêtes → Toutes acceptées
2. **Sur V2 :** Lancer 20 requêtes → Rate limiting bloque après 5

### Scénario 4 : Replay Attack (V1 vs V2)
1. Faire un transfert de 500 FCFA
2. **Sur V1 :** Rejouer → Transfert dupliqué (1000 FCFA perdus)
3. **Sur V2 :** Rejouer → Timestamp expiré, attaque bloquée

---

## 📚 Documentation Complète

| Document | Description |
|----------|-------------|
| `README.md` | Vue d'ensemble du projet |
| `DOCUMENTATION_API.md` | Référence complète de l'API |
| `TECHNICAL_GUIDE.md` | Guide technique détaillé |
| `RAPPORT_CORRECTIONS.md` | Détails des corrections appliquées |

---

## 🆘 Dépannage

### Problème : Port déjà utilisé
```bash
# Libérer le port 8000 (Gateway)
lsof -i :8000 | tail -1 | awk '{print $2}' | xargs kill -9

# Libérer tous les ports
bash stop_services.sh
```

### Problème : Services ne démarrent pas
```bash
# Vérifier Python 3
python3 --version  # Doit être >= 3.8

# Installer les dépendances
pip3 install -r requirements.txt

# Vérifier les logs
cat logs/gateway.log
```

### Problème : Frontend ne s'affiche pas
```bash
# Redémarrer le frontend
lsof -i :3000 | tail -1 | awk '{print $2}' | xargs kill -9
cd frontend && python3 -m http.server 3000 --bind 127.0.0.1 &
```

### Problème : Tests échouent
```bash
# Vérifier que tous les services tournent
curl http://127.0.0.1:8000/health

# Relancer les services
bash stop_services.sh
bash start_services.sh

# Attendre 3 secondes puis relancer les tests
sleep 3 && python3 test_all_attacks.py
```

---

## 📞 Ressources Utiles

### Commandes Rapides

**Tout redémarrer :**
```bash
bash stop_services.sh && bash start_services.sh && sleep 3 && curl http://127.0.0.1:8000/health
```

**Test complet :**
```bash
python3 test_all_attacks.py
```

**Ouvrir le frontend :**
```bash
open http://127.0.0.1:3000  # macOS
```

### Endpoints Importants

**Login :**
```bash
curl -X POST http://127.0.0.1:8001/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"marmoha","password":"hacker123"}'
```

**Profil V1 (vulnérable) :**
```bash
curl http://127.0.0.1:8002/v1/profile/2
```

**Transfert V1 :**
```bash
curl -X POST http://127.0.0.1:8003/v1/transfer \
  -H 'Content-Type: application/json' \
  -d '{"from_user_id":1,"to_user_id":2,"amount":1000}'
```

---

## ✅ Checklist de Vérification

- [ ] Tous les services sont démarrés (6 services)
- [ ] Health check retourne "healthy" pour tous
- [ ] Frontend accessible sur http://127.0.0.1:3000
- [ ] Connexion fonctionne (login retourne un token)
- [ ] Attaque BOLA V1 réussit (données volées)
- [ ] Attaque BOLA V2 bloquée (protection JWT)
- [ ] Attaque Replay V1 réussit (transfert dupliqué)
- [ ] Attaque Replay V2 bloquée (timestamp expiré)
- [ ] Tests automatisés passent (5/5)

---

**Dernière mise à jour :** 12 février 2025  
**Statut :** 🎉 **SYSTÈME OPÉRATIONNEL**
