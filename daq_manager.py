"""
Module de gestion de l'acquisition DAQ avec NI cDAQ-9174.
Gère la connexion, la configuration et l'acquisition continue des données.
"""

import nidaqmx
from nidaqmx.constants import (
    RTDType, ResistanceConfiguration, ExcitationSource,
    CurrentUnits, TemperatureUnits, ThermocoupleType
)
from PyQt5.QtCore import QThread, pyqtSignal
import time


class DAQManager:
    """
    Classe pour gérer la connexion et la configuration du DAQ.
    """

    def __init__(self):
        """Initialise le gestionnaire DAQ."""
        self.device_name = "cDAQ9174"
        self.connected = False
        self.task_pt100 = None
        self.task_pressure = None
        self.task_thermocouple = None

    def check_connection(self):
        """
        Vérifie la connexion au cDAQ-9174.

        Returns:
            bool: True si connecté, False sinon
        """
        try:
            system = nidaqmx.system.System.local()
            devices = system.devices.device_names
            self.connected = self.device_name in devices
            return self.connected
        except Exception as e:
            print(f"Erreur de connexion : {e}")
            self.connected = False
            return False

    def configure_tasks(self):
        """
        Configure les tâches d'acquisition pour les 3 modules.

        Returns:
            bool: True si configuration réussie, False sinon
        """
        try:
            # Fermeture des tâches existantes si présentes
            self.close_tasks()

            # Configuration Module 1 - PT100 (NI 9216)
            self.task_pt100 = nidaqmx.Task("PT100_Task")
            for i in range(4):
                self.task_pt100.ai_channels.add_ai_rtd_chan(
                    f"{self.device_name}Mod1/ai{i}",
                    name_to_assign_to_channel=f"PT100_{i+1}",
                    rtd_type=RTDType.PT_3750,
                    resistance_config=ResistanceConfiguration.FOUR_WIRE,
                    current_excit_source=ExcitationSource.INTERNAL,
                    current_excit_val=0.001,  # 1 mA
                    r_0=100.0,  # 100 Ω
                    units=TemperatureUnits.DEG_C
                )

            # Configuration Module 2 - Pressions (NI 9208)
            self.task_pressure = nidaqmx.Task("Pressure_Task")
            for i in range(6):
                self.task_pressure.ai_channels.add_ai_current_chan(
                    f"{self.device_name}Mod2/ai{i}",
                    name_to_assign_to_channel=f"P_{i+1}",
                    min_val=0.004,  # 4 mA
                    max_val=0.020,  # 20 mA
                    units=CurrentUnits.AMPS
                )

            # Configuration Module 3 - Thermocouples (NI 9214)
            self.task_thermocouple = nidaqmx.Task("Thermocouple_Task")
            for i in range(16):
                self.task_thermocouple.ai_channels.add_ai_thermocouple_chan(
                    f"{self.device_name}Mod3/ai{i}",
                    name_to_assign_to_channel=f"Th_{i+1}",
                    thermocouple_type=ThermocoupleType.J,
                    min_val=0.0,
                    max_val=100.0,
                    units=TemperatureUnits.DEG_C
                )

            return True

        except Exception as e:
            print(f"Erreur de configuration des tâches : {e}")
            self.close_tasks()
            return False

    def read_all_channels(self):
        """
        Lit les données de tous les canaux.

        Returns:
            tuple: (pt100_data, pressure_data, thermocouple_data) ou (None, None, None) en cas d'erreur
        """
        try:
            # Lecture des PT100 (températures en °C)
            pt100_data = self.task_pt100.read()

            # Lecture des pressions (courant en A, converti en mA)
            pressure_data_A = self.task_pressure.read()
            pressure_data = [current * 1000.0 for current in pressure_data_A]  # A → mA

            # Lecture des thermocouples (températures en °C)
            thermocouple_data = self.task_thermocouple.read()

            return pt100_data, pressure_data, thermocouple_data

        except Exception as e:
            print(f"Erreur de lecture des canaux : {e}")
            return None, None, None

    def close_tasks(self):
        """Ferme proprement toutes les tâches DAQ."""
        try:
            if self.task_pt100:
                self.task_pt100.close()
                self.task_pt100 = None
        except:
            pass

        try:
            if self.task_pressure:
                self.task_pressure.close()
                self.task_pressure = None
        except:
            pass

        try:
            if self.task_thermocouple:
                self.task_thermocouple.close()
                self.task_thermocouple = None
        except:
            pass

    def reset(self):
        """
        Réinitialise la communication avec le DAQ.

        Returns:
            bool: True si réinitialisation réussie, False sinon
        """
        self.close_tasks()
        time.sleep(0.5)  # Pause pour libérer les ressources
        return self.check_connection() and self.configure_tasks()


class AcquisitionThread(QThread):
    """
    Thread d'acquisition continue des données DAQ.
    Utilise les signaux Qt pour une communication thread-safe.
    """

    # Signaux PyQt5
    data_ready = pyqtSignal(list, list, list)  # pt100, pressure, thermocouple
    error_occurred = pyqtSignal(str)  # message d'erreur
    acquisition_stopped = pyqtSignal()  # arrêt de l'acquisition

    def __init__(self, daq_manager):
        """
        Initialise le thread d'acquisition.

        Args:
            daq_manager (DAQManager): Instance du gestionnaire DAQ
        """
        super().__init__()
        self.daq_manager = daq_manager
        self.running = False
        self.sample_rate = 1.0  # Hz

    def set_sample_rate(self, rate):
        """
        Définit la fréquence d'échantillonnage.

        Args:
            rate (float): Fréquence en Hz (0.1 à 10)
        """
        self.sample_rate = max(0.1, min(10.0, rate))

    def run(self):
        """Boucle principale d'acquisition (exécutée dans le thread)."""
        self.running = True
        period = 1.0 / self.sample_rate  # Période en secondes

        while self.running:
            try:
                # Lecture des données
                pt100, pressure, thermocouple = self.daq_manager.read_all_channels()

                if pt100 is not None and pressure is not None and thermocouple is not None:
                    # Émission du signal avec les données
                    self.data_ready.emit(pt100, pressure, thermocouple)
                else:
                    self.error_occurred.emit("Erreur lors de la lecture des canaux")

                # Attente selon la fréquence d'échantillonnage
                time.sleep(period)

            except Exception as e:
                self.error_occurred.emit(f"Erreur d'acquisition : {str(e)}")
                self.running = False

        # Signal d'arrêt
        self.acquisition_stopped.emit()

    def stop(self):
        """Arrête le thread d'acquisition."""
        self.running = False
