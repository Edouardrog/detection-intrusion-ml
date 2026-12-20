"""
etiquetage.py
-------------
Charge la capture exportée par tshark (donnees.csv), étiquette chaque paquet
selon l'adresse IP impliquée, équilibre les classes puis exporte le résultat.

  1 = attaque (la machine Kali est source ou destination)
  0 = normal  (le client légitime est source ou destination)

Usage :
    python etiquetage.py
"""

import pandas as pd
from sklearn.utils import resample

# ----------------------------------------------------------------------------
# À ADAPTER à votre réseau de test
# ----------------------------------------------------------------------------
KALI_IP = "192.168.38.141"      # machine attaquante (Kali Linux)
CLIENT_IP = "192.168.38.128"    # client légitime (Ubuntu bureau)

FICHIER_ENTREE = "donnees.csv"
FICHIER_SORTIE_CSV = "donnees_equilibrees.csv"
FICHIER_SORTIE_XLSX = "donnees_equilibrees.xlsx"


def etiqueter(ligne):
    """Retourne 1 (attaque), 0 (normal) ou None (ni l'un ni l'autre)."""
    if ligne["ip.src"] == KALI_IP or ligne["ip.dst"] == KALI_IP:
        return 1
    if ligne["ip.src"] == CLIENT_IP or ligne["ip.dst"] == CLIENT_IP:
        return 0
    return None


def main():
    # on_bad_lines="skip" : ignore les lignes dont le nombre de champs est incohérent
    df = pd.read_csv(FICHIER_ENTREE, on_bad_lines="skip")
    print(f"Lignes lues : {len(df)}")

    df["label"] = df.apply(etiqueter, axis=1)
    df = df.dropna(subset=["label"]).copy()
    df["label"] = df["label"].astype(int)

    # Les paquets non-TCP (ICMP, etc.) n'ont pas de port : on met 0
    for colonne in ["tcp.srcport", "tcp.dstport", "ip.proto", "frame.len"]:
        df[colonne] = pd.to_numeric(df[colonne], errors="coerce").fillna(0)

    print("\nRépartition avant équilibrage :")
    print(df["label"].value_counts())

    # Sous-échantillonnage de la classe majoritaire
    normal = df[df["label"] == 0]
    attaque = df[df["label"] == 1]
    n = min(len(normal), len(attaque))

    normal_eq = resample(normal, replace=False, n_samples=n, random_state=42)
    attaque_eq = resample(attaque, replace=False, n_samples=n, random_state=42)

    equilibre = pd.concat([normal_eq, attaque_eq]).sample(frac=1, random_state=42)

    print("\nRépartition après équilibrage :")
    print(equilibre["label"].value_counts())

    equilibre.to_csv(FICHIER_SORTIE_CSV, index=False)
    try:
        equilibre.to_excel(FICHIER_SORTIE_XLSX, index=False)
    except ImportError:
        print("openpyxl absent : export Excel ignoré (le CSV est disponible).")

    print(f"\nFichier créé : {FICHIER_SORTIE_CSV}")


if __name__ == "__main__":
    main()
