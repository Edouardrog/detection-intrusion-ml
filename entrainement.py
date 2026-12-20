"""
entrainement.py
---------------
Entraîne et compare quatre modèles de classification (SVM, Random Forest,
KNN, Decision Tree) sur le jeu de données équilibré, affiche les métriques
et sauvegarde le meilleur modèle (model.pkl) et le normaliseur (scaler.pkl).

Usage :
    python entrainement.py
"""

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

FICHIER_DONNEES = "donnees_equilibrees.csv"
VARIABLES = ["ip.proto", "tcp.srcport", "tcp.dstport", "frame.len"]


def main():
    df = pd.read_csv(FICHIER_DONNEES)
    X = df[VARIABLES]
    y = df["label"]

    # 80 % entraînement / 20 % test, classes réparties de façon identique
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Entraînement : {len(X_train)} paquets | Test : {len(X_test)} paquets")

    # Normalisation (indispensable pour SVM et KNN)
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train.values)
    X_test_s = scaler.transform(X_test.values)

    modeles = {
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
        "SVM": SVC(kernel="rbf", random_state=42),
        "KNN": KNeighborsClassifier(n_neighbors=5),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
    }

    meilleur_nom, meilleur_modele, meilleur_f1 = None, None, -1.0

    for nom, modele in modeles.items():
        print("\n" + "=" * 60)
        print(f"Modèle : {nom}")
        print("=" * 60)
        modele.fit(X_train_s, y_train)
        y_pred = modele.predict(X_test_s)

        print(classification_report(y_test, y_pred, target_names=["Normal", "Attaque"]))
        print("Matrice de confusion [[VN FP] [FN VP]] :")
        print(confusion_matrix(y_test, y_pred))

        f1 = f1_score(y_test, y_pred)
        # ">" strict : à égalité, le premier modèle de la liste est conservé
        if f1 > meilleur_f1:
            meilleur_nom, meilleur_modele, meilleur_f1 = nom, modele, f1

    print("\n" + "=" * 60)
    print(f"Modèle retenu : {meilleur_nom} (F1 classe attaque = {meilleur_f1:.4f})")

    joblib.dump(meilleur_modele, "model.pkl")
    joblib.dump(scaler, "scaler.pkl")
    print("Fichiers sauvegardés : model.pkl, scaler.pkl")


if __name__ == "__main__":
    main()
