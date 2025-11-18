"""
Point d'entrée de l'application d'acquisition DAQ.
Application PyQt5 pour acquisition de données depuis NI cDAQ-9174.
"""

import sys
from PyQt5.QtWidgets import QApplication
from gui import DAQMainWindow


def main():
    """
    Fonction principale de l'application.
    """
    # Création de l'application Qt
    app = QApplication(sys.argv)

    # Création et affichage de la fenêtre principale
    window = DAQMainWindow()
    window.show()

    # Lancement de la boucle d'événements Qt
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
