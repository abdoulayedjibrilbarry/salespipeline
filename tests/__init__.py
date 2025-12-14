"""
Tests unitaires pour le pipeline.
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline import SalesPipeline


# ==========================================
# FIXTURES (Préparation des tests)
# ==========================================

@pytest.fixture
def pipeline():
    """Crée une instance fraîche du pipeline."""
    return SalesPipeline()


@pytest.fixture
def donnees_valides_csv(tmp_path):
    """Crée un fichier CSV de test valide."""
    contenu = """order_id,customer_id,product_id,quantity,unit_price,order_date
1001,C001,P001,2,10.00,2024-01-15
1002,C002,P002,1,20.00,2024-01-15
1003,C001,P003,3,15.00,2024-01-15
1004,C003,P001,1,10.00,2024-01-15
1005,C002,P002,2,20.00,2024-01-15"""
    
    fichier = tmp_path / "orders.csv"
    fichier.write_text(contenu)
    return str(fichier)


# ==========================================
# TESTS
# ==========================================

class TestChargement:
    """Tests pour charger_donnees()."""
    
    def test_chargement_reussi(self, pipeline, donnees_valides_csv):
        """Vérifie que le chargement fonctionne."""
        resultat = pipeline.charger_donnees(donnees_valides_csv)
        
        assert resultat is not None
        assert len(resultat) == 5
    
    def test_fichier_inexistant(self, pipeline):
        """Vérifie l'erreur si le fichier n'existe pas."""
        with pytest.raises(FileNotFoundError):
            pipeline.charger_donnees("inexistant.csv")


class TestCalculs:
    """Tests pour les calculs."""
    
    def test_ca_total(self, pipeline, donnees_valides_csv):
        """Vérifie le calcul du CA total."""
        # CA attendu : 2×10 + 1×20 + 3×15 + 1×10 + 2×20 = 135
        pipeline.charger_donnees(donnees_valides_csv)
        pipeline.nettoyer_donnees()
        metriques = pipeline.calculer_metriques()
        
        assert metriques['kpis']['ca_total'] == 135.00


class TestIntegration:
    """Test du pipeline complet."""
    
    def test_pipeline_complet(self, pipeline, donnees_valides_csv, tmp_path):
        """Vérifie que tout le pipeline fonctionne."""
        sortie = str(tmp_path / "rapport.json")
        
        metriques = pipeline.executer(donnees_valides_csv, sortie)
        
        assert metriques is not None
        assert os.path.exists(sortie)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])