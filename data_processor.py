"""
Module de traitement et conversion des données DAQ.
Gère les conversions spécifiques pour chaque type de capteur.
"""

import numpy as np
import pandas as pd
from datetime import datetime


class DataProcessor:
    """
    Classe pour le traitement et la conversion des données d'acquisition.
    """

    def __init__(self):
        """Initialise le processeur de données."""
        # Configuration des canaux PT100 (Slot 1 - Module NI 9216)
        self.pt100_channels = [f"cDAQ9174Mod1/ai{i}" for i in range(4)]
        self.pt100_labels = [f"PT100_{i+1}" for i in range(4)]

        # Configuration des canaux de pression (Slot 2 - Module NI 9208)
        self.pressure_channels = [f"cDAQ9174Mod2/ai{i}" for i in range(6)]
        self.pressure_labels = [f"P_{i+1}" for i in range(6)]

        # Configuration des canaux thermocouples (Slot 3 - Module NI 9214)
        self.thermocouple_channels = [f"cDAQ9174Mod3/ai{i}" for i in range(16)]
        self.thermocouple_labels = [f"Th_{i+1}" for i in range(16)]

        # Stockage des données acquises
        self.data_buffer = []

    def convert_pressure(self, current_ma):
        """
        Convertit le signal de courant (4-20 mA) en pression (bar).

        Formule : P_bar = 625 × I_mA - 2.5

        Args:
            current_ma (float ou array): Courant en mA

        Returns:
            float ou array: Pression en bar
        """
        return 625.0 * current_ma - 2.5

    def process_data(self, pt100_data, pressure_data, thermocouple_data):
        """
        Traite les données brutes de tous les modules.

        Args:
            pt100_data (list): Données des 4 PT100 en °C
            pressure_data (list): Données des 6 capteurs de pression en mA
            thermocouple_data (list): Données des 16 thermocouples en °C

        Returns:
            dict: Dictionnaire avec les données traitées et formatées
        """
        # Conversion des pressions (4-20 mA → bar)
        pressure_bar = [self.convert_pressure(p) for p in pressure_data]

        # Création du dictionnaire de données
        processed_data = {
            'timestamp': datetime.now(),
            'pt100': pt100_data,
            'pressure': pressure_bar,
            'thermocouple': thermocouple_data
        }

        # Ajout au buffer pour sauvegarde ultérieure
        self.data_buffer.append(processed_data.copy())

        return processed_data

    def format_for_display(self, processed_data):
        """
        Formate les données pour l'affichage dans l'interface.

        Args:
            processed_data (dict): Données traitées

        Returns:
            dict: Données formatées pour l'affichage
        """
        display_data = {
            'pt100': [f"{temp:.1f} °C" for temp in processed_data['pt100']],
            'pressure': [f"{pres:.2f} bar" for pres in processed_data['pressure']],
            'thermocouple': [f"{temp:.1f} °C" for temp in processed_data['thermocouple']]
        }
        return display_data

    def save_to_csv(self, filename):
        """
        Sauvegarde les données acquises dans un fichier CSV.

        Args:
            filename (str): Chemin du fichier CSV

        Returns:
            bool: True si succès, False sinon
        """
        try:
            if not self.data_buffer:
                return False

            # Préparation des données pour le DataFrame
            rows = []
            for data in self.data_buffer:
                row = {'Timestamp': data['timestamp']}

                # Ajout des PT100
                for i, label in enumerate(self.pt100_labels):
                    row[f"{label} (°C)"] = data['pt100'][i]

                # Ajout des pressions
                for i, label in enumerate(self.pressure_labels):
                    row[f"{label} (bar)"] = data['pressure'][i]

                # Ajout des thermocouples
                for i, label in enumerate(self.thermocouple_labels):
                    row[f"{label} (°C)"] = data['thermocouple'][i]

                rows.append(row)

            # Création du DataFrame et sauvegarde
            df = pd.DataFrame(rows)
            df.to_csv(filename, index=False)
            return True

        except Exception as e:
            print(f"Erreur lors de la sauvegarde CSV : {e}")
            return False

    def clear_buffer(self):
        """Vide le buffer de données."""
        self.data_buffer = []

    def get_buffer_size(self):
        """
        Retourne le nombre d'échantillons dans le buffer.

        Returns:
            int: Nombre d'échantillons
        """
        return len(self.data_buffer)
