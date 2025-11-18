"""
Interface graphique PyQt5 pour l'application d'acquisition DAQ.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QGroupBox, QDoubleSpinBox, QTextEdit,
    QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
from daq_manager import DAQManager, AcquisitionThread
from data_processor import DataProcessor


class DAQMainWindow(QMainWindow):
    """
    Fenêtre principale de l'application d'acquisition DAQ.
    """

    def __init__(self):
        """Initialise l'interface graphique."""
        super().__init__()

        # Initialisation des composants
        self.daq_manager = DAQManager()
        self.data_processor = DataProcessor()
        self.acquisition_thread = None

        # État de l'application
        self.is_acquiring = False

        # Configuration de la fenêtre
        self.setWindowTitle("Acquisition DAQ - NI cDAQ-9174")
        self.setGeometry(100, 100, 1200, 800)

        # Création de l'interface
        self.init_ui()

        # Vérification initiale de la connexion
        self.check_daq_connection()

    def init_ui(self):
        """Crée l'interface utilisateur complète."""
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # === SECTION CONTRÔLES ===
        controls_layout = self.create_controls_section()
        main_layout.addLayout(controls_layout)

        # === SECTION INDICATEURS D'ÉTAT ===
        status_layout = self.create_status_section()
        main_layout.addLayout(status_layout)

        # === SECTION AFFICHAGE DES DONNÉES ===
        data_layout = self.create_data_display_section()
        main_layout.addLayout(data_layout)

        # === SECTION MESSAGES/LOGS ===
        log_section = self.create_log_section()
        main_layout.addWidget(log_section)

    def create_controls_section(self):
        """
        Crée la section des contrôles principaux.

        Returns:
            QHBoxLayout: Layout contenant les boutons et le sélecteur de fréquence
        """
        layout = QHBoxLayout()

        # Boutons de contrôle
        self.btn_start = QPushButton("Démarrer acquisition")
        self.btn_start.clicked.connect(self.start_acquisition)
        self.btn_start.setMinimumHeight(40)

        self.btn_stop = QPushButton("Arrêter acquisition")
        self.btn_stop.clicked.connect(self.stop_acquisition)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setMinimumHeight(40)

        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_daq)
        self.btn_reset.setMinimumHeight(40)

        self.btn_save = QPushButton("Sauvegarder")
        self.btn_save.clicked.connect(self.save_data)
        self.btn_save.setMinimumHeight(40)

        self.btn_quit = QPushButton("Quitter")
        self.btn_quit.clicked.connect(self.close_application)
        self.btn_quit.setMinimumHeight(40)

        # Sélecteur de fréquence
        freq_label = QLabel("Fréquence d'échantillonnage:")
        self.freq_spinbox = QDoubleSpinBox()
        self.freq_spinbox.setRange(0.1, 10.0)
        self.freq_spinbox.setSingleStep(0.1)
        self.freq_spinbox.setValue(1.0)
        self.freq_spinbox.setSuffix(" Hz")
        self.freq_spinbox.setMinimumHeight(40)
        self.freq_spinbox.valueChanged.connect(self.update_sample_rate)

        # Ajout au layout
        layout.addWidget(self.btn_start)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.btn_reset)
        layout.addWidget(self.btn_save)
        layout.addWidget(self.btn_quit)
        layout.addStretch()
        layout.addWidget(freq_label)
        layout.addWidget(self.freq_spinbox)

        return layout

    def create_status_section(self):
        """
        Crée la section des indicateurs d'état.

        Returns:
            QHBoxLayout: Layout contenant les indicateurs d'état
        """
        layout = QHBoxLayout()

        # Indicateur système
        system_label = QLabel("Système:")
        self.system_indicator = QLabel("●")
        self.system_indicator.setFont(QFont("Arial", 20))
        self.update_system_status(False)

        # Indicateur acquisition
        acq_label = QLabel("Acquisition:")
        self.acq_indicator = QLabel("Arrêtée")
        self.acq_indicator.setFont(QFont("Arial", 12, QFont.Bold))
        self.update_acquisition_status(False)

        layout.addWidget(system_label)
        layout.addWidget(self.system_indicator)
        layout.addSpacing(30)
        layout.addWidget(acq_label)
        layout.addWidget(self.acq_indicator)
        layout.addStretch()

        return layout

    def create_data_display_section(self):
        """
        Crée la section d'affichage des données (3 groupes).

        Returns:
            QHBoxLayout: Layout contenant les 3 groupes de données
        """
        layout = QHBoxLayout()

        # Groupe PT100
        self.pt100_group = self.create_pt100_group()
        layout.addWidget(self.pt100_group)

        # Groupe Pressions
        self.pressure_group = self.create_pressure_group()
        layout.addWidget(self.pressure_group)

        # Groupe Thermocouples
        self.thermocouple_group = self.create_thermocouple_group()
        layout.addWidget(self.thermocouple_group)

        return layout

    def create_pt100_group(self):
        """
        Crée le groupe d'affichage des PT100.

        Returns:
            QGroupBox: Groupe contenant les 4 PT100
        """
        group = QGroupBox("Températures PT100")
        layout = QGridLayout()

        self.pt100_labels = []
        for i in range(4):
            label_name = QLabel(f"PT100_{i+1}:")
            label_value = QLabel("--.- °C")
            label_value.setFont(QFont("Courier", 12))
            label_value.setStyleSheet("background-color: #f0f0f0; padding: 5px;")

            layout.addWidget(label_name, i, 0)
            layout.addWidget(label_value, i, 1)
            self.pt100_labels.append(label_value)

        group.setLayout(layout)
        return group

    def create_pressure_group(self):
        """
        Crée le groupe d'affichage des pressions.

        Returns:
            QGroupBox: Groupe contenant les 6 capteurs de pression
        """
        group = QGroupBox("Pressions")
        layout = QGridLayout()

        self.pressure_labels = []
        for i in range(6):
            label_name = QLabel(f"P_{i+1}:")
            label_value = QLabel("-.-- bar")
            label_value.setFont(QFont("Courier", 12))
            label_value.setStyleSheet("background-color: #f0f0f0; padding: 5px;")

            layout.addWidget(label_name, i, 0)
            layout.addWidget(label_value, i, 1)
            self.pressure_labels.append(label_value)

        group.setLayout(layout)
        return group

    def create_thermocouple_group(self):
        """
        Crée le groupe d'affichage des thermocouples.

        Returns:
            QGroupBox: Groupe contenant les 16 thermocouples
        """
        group = QGroupBox("Thermocouples type J")
        layout = QGridLayout()

        self.thermocouple_labels = []
        for i in range(16):
            label_name = QLabel(f"Th_{i+1}:")
            label_value = QLabel("--.- °C")
            label_value.setFont(QFont("Courier", 10))
            label_value.setStyleSheet("background-color: #f0f0f0; padding: 3px;")

            row = i % 8
            col = (i // 8) * 2
            layout.addWidget(label_name, row, col)
            layout.addWidget(label_value, row, col + 1)
            self.thermocouple_labels.append(label_value)

        group.setLayout(layout)
        return group

    def create_log_section(self):
        """
        Crée la section des messages/logs.

        Returns:
            QGroupBox: Groupe contenant la zone de texte des logs
        """
        group = QGroupBox("Messages")
        layout = QVBoxLayout()

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        layout.addWidget(self.log_text)

        group.setLayout(layout)
        return group

    def update_system_status(self, connected):
        """
        Met à jour l'indicateur d'état système.

        Args:
            connected (bool): True si connecté, False sinon
        """
        if connected:
            self.system_indicator.setStyleSheet("color: green;")
            self.system_indicator.setToolTip("DAQ connecté et opérationnel")
        else:
            self.system_indicator.setStyleSheet("color: red;")
            self.system_indicator.setToolTip("Erreur de communication")

    def update_acquisition_status(self, acquiring):
        """
        Met à jour l'indicateur d'état acquisition.

        Args:
            acquiring (bool): True si acquisition en cours, False sinon
        """
        if acquiring:
            self.acq_indicator.setText("En cours")
            self.acq_indicator.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.acq_indicator.setText("Arrêtée")
            self.acq_indicator.setStyleSheet("color: gray; font-weight: bold;")

    def log_message(self, message):
        """
        Ajoute un message dans la zone de logs.

        Args:
            message (str): Message à afficher
        """
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def check_daq_connection(self):
        """Vérifie la connexion au DAQ et configure les tâches."""
        self.log_message("Vérification de la connexion au cDAQ-9174...")

        if self.daq_manager.check_connection():
            self.log_message("✓ DAQ connecté")
            self.update_system_status(True)

            if self.daq_manager.configure_tasks():
                self.log_message("✓ Configuration des modules réussie")
            else:
                self.log_message("✗ Erreur de configuration des modules")
                self.update_system_status(False)
        else:
            self.log_message("✗ DAQ non détecté")
            self.update_system_status(False)
            QMessageBox.warning(
                self,
                "Erreur de connexion",
                "Impossible de détecter le cDAQ-9174.\nVérifiez la connexion USB."
            )

    def start_acquisition(self):
        """Démarre l'acquisition continue."""
        if self.is_acquiring:
            return

        if not self.daq_manager.connected:
            QMessageBox.warning(
                self,
                "Erreur",
                "Le DAQ n'est pas connecté. Utilisez le bouton Reset."
            )
            return

        # Création et configuration du thread d'acquisition
        self.acquisition_thread = AcquisitionThread(self.daq_manager)
        self.acquisition_thread.set_sample_rate(self.freq_spinbox.value())
        self.acquisition_thread.data_ready.connect(self.on_data_received)
        self.acquisition_thread.error_occurred.connect(self.on_acquisition_error)
        self.acquisition_thread.acquisition_stopped.connect(self.on_acquisition_stopped)

        # Démarrage du thread
        self.acquisition_thread.start()
        self.is_acquiring = True

        # Mise à jour de l'interface
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.freq_spinbox.setEnabled(False)
        self.update_acquisition_status(True)
        self.log_message("Acquisition démarrée")

    def stop_acquisition(self):
        """Arrête l'acquisition continue."""
        if not self.is_acquiring or not self.acquisition_thread:
            return

        self.acquisition_thread.stop()
        self.acquisition_thread.wait()  # Attente de la fin du thread
        self.is_acquiring = False

        # Mise à jour de l'interface
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.freq_spinbox.setEnabled(True)
        self.update_acquisition_status(False)
        self.log_message("Acquisition arrêtée")

    def on_data_received(self, pt100_data, pressure_data, thermocouple_data):
        """
        Callback appelé lors de la réception de nouvelles données.

        Args:
            pt100_data (list): Données PT100
            pressure_data (list): Données pressions (mA)
            thermocouple_data (list): Données thermocouples
        """
        # Traitement des données
        processed_data = self.data_processor.process_data(
            pt100_data, pressure_data, thermocouple_data
        )
        display_data = self.data_processor.format_for_display(processed_data)

        # Mise à jour de l'affichage
        for i, label in enumerate(self.pt100_labels):
            label.setText(display_data['pt100'][i])

        for i, label in enumerate(self.pressure_labels):
            label.setText(display_data['pressure'][i])

        for i, label in enumerate(self.thermocouple_labels):
            label.setText(display_data['thermocouple'][i])

    def on_acquisition_error(self, error_message):
        """
        Callback appelé en cas d'erreur d'acquisition.

        Args:
            error_message (str): Message d'erreur
        """
        self.log_message(f"✗ {error_message}")
        self.stop_acquisition()

    def on_acquisition_stopped(self):
        """Callback appelé lorsque l'acquisition s'arrête."""
        self.is_acquiring = False
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.freq_spinbox.setEnabled(True)
        self.update_acquisition_status(False)

    def update_sample_rate(self, value):
        """
        Met à jour la fréquence d'échantillonnage.

        Args:
            value (float): Nouvelle fréquence en Hz
        """
        if self.acquisition_thread and self.is_acquiring:
            self.acquisition_thread.set_sample_rate(value)
            self.log_message(f"Fréquence mise à jour : {value} Hz")

    def reset_daq(self):
        """Réinitialise la communication avec le DAQ."""
        # Arrêt de l'acquisition si en cours
        if self.is_acquiring:
            self.stop_acquisition()

        self.log_message("Réinitialisation du DAQ...")
        if self.daq_manager.reset():
            self.log_message("✓ Réinitialisation réussie")
            self.update_system_status(True)
        else:
            self.log_message("✗ Échec de la réinitialisation")
            self.update_system_status(False)

    def save_data(self):
        """Sauvegarde les données acquises dans un fichier CSV."""
        buffer_size = self.data_processor.get_buffer_size()

        if buffer_size == 0:
            QMessageBox.information(
                self,
                "Aucune donnée",
                "Aucune donnée à sauvegarder. Lancez d'abord une acquisition."
            )
            return

        # Dialogue de sélection du fichier
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Sauvegarder les données",
            "",
            "Fichiers CSV (*.csv);;Tous les fichiers (*)"
        )

        if filename:
            if self.data_processor.save_to_csv(filename):
                self.log_message(f"✓ Données sauvegardées : {filename} ({buffer_size} échantillons)")
                QMessageBox.information(
                    self,
                    "Sauvegarde réussie",
                    f"Les données ont été sauvegardées avec succès.\n{buffer_size} échantillons enregistrés."
                )
            else:
                self.log_message("✗ Erreur lors de la sauvegarde")
                QMessageBox.critical(
                    self,
                    "Erreur",
                    "Une erreur est survenue lors de la sauvegarde."
                )

    def close_application(self):
        """Ferme proprement l'application."""
        # Arrêt de l'acquisition si en cours
        if self.is_acquiring:
            self.stop_acquisition()

        # Fermeture des tâches DAQ
        self.daq_manager.close_tasks()
        self.log_message("Fermeture de l'application...")

        # Fermeture de la fenêtre
        self.close()

    def closeEvent(self, event):
        """
        Gère l'événement de fermeture de la fenêtre.

        Args:
            event: Événement de fermeture Qt
        """
        # Arrêt de l'acquisition si en cours
        if self.is_acquiring:
            self.stop_acquisition()

        # Fermeture des tâches DAQ
        self.daq_manager.close_tasks()

        event.accept()
