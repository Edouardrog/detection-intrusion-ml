# Détection d'intrusion réseau par Machine Learning

Projet de TP réalisé par **Edouard DIOKH** — Licence 3 Réseaux et Systèmes Informatiques (LRSI 3-1), UCAO.

Ce projet met en œuvre une chaîne complète de détection d'intrusion réseau (NIDS) : capture du trafic avec **tshark**, étiquetage des paquets, entraînement et comparaison de **quatre modèles** (SVM, Random Forest, KNN, Decision Tree), puis déploiement du modèle retenu sous forme d'**API Flask**.

## Environnement de test (3 machines virtuelles)

| Machine | Rôle | Adresse IP |
|---|---|---|
| Ubuntu Server | Serveur web cible (nginx), point de capture | 192.168.38.145 |
| Ubuntu (bureau) | Client légitime, génère le trafic normal | 192.168.38.128 |
| Kali Linux | Attaquant, génère scans et flood | 192.168.38.141 |

Réseau : `192.168.38.0/24`. Les adresses IP sont à adapter dans `etiquetage.py` si votre réseau est différent.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `etiquetage.py` | Étiquette le trafic (1 = attaque, 0 = normal) et équilibre les classes |
| `entrainement.py` | Entraîne et compare les 4 modèles, sauvegarde le meilleur |
| `app.py` | API Flask de prédiction (`POST /predict`) |
| `requirements.txt` | Dépendances Python |
| `model.pkl`, `scaler.pkl` | Modèle et normaliseur générés par `entrainement.py` |

## Installation

```bash
git clone https://github.com/<votre-compte>/detection-intrusion-ml.git
cd detection-intrusion-ml
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Étapes d'utilisation

### 1. Capturer le trafic (sur le serveur)

```bash
sudo tshark -i ens33 -w capture.pcapng
```

Pendant la capture : générer du trafic normal depuis le client (requêtes `curl`) et du trafic d'attaque depuis Kali (`nmap -sS`, `hping3 -S --faster`).

### 2. Exporter la capture en CSV

```bash
tshark -r capture.pcapng -T fields -E header=y -E separator=, \
  -e frame.time_relative -e ip.src -e ip.dst -e ip.proto \
  -e tcp.srcport -e tcp.dstport -e frame.len -e tcp.flags \
  > donnees.csv
```

### 3. Étiqueter et équilibrer les données

```bash
python etiquetage.py
```

Produit `donnees_equilibrees.csv` (et `.xlsx`).

### 4. Entraîner et comparer les modèles

```bash
python entrainement.py
```

Affiche pour chaque modèle le rapport de classification et la matrice de confusion, puis génère `model.pkl` et `scaler.pkl`.

### 5. Lancer l'API

```bash
python app.py
```

L'API écoute sur le port 5000.

## Utilisation de l'API

**Requête** `POST /predict`

```json
{
  "ip_proto": 6,
  "tcp_srcport": 54321,
  "tcp_dstport": 80,
  "frame_len": 60
}
```

**Test avec curl (Linux / macOS / Git Bash)**

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"ip_proto": 6, "tcp_srcport": 54321, "tcp_dstport": 80, "frame_len": 60}'
```

**Test avec PowerShell (Windows)**

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5000/predict -Method Post `
  -ContentType "application/json" `
  -Body '{"ip_proto": 6, "tcp_srcport": 54321, "tcp_dstport": 80, "frame_len": 60}'
```

**Réponse**

```json
{ "prediction": 0, "label": "Normal" }
```

`prediction` vaut `0` (trafic normal) ou `1` (attaque).

## Variables utilisées

`ip.proto`, `tcp.srcport`, `tcp.dstport`, `frame.len`

## Limites

- Jeu de caractéristiques volontairement simple (4 variables) ;
- étiquetage par adresse IP, valable uniquement en laboratoire contrôlé ;
- seulement deux types d'attaques simulées (scan de ports, flood SYN) ;
- chaque paquet est classé isolément, sans contexte de connexion.

## Avertissement

Les outils d'attaque (nmap, hping3) ont été utilisés **uniquement dans un environnement virtuel isolé**, à des fins pédagogiques.
