"""
app.py
------
API Flask exposant le modèle de détection d'intrusion.

Lancement :
    python app.py

Point d'entrée :
    POST /predict  avec un JSON contenant ip_proto, tcp_srcport,
    tcp_dstport et frame_len.
"""

import joblib
import numpy as np
from flask import Flask, jsonify, request

app = Flask(__name__)

# Chargés une seule fois au démarrage
model = joblib.load("model.pkl")
scaler = joblib.load("scaler.pkl")

CHAMPS = ["ip_proto", "tcp_srcport", "tcp_dstport", "frame_len"]


@app.route("/", methods=["GET"])
def accueil():
    return jsonify({
        "service": "Détection d'intrusion réseau par Machine Learning",
        "endpoint": "POST /predict",
        "champs_attendus": CHAMPS,
    })


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"erreur": "Corps JSON attendu"}), 400

    manquants = [c for c in CHAMPS if c not in data]
    if manquants:
        return jsonify({"erreur": f"Champs manquants : {manquants}"}), 400

    try:
        features = np.array([[float(data[c]) for c in CHAMPS]])
    except (TypeError, ValueError):
        return jsonify({"erreur": "Les valeurs doivent être numériques"}), 400

    features_scaled = scaler.transform(features)
    prediction = int(model.predict(features_scaled)[0])
    label = "Attaque" if prediction == 1 else "Normal"

    return jsonify({"prediction": prediction, "label": label})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
