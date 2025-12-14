#!/usr/bin/env python3
"""
Point d'entrée principal du projet.
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pipeline import SalesPipeline


def main():
    """Fonction principale."""
    
    # Créer le parser d'arguments
    parser = argparse.ArgumentParser(
        description="🚀 Pipeline de traitement des ventes"
    )
    
    parser.add_argument(
        "--input", "-i",
        type=str,
        default="data/sample_orders.csv",
        help="Fichier CSV d'entrée"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="output/rapport_ventes.json",
        help="Fichier JSON de sortie"
    )
    
    args = parser.parse_args()
    
    try:
        pipeline = SalesPipeline()
        metriques = pipeline.executer(args.input, args.output)
        return 0
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())