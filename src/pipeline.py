import pandas as pd
import json
import os

from datetime import datetime
from typing import Dict, Any, Optional


class SalesPipeline:
    def __init__(self):
        """Initialise le pipeline."""
        self.data: Optional[pd.DataFrame] = None
        self.doublons_supprimes: int = 0
        self.lignes_invalides_supprimees: int = 0

    def charger_donnees(self, chemin_fichier: str) -> pd.DataFrame:
        """Charge un fichier CSV en DataFrame pandas."""
        if not os.path.exists(chemin_fichier):
            raise FileNotFoundError(
                f"ERREUR: Le fichier '{chemin_fichier}' n'existe pas!"
            )

        self.data = pd.read_csv(chemin_fichier)

        if self.data.empty:
            raise ValueError("ERREUR: Le fichier CSV est vide!")

        colonnes_requises = [
            'order_id', 'customer_id', 'product_id',
            'quantity', 'unit_price', 'order_date'
        ]

        colonnes_manquantes = [
            col for col in colonnes_requises
            if col not in self.data.columns
        ]

        if colonnes_manquantes:
            raise ValueError(
                f"ERREUR: Colonnes manquantes: {colonnes_manquantes}"
            )

        print(f"Donnees chargees: {len(self.data)} lignes")
        return self.data

    def nettoyer_donnees(self) -> pd.DataFrame:
        """Nettoie les donnees (doublons + valeurs manquantes)."""
        if self.data is None:
            raise ValueError("Aucune donnee chargee!")

        lignes_initiales = len(self.data)

        self.data = self.data.drop_duplicates(
            subset=['order_id'],
            keep='first'
        )

        lignes_apres_doublons = len(self.data)
        self.doublons_supprimes = lignes_initiales - lignes_apres_doublons
        print(f"Doublons supprimes: {self.doublons_supprimes}")

        colonnes_critiques = ['customer_id', 'quantity', 'unit_price']
        self.data = self.data.dropna(subset=colonnes_critiques)

        lignes_finales = len(self.data)
        self.lignes_invalides_supprimees = lignes_apres_doublons - lignes_finales
        print(f"Lignes invalides supprimees: {self.lignes_invalides_supprimees}")
        print(f"Donnees nettoyees: {lignes_finales} lignes valides")

        return self.data

    def calculer_metriques(self) -> Dict[str, Any]:
        """Calcule les metriques business."""
        if self.data is None or self.data.empty:
            raise ValueError("Aucune donnee a analyser!")

        self.data['montant'] = self.data['quantity'] * self.data['unit_price']

        ca_total = self.data['montant'].sum()
        nb_commandes = self.data['order_id'].nunique()
        panier_moyen = ca_total / nb_commandes if nb_commandes > 0 else 0
        nb_clients_uniques = self.data['customer_id'].nunique()
        ca_par_client = ca_total / nb_clients_uniques if nb_clients_uniques > 0 else 0

        metriques = {
            "metadata": {
                "date_rapport": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "lignes_analysees": len(self.data),
                "doublons_supprimes": self.doublons_supprimes,
                "lignes_invalides_supprimees": self.lignes_invalides_supprimees
            },
            "kpis": {
                "ca_total": round(ca_total, 2),
                "panier_moyen": round(panier_moyen, 2),
                "nb_commandes": nb_commandes,
                "nb_clients_uniques": nb_clients_uniques,
                "ca_moyen_par_client": round(ca_par_client, 2)
            },
            "details": {
                "commande_min": round(self.data['montant'].min(), 2),
                "commande_max": round(self.data['montant'].max(), 2),
                "quantite_totale_vendue": int(self.data['quantity'].sum())
            }
        }

        print(f"\nMETRIQUES CALCULEES:")
        print(f"   CA Total: {metriques['kpis']['ca_total']} EUR")
        print(f"   Panier Moyen: {metriques['kpis']['panier_moyen']} EUR")
        print(f"   Nb Commandes: {metriques['kpis']['nb_commandes']}")
        print(f"   Clients Uniques: {metriques['kpis']['nb_clients_uniques']}")

        return metriques

    def sauvegarder_resultats(self, metriques: Dict[str, Any], chemin_sortie: str) -> str:
        """Sauvegarde les metriques en JSON."""
        dossier_sortie = os.path.dirname(chemin_sortie)
        if dossier_sortie and not os.path.exists(dossier_sortie):
            os.makedirs(dossier_sortie)

        with open(chemin_sortie, 'w', encoding='utf-8') as fichier:
            json.dump(metriques, fichier, indent=2, ensure_ascii=False)

        print(f"\nResultats sauvegardes dans: {chemin_sortie}")
        return chemin_sortie

    def executer(self, chemin_entree: str, chemin_sortie: str) -> Dict[str, Any]:
        """Execute le pipeline complet."""
        print("=" * 60)
        print("DEMARRAGE DU PIPELINE DE VENTES")
        print("=" * 60)

        print("\nETAPE 1: Chargement des donnees...")
        self.charger_donnees(chemin_entree)

        print("\nETAPE 2: Nettoyage des donnees...")
        self.nettoyer_donnees()

        print("\nETAPE 3: Calcul des metriques...")
        metriques = self.calculer_metriques()

        print("\nETAPE 4: Sauvegarde des resultats...")
        self.sauvegarder_resultats(metriques, chemin_sortie)

        print("\n" + "=" * 60)
        print("PIPELINE TERMINE AVEC SUCCES!")
        print("=" * 60)

        return metriques


if __name__ == "__main__":
    pipeline = SalesPipeline()
    pipeline.executer(
        chemin_entree="data/sample_orders.csv",
        chemin_sortie="output/rapport_ventes.json"
    )