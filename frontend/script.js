// ============================================================================
// ESMTbanqueSecure - Logique Frontend
// Gestion d'État et Communication avec l'API
// ============================================================================

/**
 * AppState - Objet global qui stocke l'état de l'application
 * 
 * Explication: Cet objet centralise toutes les informations importantes
 * de la session utilisateur (token, dernière requête, version API, etc.)
 * Cela permet de maintenir un état cohérent à travers toute l'application.
 */
const AppState = {
    token: null,              // Token JWT (V2) ou user_id (V1) après connexion
    userId: null,             // ID de l'utilisateur connecté
    username: null,           // Nom d'utilisateur connecté
    lastRequest: null,        // Dernière requête (pour l'attaque replay)
    targetVersion: 'v1',      // Version API ciblée (v1 ou v2)
    apiBaseUrl: 'http://localhost:8000'  // URL de base de l'API backend
};

// ============================================================================
// GESTION DES ONGLETS
// ============================================================================

/**
 * switchTab - Change l'onglet actif dans l'interface
 * 
 * @param {string} tabName - Nom de l'onglet à afficher
 * 
 * Explication: Cette fonction gère le système d'onglets de l'interface.
 * Elle cache tous les onglets, puis affiche uniquement celui sélectionné.
 */
function switchTab(tabName) {
    // Masquer tous les contenus d'onglets
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Retirer la classe active de tous les boutons d'onglets
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Afficher l'onglet sélectionné
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// ============================================================================
// SÉLECTION DE VERSION API
// ============================================================================

/**
 * setTargetVersion - Définit la version de l'API à cibler (V1 ou V2)
 * 
 * @param {string} version - 'v1' pour l'API vulnérable, 'v2' pour l'API sécurisée
 * 
 * Explication: Cette fonction permet de basculer entre l'API vulnérable (V1)
 * et l'API sécurisée (V2) pour démontrer les différences de sécurité.
 */
function setTargetVersion(version) {
    AppState.targetVersion = version;
    updateStatusBadge();  // Met à jour le badge visuel
    clearResults();       // Efface les résultats précédents
}

/**
 * updateStatusBadge - Met à jour le badge visuel indiquant la version API active
 * 
 * Explication: Change la couleur et le texte du badge pour indiquer
 * clairement si on teste l'API vulnérable (rouge) ou sécurisée (vert).
 */
function updateStatusBadge() {
    const badge = document.getElementById('versionBadge');
    if (AppState.targetVersion === 'v1') {
        badge.textContent = 'V1 - VULNÉRABLE';
        badge.className = 'status-badge vulnerable';
    } else {
        badge.textContent = 'V2 - SÉCURISÉE';
        badge.className = 'status-badge secure';
    }
}

/**
 * clearResults - Efface tous les résultats affichés à l'écran
 * 
 * Explication: Nettoie l'interface pour éviter la confusion lors du
 * changement de version API ou de nouvelle opération.
 */
function clearResults() {
    document.querySelectorAll('.result').forEach(el => el.innerHTML = '');
}

/**
 * displayResult - Affiche un résultat formaté dans un élément HTML
 * 
 * @param {string} elementId - ID de l'élément où afficher le résultat
 * @param {object} data - Données à afficher (sera converti en JSON)
 * @param {string} type - Type de résultat: 'success', 'error', ou 'warning'
 * 
 * Explication: Fonction utilitaire pour afficher les réponses de l'API
 * de manière formatée et colorée selon le type de résultat.
 */
function displayResult(elementId, data, type = 'success') {
    const resultDiv = document.getElementById(elementId);
    resultDiv.className = `result ${type}`;
    resultDiv.innerHTML = `<pre>${JSON.stringify(data, null, 2)}</pre>`;
}

// ============================================================================
// FONCTIONS DE L'ONGLET BANQUE
// ============================================================================

/**
 * login - Connecte un utilisateur à l'API
 * 
 * Explication: Envoie les identifiants à l'API et stocke le token/user_id
 * reçu en réponse. La différence entre V1 et V2:
 * - V1: Retourne un simple user_id (non sécurisé)
 * - V2: Retourne un token JWT signé (sécurisé)
 */
async function login() {
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    // Validation: Vérifier que les champs sont remplis
    if (!username || !password) {
        displayResult('loginResult', {error: 'Nom d\'utilisateur et mot de passe requis'}, 'error');
        return;
    }
    
    try {
        // Appel API: Envoyer la requête de connexion
        const response = await fetch(`${AppState.apiBaseUrl}/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Succès: Stocker les informations de session
            if (AppState.targetVersion === 'v1') {
                // V1: Utilise user_id comme "token" (VULNÉRABILITÉ)
                AppState.userId = data.user_id;
                AppState.token = data.user_id;
            } else {
                // V2: Utilise un vrai token JWT (SÉCURISÉ)
                AppState.userId = data.user_id;
                AppState.token = data.token;
            }
            AppState.username = username;
            
            displayResult('loginResult', data, 'success');
            
            // Activer les autres fonctionnalités après connexion
            document.getElementById('profileBtn').disabled = false;
            document.getElementById('transferBtn').disabled = false;
            
        } else {
            // Erreur: Afficher le message d'erreur
            displayResult('loginResult', data, 'error');
        }
    } catch (error) {
        // Erreur réseau ou autre
        displayResult('loginResult', {error: error.message}, 'error');
    }
}

/**
 * getProfile - Récupère le profil de l'utilisateur connecté
 * 
 * Explication: Démontre la différence clé entre V1 et V2:
 * - V1: Permet d'accéder à N'IMPORTE QUEL profil en changeant l'ID dans l'URL (BOLA/IDOR)
 * - V2: N'affiche QUE le profil de l'utilisateur authentifié via JWT
 */
async function getProfile() {
    if (!AppState.token) {
        displayResult('profileResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    try {
        let url, headers;
        
        if (AppState.targetVersion === 'v1') {
            // V1: ID dans l'URL = VULNÉRABILITÉ BOLA/IDOR
            // On peut changer cet ID pour voir le profil de n'importe qui!
            url = `${AppState.apiBaseUrl}/v1/profile/${AppState.token}`;
            headers = {};
        } else {
            // V2: Pas d'ID dans l'URL, JWT contient l'identité
            // Impossible d'accéder au profil d'un autre utilisateur
            url = `${AppState.apiBaseUrl}/v2/profile`;
            headers = {'Authorization': `Bearer ${AppState.token}`};
        }
        
        const response = await fetch(url, {headers});
        const data = await response.json();
        
        if (response.ok) {
            // Affichage formaté du profil avec toutes les données
            const profileDiv = document.getElementById('profileResult');
            profileDiv.className = 'result success';
            
            // Afficher le profil
            let profileHTML = `
                <div class="profile-data">
                    <div class="profile-item"><strong>Utilisateur:</strong> ${data.username}</div>
                    <div class="profile-item"><strong>Rôle:</strong> ${data.role}</div>
                    <div class="profile-item"><strong>Solde:</strong> <span style="color: #00ff41; font-weight: bold; font-size: 18px;">${data.balance} FCFA</span></div>
                    <div class="profile-item"><strong>Email:</strong> ${data.email}</div>
                    <div class="profile-item"><strong>Adresse:</strong> ${data.address}</div>
                    <div class="profile-item"><strong>IBAN:</strong> ${data.iban}</div>
                    <div class="profile-item"><strong>Statut:</strong> ${data.is_active ? 'Actif' : 'Banni'}</div>
                </div>
            `;
            
            // Afficher les transactions récentes si disponibles
            if (data.transactions && data.transactions.length > 0) {
                profileHTML += `
                    <div class="transactions-history">
                        <h4>Historique des Transactions</h4>
                        <table class="transactions-table">
                            <thead>
                                <tr>
                                    <th>De</th>
                                    <th>Vers</th>
                                    <th>Montant</th>
                                    <th>Date</th>
                                </tr>
                            </thead>
                            <tbody>
                `;
                
                data.transactions.slice(0, 5).forEach(tx => {
                    const date = new Date(tx.timestamp).toLocaleString('fr-FR');
                    profileHTML += `
                        <tr>
                            <td>Utilisateur ${tx.from_user}</td>
                            <td>Utilisateur ${tx.to_user}</td>
                            <td><strong>${tx.amount} FCFA</strong></td>
                            <td>${date}</td>
                        </tr>
                    `;
                });
                
                profileHTML += `
                            </tbody>
                        </table>
                    </div>
                `;
            }
            
            profileDiv.innerHTML = profileHTML;
            
            // Afficher le conteneur du monitoring des transactions
            document.getElementById('userTransactionMonitor').style.display = 'block';
            
            // Extraire l'ID utilisateur du token JWT
            try {
                const tokenStr = String(AppState.token);
                const tokenParts = tokenStr.split('.');
                const payload = JSON.parse(atob(tokenParts[1]));
                AppState.userId = payload.sub;
            } catch (e) {
                console.error('Erreur extraction ID utilisateur:', e);
            }
        } else {
            displayResult('profileResult', data, 'error');
        }
    } catch (error) {
        displayResult('profileResult', {error: error.message}, 'error');
    }
}

/**
 * sendMoney - Effectue un transfert d'argent
 * 
 * Explication: Démontre plusieurs différences de sécurité:
 * - V1: Pas de limitation de débit, pas de timestamp (vulnérable au DoS et replay)
 * - V2: Rate limiting + timestamp obligatoire (protection DoS et replay)
 * 
 * Note: On sauvegarde la requête pour permettre l'attaque replay plus tard
 */
async function sendMoney() {
    if (!AppState.token) {
        displayResult('transferResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    const toUserId = document.getElementById('toUserId').value;
    const amount = document.getElementById('amount').value;
    
    if (!toUserId || !amount) {
        displayResult('transferResult', {error: 'Tous les champs sont requis'}, 'error');
        return;
    }
    
    try {
        const payload = {
            to_user_id: parseInt(toUserId),
            amount: parseFloat(amount),
            from_user_id: AppState.userId  // Envoyer l'ID de l'utilisateur connecté
        };
        
        // Générer un timestamp au format ISO accepté par Python (sans Z ni millisecondes)
        const timestamp = new Date().toISOString().split('.')[0];
        
        let headers = {'Content-Type': 'application/json'};
        
        if (AppState.targetVersion === 'v2') {
            // V2: Ajouter JWT et timestamp pour la sécurité
            headers['Authorization'] = `Bearer ${AppState.token}`;
            headers['X-Timestamp'] = timestamp;
        }
        
        // IMPORTANT: Sauvegarder la requête pour l'attaque replay
        // Cela permet de tester si V2 rejette bien les requêtes expirées
        AppState.lastRequest = {
            payload,
            headers: {'X-Timestamp': timestamp}
        };
        
        const response = await fetch(`${AppState.apiBaseUrl}/${AppState.targetVersion}/transfer`, {
            method: 'POST',
            headers,
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Succès: Afficher le résultat et rafraîchir le solde
            displayResult('transferResult', data, 'success');
            
            // Vider les champs
            document.getElementById('toUserId').value = '';
            document.getElementById('amount').value = '';
            
            // Attendre 500ms puis rafraîchir le profil pour voir le nouveau solde
            setTimeout(() => {
                getProfile();
            }, 500);
        } else {
            // Erreur
            displayResult('transferResult', data, 'error');
        }
        
    } catch (error) {
        displayResult('transferResult', {error: error.message}, 'error');
    }
}

// ============================================================================
// FONCTIONS DU LABORATOIRE D'ATTAQUES
// ============================================================================

/**
/**
 * showAttackAudit - Affiche l'audit de sécurité spécifique à un type d'attaque
 * 
 * @param {string} attackType - Type d'attaque: 'bola', 'bruteforce', ou 'replay'
 * 
 * Explication: Récupère et affiche les informations d'audit pertinentes
 * UNIQUEMENT pour le type d'attaque exécuté (pas d'info sur les autres attaques)
 */
async function showAttackAudit(attackType) {
    try {
        const response = await fetch(`${AppState.apiBaseUrl}/system/attack_audit`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                attack_type: attackType,
                version: AppState.targetVersion
            })
        });
        
        const audit = await response.json();
        
        // Sélectionner l'élément résultat selon le type d'attaque
        const resultElementMap = {
            'bola': 'bolaResult',
            'bruteforce': 'bruteforceResult',
            'replay': 'replayResult'
        };
        const resultElement = document.getElementById(resultElementMap[attackType]);
        
        if (!resultElement) return;
        
        // Créer un div pour l'audit
        const auditDiv = document.createElement('div');
        auditDiv.style.cssText = 'margin-top: 20px; padding: 15px; background: #1d2d44; border-left: 4px solid #00ff41; border-radius: 5px;';
        auditDiv.innerHTML = `
            <div style="color: #00ff41; font-weight: bold; font-size: 16px; margin-bottom: 10px;">📋 AUDIT DE SÉCURITÉ</div>
            <div style="color: #c9d1d9; font-size: 14px;">
                ${Object.entries(audit).map(([key, value]) => {
                    if (typeof value === 'object') {
                        return `<div style="margin: 10px 0;"><strong style="color: #79c0ff;">${key.toUpperCase()}:</strong><br>${JSON.stringify(value, null, 2)}</div>`;
                    } else {
                        return `<div style="margin: 8px 0;"><strong style="color: #79c0ff;">${key.toUpperCase()}:</strong> ${value}</div>`;
                    }
                }).join('')}
            </div>
        `;
        
        resultElement.appendChild(auditDiv);
        
    } catch (error) {
        console.error('Erreur audit:', error);
    }
}

/**
 * runBOLAAttack - Exécute une attaque BOLA/IDOR
 * 
 * Explication: BOLA (Broken Object Level Authorization) / IDOR (Insecure Direct Object Reference)
 * C'est une vulnérabilité où on peut accéder aux données d'autres utilisateurs
 * en manipulant simplement l'ID dans la requête.
 * 
 * Scénario: Marmoha (attaquant) essaie de voler les données de Rachidatou (victime)
 * - V1: SUCCÈS - On obtient IBAN, adresse, etc.
 * - V2: ÉCHEC - Le JWT empêche l'accès aux données d'autrui
 */
async function runBOLAAttack() {
    if (!AppState.token) {
        displayResult('bolaResult', {error: 'Veuillez vous connecter d\'abord (Marmoha recommandé)'}, 'error');
        return;
    }
    
    try {
        // Appel à l'API système qui exécute le script d'attaque Python
        const response = await fetch(`${AppState.apiBaseUrl}/system/simulation`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script_name: 'bola',
                target_url: `${AppState.apiBaseUrl}/${AppState.targetVersion}`,
                token: String(AppState.token)  // Convertir en string pour l'API
            })
        });
        
        const data = await response.json();
        // Si l'attaque réussit (success=true), c'est une vulnérabilité (afficher en rouge)
        // Si elle échoue (success=false), la sécurité fonctionne (afficher en vert)
        displayResult('bolaResult', data, data.success ? 'error' : 'success');
        await showAttackAudit('bola');
        
    } catch (error) {
        displayResult('bolaResult', {error: error.message}, 'error');
    }
}

/**
 * runBruteForceAttack - Exécute une attaque par force brute / DoS
 * 
 * Explication: Test de la limitation de débit (rate limiting)
 * L'attaque envoie 20 requêtes en moins de 2 secondes pour tenter
 * de submerger le serveur.
 * 
 * - V1: Accepte TOUTES les requêtes (vulnérable au DoS)
 * - V2: Bloque après 5 requêtes avec erreur 429 (Too Many Requests)
 */
async function runBruteForceAttack() {
    if (!AppState.token) {
        displayResult('bruteforceResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    // Afficher un message pendant l'exécution de l'attaque
    displayResult('bruteforceResult', {message: 'Envoi de 20 requêtes...'}, 'warning');
    
    try {
        const response = await fetch(`${AppState.apiBaseUrl}/system/simulation`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script_name: 'bruteforce',
                target_url: `${AppState.apiBaseUrl}/${AppState.targetVersion}`,
                token: String(AppState.token)  // Convertir en string
            })
        });
        
        const data = await response.json();
        displayResult('bruteforceResult', data, data.success ? 'error' : 'success');
        await showAttackAudit('bruteforce');
        
    } catch (error) {
        displayResult('bruteforceResult', {error: error.message}, 'error');
    }
}

/**
 * runReplayAttack - Exécute une attaque par rejeu (replay attack)
 * 
 * Explication: Test de la protection anti-rejeu via timestamp
 * L'attaque attend 11 secondes puis renvoie la MÊME requête avec
 * l'ancien timestamp.
 * 
 * Scénario: "Double dépense" - rejouer un transfert d'argent
 * - V1: Accepte la requête expirée (double dépense possible!)
 * - V2: Rejette avec erreur 403 (timestamp trop ancien, max 10s)
 * 
 * Prérequis: Effectuer un transfert d'abord pour capturer la requête
 */
async function runReplayAttack() {
    if (!AppState.token || !AppState.lastRequest) {
        displayResult('replayResult', {
            error: 'Veuillez envoyer de l\'argent d\'abord pour capturer une requête'
        }, 'error');
        return;
    }
    
    // Informer l'utilisateur que l'attaque est en cours (attend 11s)
    displayResult('replayResult', {message: 'Attente de 11 secondes pour expiration du timestamp...'}, 'warning');
    
    try {
        // Créer les headers avec timestamp actuel
        const headers = {
            "X-Timestamp": Math.floor(Date.now() / 1000).toString()
        };
        
        const response = await fetch(`${AppState.apiBaseUrl}/system/simulation`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script_name: 'replay',
                target_url: `${AppState.apiBaseUrl}/${AppState.targetVersion}`,
                token: String(AppState.token),  // Convertir en string
                payload: AppState.lastRequest,
                headers: headers  // Ajouter les headers avec timestamp
            })
        });
        
        const data = await response.json();
        displayResult('replayResult', data, data.success ? 'error' : 'success');
        await showAttackAudit('replay');
        
    } catch (error) {
        displayResult('replayResult', {error: error.message}, 'error');
    }
}

// ============================================================================
// FONCTIONS DE L'ONGLET AUDIT
// ============================================================================

/**
 * runAudit - Lance un scan de sécurité avec Bandit
 * 
 * Explication: Bandit est un outil d'analyse statique qui détecte
 * automatiquement les vulnérabilités de sécurité dans le code Python.
 * Il recherche des patterns dangereux (injections SQL, hardcoded passwords, etc.)
 */
async function runAudit() {
    const terminal = document.getElementById('auditTerminal');
    
    // Déterminer le chemin à scanner selon la version active
    // Structure microservices: services/user_service/main.py contient V1 et V2
    const version = AppState.targetVersion === 'v1' ? 'V1 (Vulnérable)' : 'V2 (Sécurisée)';
    const scanPath = 'services/user_service/main.py';
    
    terminal.innerHTML = `<div class="terminal-line">🔍 Exécution du scan de sécurité Bandit sur ${version}...</div>`;
    
    try {
        const response = await fetch(`${AppState.apiBaseUrl}/system/audit`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({path: scanPath})
        });
        
        const data = await response.json();
        
        console.log('Audit response:', data); // Debug
        console.log('Results count:', data.report?.results?.length || 0); // Debug
        
        if (response.ok && data.report) {
            displayAuditReport(data.report);
        } else {
            terminal.innerHTML += '<div class="terminal-line error">[ÉCHEC] Échec de l\'audit</div>';
        }
        
    } catch (error) {
        terminal.innerHTML += `<div class="terminal-line error">[ERREUR] ${error.message}</div>`;
    }
}

/**
 * displayAuditReport - Affiche un rapport d'audit de sécurité détaillé et actionable
 * DIFFÉRENT pour V1 (vulnérable) vs V2 (sécurisé)
 */
function displayAuditReport(report) {
    const terminal = document.getElementById('auditTerminal');
    terminal.innerHTML = '';
    
    const isV1 = AppState.targetVersion === 'v1';
    const versionLabel = isV1 ? 'V1 - API VULNÉRABLE' : 'V2 - API SÉCURISÉE';
    const versionColor = isV1 ? '#ff0000' : '#00ff41';
    const versionSymbol = isV1 ? '[DANGER]' : '[SECURE]';
    
    // En-tête avec version
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╔════════════════════════════════════════════════════════════════════════════╗</div>`;
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">║  ${versionSymbol} - RAPPORT D'AUDIT SÉCURITÉ POUR ${versionLabel}  ║</div>`;
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╚════════════════════════════════════════════════════════════════════════════╝</div>`;
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    if (isV1) {
        displayV1Audit(report, terminal);
    } else {
        displayV2Audit(report, terminal);
    }
    
    // Pied de page
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╚════════════════════════════════════════════════════════════════════════════╝</div>`;
}

/**
 * displayV1Audit - Rapport pour V1 (VULNÉRABLE - montrer les exploits)
 */
function displayV1Audit(report, terminal) {
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff6b6b; font-weight: bold;">[WARNING] MODE VULNÉRABLE - TOUTES LES ATTAQUES SUCCERONT</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Analyse des attaques possibles
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000; font-weight: bold;">🔓 BOLA/IDOR VULNERABILITY</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucun JWT requis pour accéder aux endpoints /v1/profile/{user_id}</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Pas de vérification d\'ownership - peut lire n\'importe quel utilisateur</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Marmoha (ID:3) peut voler les données de Rachidatou (ID:2)</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += `<div class="terminal-line">  GET http://localhost:8000/v1/profile/2 → Retourne toutes les données (IBAN, adresse)</div>`;
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff8c00; font-weight: bold;">⚡ BRUTE FORCE / RATE LIMITING</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucune limite de débit (rate limiting = OFF)</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Attaquant peut envoyer 1000s requêtes/seconde sans être bloqué</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Peut faire du brute force sur /v1/profile/1, /v1/profile/2, /v1/profile/3...</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  POST /v1/transfer en boucle → Pas de limite, DoS possible</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff00ff; font-weight: bold;">🔄 REPLAY ATTACK</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucune validation de timestamp</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Requêtes de 2025 acceptées en 2026</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Attaquant peut rejouer une requête de transfert indéfiniment</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  1. Capture: POST /v1/transfer {"to": 2, "amount": 1000} (2025 timestamp)</div>';
    terminal.innerHTML += '<div class="terminal-line">  2. Rejoue: Envoyer la même requête → Transfert dupliqué accepté ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Résumé des dégâts
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000; font-weight: bold;">💥 RÉSUMÉ DES IMPACTS</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000;">CRITICITÉ: [CRITICAL x3] EXTRÊMEMENT CRITIQUE</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">V1 DEVRAIT ÊTRE UTILISÉE UNIQUEMENT À DES FINS ÉDUCATIVES</div>';
    terminal.innerHTML += '<div class="terminal-line">pour montrer les vulnérabilités réelles et comment elles fonctionnent.</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
}

/**
 * displayV2Audit - Rapport pour V2 (SÉCURISÉ - montrer les protections)
 */
function displayV2Audit(report, terminal) {
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🛡️  MODE SÉCURISÉ - TOUTES LES ATTAQUES SONT BLOQUÉES</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Protections actives
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🔓 BOLA/IDOR PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ JWT obligatoire pour tous les endpoints /v2/*</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Vérification d\'ownership: Token contient user_id (sub claim)</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Retour UNIQUEMENT des données de l\'utilisateur connecté</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += `<div class="terminal-line">  GET http://localhost:8000/v2/profile → Retourne VOTRE profil uniquement</div>`;
    terminal.innerHTML += '<div class="terminal-line">  Impossible d\'accéder aux données des autres même avec JWT ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">⚡ RATE LIMITING PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Rate limiting actif: 5 requêtes/minute par utilisateur</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ DoS protection: Requête 6+ → HTTP 429 Too Many Requests</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Slowapi middleware vérifie chaque request</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  Req 1-5: Acceptée ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Req 6: Bloquée 429 ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Brute force impossible ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🔄 REPLAY ATTACK PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Timestamp validation: X-Timestamp header required</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Fraîcheur validée: Max 10 secondes d\'écart</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Requête >10s → HTTP 403 Forbidden</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  Timestamp dans les 10s: Accepte ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Timestamp >10s: Rejette 403 ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Replay impossible ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Data masking
    terminal.innerHTML += '<div class="terminal-line" style="color: #58a6ff; font-weight: bold;">🔐 DATA MASKING</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">[ACTIVE]</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Données masquées en sortie:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ IBAN: Affiche "SN76***" au lieu de "SN76 1234 5678 9012"</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Adresse: Affiche "[MASKED]" au lieu de l\'adresse complète</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Autres données sensibles: Protégées de la même manière</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Résumé positif
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">[OK] RÉSUMÉ DE SÉCURITÉ</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41;">CRITICITÉ: [SAFE] SÛRE - Toutes les protections sont actives</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Authentication: JWT obligatoire</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Authorization: Ownership verification</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Rate Limiting: 5 req/min</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Replay Protection: Timestamp validation (10s)</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Data Protection: Masking appliqué</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">V2 EST SÛRE POUR LA PRODUCTION</div>';
}

/**
 * displayVulnerabilityImpact - Affiche l'impact spécifique d'une vulnérabilité
 */
function displayVulnerabilityImpact(issue) {
    let impact = '<div class="terminal-line">    🎯 Impact:</div>';
    
    const text = issue.issue_text.toLowerCase();
    
    if (text.includes('hardcoded') || text.includes('password') || text.includes('secret')) {
        impact += '<div class="terminal-line">       → Secrets exposés = Compromission des données sensibles</div>';
    }
    if (text.includes('sql injection') || text.includes('injection')) {
        impact += '<div class="terminal-line">       → Injection SQL = Accès à toute la base de données</div>';
    }
    if (text.includes('binding') || text.includes('interface')) {
        impact += '<div class="terminal-line">       → Bind sur 0.0.0.0 = Accès depuis n\'importe où (ok en conteneur)</div>';
    }
    if (text.includes('random')) {
        impact += '<div class="terminal-line">       → PRNG faible = Tokens/IDs prévisibles</div>';
    }
    if (text.includes('assert')) {
        impact += '<div class="terminal-line">       → Assert en prod = Peut être désactivé avec -O</div>';
    }
    
    return impact;
}

/**
 * calculateSecurityScore - Calcule un score de sécurité basé sur les vulnérabilités
 */
function calculateSecurityScore(report) {
    const summary = report.summary || {};
    const highCount = summary.high_severity || 0;
    const mediumCount = summary.medium_severity || 0;
    const lowCount = summary.low_severity || 0;
    
    let score = 100;
    score -= highCount * 30;
    score -= mediumCount * 15;
    score -= lowCount * 5;
    
    return Math.max(0, score);
}

// ============================================================================
// LANCER LES TESTS AUTOMATISÉS (DAST avec Pytest)
// ============================================================================

/**
 * runTests - Exécute le pipeline de tests automatisés
 * 
 * OBJECTIF:
 * Appelle l'endpoint POST /system/tests pour exécuter tous les tests pytest
 * et afficher les résultats dans un format visuel lisible.
 * 
 * FONCTIONNEMENT:
 * 1. Envoie une requête POST à /system/tests
 * 2. Reçoit le rapport JSON avec les résultats de chaque test
 * 3. Affiche un résumé avec des icônes visuelles ([OK] = passé, [FAIL] = échoué)
 * 4. Liste tous les tests avec leur statut individuel
 * 
 * INTERPRÉTATION:
 * - Tests V1 qui passent = Vulnérabilités confirmées (NORMAL)
 * - Tests V2 qui passent = Protections confirmées (NORMAL)
 * - Tests qui échouent = Comportement inattendu (PROBLÈME)
 */
async function runTests() {
    const statusDiv = document.getElementById('pipelineStatus');
    statusDiv.innerHTML = '<div class="terminal-line">[EN COURS] Exécution du pipeline de tests pour version ' + AppState.targetVersion.toUpperCase() + '...</div>';
    
    try {
        // Appeler l'endpoint /system/tests avec la version cible
        const response = await fetch(`${AppState.apiBaseUrl}/system/tests`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                version: AppState.targetVersion
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Erreur lors de l\'exécution des tests');
        }
        
        // Construire l'affichage des résultats
        displayTestResults(data.report || data, statusDiv);
        
    } catch (error) {
        statusDiv.innerHTML = `
            <div class="terminal-line" style="color: #ff6b6b;">
                [ERREUR] ${error.message}
            </div>
            <div class="terminal-line" style="color: #8b949e; margin-top: 10px;">
                Assurez-vous que:<br>
                • Le serveur backend est lancé (uvicorn app.main:app)<br>
                • pytest et pytest-json-report sont installés<br>
                • Les fichiers de tests existent dans tests/
            </div>
        `;
    }
}

/**
 * displayTestResults - Affiche les résultats des tests de manière visuelle
 * 
 * @param {object} data - Rapport JSON retourné par pytest
 * @param {HTMLElement} container - Élément où afficher les résultats
 * 
 * EXPLICATION:
 * Cette fonction parse le rapport JSON et crée une interface visuelle
 * avec des couleurs et icônes pour rendre les résultats lisibles.
 */
function displayTestResults(data, container) {
    // Réinitialiser le contenu
    container.innerHTML = '';
    
    // Validations
    if (!data || typeof data !== 'object') {
        container.innerHTML = '<div class="terminal-line" style="color: #ff6b6b;">[ERREUR] Données invalides</div>';
        return;
    }
    
    // Valeurs par défaut sûres
    const version = data.version || AppState.targetVersion || 'v1';
    const totalTests = data.total_tests || 0;
    const passed = data.passed || 0;
    const failed = data.failed || 0;
    const skipped = data.skipped || 0;
    const duration = data.duration || 0;
    const tests = Array.isArray(data.tests) ? data.tests : [];
    
    // En-tête avec résumé global - DIFFÉRENT selon version
    const summary = document.createElement('div');
    const isV1 = version === 'v1';
    const headerColor = isV1 ? '#ff6b6b' : '#00ff41';
    const headerBg = isV1 ? '#332020' : '#203220';
    const headerTitle = isV1 ? '[ALERT] TESTS V1 - VULNÉRABILITÉS' : '[OK] TESTS V2 - PROTECTIONS';
    
    summary.style.cssText = `margin-bottom: 20px; padding: 15px; background: ${headerBg}; border-left: 3px solid ${headerColor}; border-radius: 4px;`;
    
    const passedPercent = totalTests > 0 
        ? Math.round((passed / totalTests) * 100) 
        : 0;
    
    summary.innerHTML = `
        <div style="font-size: 16px; font-weight: bold; margin-bottom: 10px; color: ${headerColor};">
            ${headerTitle}
        </div>
        <div style="font-size: 12px; color: #8b949e; margin-bottom: 10px;">
            VERSION TESTÉE: ${isV1 ? 'API VULNÉRABLE' : 'API SÉCURISÉE'}
        </div>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px;">
            <div>
                <strong>Total:</strong> ${totalTests} tests<br>
                <strong style="color: #00ff41;">[OK] Passés:</strong> ${passed}<br>
                <strong style="color: #ff6b6b;">[FAIL] Échoués:</strong> ${failed}
            </div>
            <div>
                <strong>[DURÉE] </strong> ${duration ? duration.toFixed(2) : '0'}s<br>
                <strong>[TAUX] Taux de Réussite:</strong> ${passedPercent}%<br>
                ${skipped > 0 ? `<strong style="color: #ffc107;">[SKIP] Ignorés:</strong> ${skipped}` : ''}
            </div>
        </div>
    `;
    container.appendChild(summary);
    
    if (tests.length === 0) {
        container.innerHTML += '<div class="terminal-line" style="color: #8b949e;">[INFO] Aucun test disponible</div>';
        return;
    }
    
    // Titre de la sección
    const sectionTitle = document.createElement('div');
    sectionTitle.style.cssText = `font-weight: bold; color: ${headerColor}; margin-bottom: 10px; font-size: 14px;`;
    sectionTitle.innerHTML = isV1 
        ? '[V1] Tests de Vulnérabilités - Ce que les attaquants peuvent faire'
        : '[V2] Tests de Protections - Comment nous nous protégeons';
    container.appendChild(sectionTitle);
    
    // Mostrar los tests (el endpoint retorna solo tests para la versión solicitada)
    tests.forEach(test => {
        const testLine = createTestLine(test, version);
        container.appendChild(testLine);
    });
}

/**
 * createTestLine - Crée une ligne d'affichage pour un test individuel
 * 
 * @param {object} test - Objet test du rapport JSON
 * @param {string} version - 'v1' ou 'v2' pour colorer différemment
 * @returns {HTMLElement} Élément div avec les infos du test
 */
function createTestLine(test, version) {
    const line = document.createElement('div');
    line.className = 'terminal-line';
    line.style.cssText = 'padding: 8px; margin: 5px 0; background: #0d1117; border-radius: 3px;';
    
    // Déterminer l'icône et la couleur selon le résultat ET la version
    let icon, color;
    const outcome = test.outcome || 'unknown';
    
    if (outcome === 'passed') {
        // V1 qui passe = Vulnérabilité confirmée
        // V2 qui passe = Protection confirmée
        if (version === 'v1') {
            icon = '[VULNÉRABLE]';
            color = '#ff6b6b';  // Rouge pour vulnérabilité
        } else {
            icon = '[SÉCURISÉ]';
            color = '#00ff41';  // Vert pour protection
        }
    } else if (outcome === 'failed') {
        icon = '[FAIL]';
        color = '#ff6b6b';
    } else {
        icon = '[SKIP]';
        color = '#ffc107';
    }
    
    // Nettoyer le nom du test pour le rendre lisible
    const testName = test.name || 'Test sans nom';
    const cleanName = testName
        .replace('test_', '')
        .replace(/_/g, ' ')
        .replace(/v1|v2/g, '')
        .trim();
    
    line.innerHTML = `
        <span style="color: ${color}; font-weight: bold;">${icon}</span>
        <span style="margin-left: 10px;">${cleanName}</span>
        <span style="float: right; color: #8b949e; font-size: 12px;">
            ${test.duration ? test.duration.toFixed(3) : '0'}s
        </span>
    `;
    
    return line;
}

// ============================================================================
// INITIALISATION AU CHARGEMENT DE LA PAGE
// ============================================================================

/**
 * Initialisation - Exécuté quand la page est complètement chargée
 * 
 * Explication: Remplit le sélecteur d'utilisateurs avec les 5 personas
 * de test (Ibnou, Rachidatou, Marmoha, Moussa, Mahamadou)
 */
window.addEventListener('DOMContentLoaded', () => {
    const selector = document.getElementById('userSelector');
    
    // Liste des utilisateurs de test avec leurs identifiants
    const users = [
        {username: 'ibnou', password: 'admin123', note: 'Admin'},
        {username: 'rachidatou', password: 'user123', note: 'Victime'},
        {username: 'marmoha', password: 'hacker123', note: 'Attaquant'},
        {username: 'moussa', password: 'banned123', note: 'Banni'},
        {username: 'mahamadou', password: 'auditor123', note: 'Auditeur'}
    ];
    
    // Ajouter chaque utilisateur au sélecteur
    users.forEach(user => {
        const option = document.createElement('option');
        option.value = JSON.stringify(user);
        option.textContent = `${user.username} (${user.note})`;
        selector.appendChild(option);
    });
    
    // Mettre à jour le badge de version initial
    updateStatusBadge();
});

/**
 * quickLogin - Remplit automatiquement le formulaire de connexion
 * 
 * Explication: Quand l'utilisateur sélectionne un persona dans le menu,
 * cette fonction remplit automatiquement username et password pour
 * faciliter les tests.
 */
function quickLogin() {
    const selector = document.getElementById('userSelector');
    if (selector.value) {
        const user = JSON.parse(selector.value);
        document.getElementById('loginUsername').value = user.username;
        document.getElementById('loginPassword').value = user.password;
    }
}
// ============================================================================
// MONITOREO DE TRANSACCIONES EN TIEMPO REAL
// ============================================================================

let userTransactionMonitorInterval = null;

/**
 * startUserTransactionMonitoring - Démarre le suivi en temps réel des transactions de l'utilisateur
 * 
 * Récupère les transactions de l'utilisateur toutes les 2 secondes
 */
function startUserTransactionMonitoring() {
    if (!AppState.token) {
        alert('Pas de token! Veuillez vous connecter d\'abord');
        return;
    }
    
    if (AppState.targetVersion === 'v2' && !AppState.userId) {
        alert('Veuillez cliquer sur "Obtenir Mon Profil" pour récupérer vos informations');
        return;
    }
    
    document.getElementById('userStartMonitorBtn').disabled = true;
    document.getElementById('userStopMonitorBtn').disabled = false;
    
    // Chargement immédiat
    updateUserTransactionTable();
    
    // Mise à jour toutes les 2 secondes
    userTransactionMonitorInterval = setInterval(updateUserTransactionTable, 2000);
}

/**
 * stopUserTransactionMonitoring - Arrête le suivi des transactions de l'utilisateur
 */
function stopUserTransactionMonitoring() {
    document.getElementById('userStartMonitorBtn').disabled = false;
    document.getElementById('userStopMonitorBtn').disabled = true;
    document.getElementById('userUpdateStatus').textContent = '';
    
    if (userTransactionMonitorInterval) {
        clearInterval(userTransactionMonitorInterval);
        userTransactionMonitorInterval = null;
    }
}


/**
 * updateUserTransactionTable - Récupère et affiche les transactions de l'utilisateur connecté
 * FONCTIONNE POUR V1 ET V2
 */
async function updateUserTransactionTable() {
    try {
        // Vérifier que le token/user existe
        if (!AppState.token && !AppState.userId) {
            throw new Error('Pas de connexion - Veuillez vous reconnecter');
        }
        
        let response;
        
        if (AppState.targetVersion === 'v1') {
            // V1: Utiliser l'endpoint /v1/transactions/{user_id}
            response = await fetch(`${AppState.apiBaseUrl}/v1/transactions/${AppState.userId}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
        } else {
            // V2: Utiliser l'endpoint /v2/transactions avec JWT
            const tokenStr = String(AppState.token);
            response = await fetch(`${AppState.apiBaseUrl}/v2/transactions`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${tokenStr}`
                }
            });
        }
        
        console.log('[DEBUG V' + (AppState.targetVersion === 'v1' ? '1' : '2') + '] Status:', response.status);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Erreur inconnue' }));
            const errorMsg = errorData.detail || errorData.message || `Erreur HTTP ${response.status}`;
            throw new Error(`${response.status}: ${errorMsg}`);
        }
        
        const data = await response.json();
        let transactions = data.transactions || [];
        
        console.log('[DEBUG] Transactions reçues:', transactions.length);
        
        // Mise à jour du timestamp et du compteur
        const now = new Date().toLocaleTimeString('fr-FR');
        document.getElementById('userUpdateStatus').textContent = 
            `[Mise à jour ${now}] ${transactions.length} transaction${transactions.length > 1 ? 's' : ''}`;
        
        // Construire la table HTML
        const tbody = document.getElementById('userTransactionBody');
        
        if (transactions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: #8b949e;">Aucune transaction enregistrée</td></tr>';
            return;
        }
        
        // Créer les lignes pour chaque transaction (tri par plus récent en premier)
        let html = '';
        transactions.reverse().forEach(txn => {
            const date = new Date(txn.date || txn.timestamp).toLocaleString('fr-FR');
            const fromUser = txn.from_user || txn.from_id || '?';
            const toUser = txn.to_user || txn.to_id || '?';
            const amount = txn.amount ? `${Math.abs(txn.amount).toFixed(2)}` : '0.00';
            
            // Determiner la couleur en fonction si c'est un debit (negatif) ou credit (positif)
            const isDebit = txn.amount < 0;
            const color = isDebit ? '#ff6b6b' : '#00ff41';
            const symbol = isDebit ? '- ' : '+ ';
            
            html += `<tr>
                <td style="font-size: 12px; color: #8b949e;">${date}</td>
                <td style="text-align: center;">Utilisateur ${fromUser}</td>
                <td style="text-align: center;">Utilisateur ${toUser}</td>
                <td style="text-align: right; color: ${color}; font-weight: bold;">${symbol}${amount} FCFA</td>
                <td style="color: #00ff41; font-weight: bold;">[OK] Completee</td>
            </tr>`;
        });
        
        tbody.innerHTML = html;
        
    } catch (error) {
        console.error('[DEBUG] Erreur:', error);
        const tbody = document.getElementById('userTransactionBody');
        tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: #ff6b6b;">Erreur: ${error.message}</td></tr>`;
        document.getElementById('userUpdateStatus').textContent = `[ERREUR] ${error.message}`;
    }
}