# Application d'Acquisition DAQ - NI cDAQ-9174

Application Python avec interface graphique PyQt5 pour l'acquisition de données depuis un système NI cDAQ-9174.

## Architecture Matérielle

### Châssis
- **NI cDAQ-9174** (4 slots, connexion USB)

### Configuration des Modules

#### Slot 1 - Module NI 9216 (4 canaux RTD)
- 4 sondes PT100 (4 fils, PT3750, R₀=100Ω)
- Courant d'excitation : 1 mA (source interne)
- Unité : °C
- Labels : PT100_1 à PT100_4

#### Slot 2 - Module NI 9208 (16 canaux courant)
- 6 sondes de pression PTX 5072 (signal 4-20 mA)
- Conversion : P_bar = 625 × I_mA - 2.5
- Unité : bar
- Labels : P_1 à P_6

#### Slot 3 - Module NI 9214 (16 canaux thermocouples)
- 16 thermocouples type J (0-100°C)
- Compensation soudure froide intégrée
- Unité : °C
- Labels : Th_1 à Th_16

## Structure du Projet

```
NICDAQ9174/
├── main.py              # Point d'entrée de l'application
├── gui.py               # Interface graphique PyQt5
├── daq_manager.py       # Gestion de l'acquisition NI
├── data_processor.py    # Traitement et conversion des données
├── requirements.txt     # Dépendances Python
└── README.md            # Documentation
```

## Installation

### Prérequis
- Python 3.7 ou supérieur
- Windows (requis pour les drivers NI-DAQmx)
- NI-DAQmx Runtime installé ([télécharger ici](https://www.ni.com/fr-fr/support/downloads/drivers/download.ni-daqmx.html))
- Connexion USB au cDAQ-9174

### Installation des dépendances

```bash
pip install -r requirements.txt
```

Les dépendances incluent :
- `nidaqmx` : Interface Python pour NI-DAQmx
- `PyQt5` : Framework d'interface graphique
- `numpy` : Calculs numériques
- `pandas` : Export CSV

## Utilisation

### Lancement de l'Application

```bash
python main.py
```

### Interface Utilisateur

#### Contrôles Principaux
- **Démarrer acquisition** : Lance l'acquisition continue
- **Arrêter acquisition** : Arrête l'acquisition en cours
- **Reset** : Réinitialise la communication avec le DAQ
- **Sauvegarder** : Enregistre les données en CSV
- **Quitter** : Ferme proprement l'application

#### Fréquence d'Échantillonnage
- Plage : 0.1 à 10 Hz
- Ajustable par pas de 0.1 Hz
- Valeur par défaut : 1 Hz
- Modifiable même pendant l'acquisition

#### Indicateurs d'État
- **Système** :
  - 🟢 Vert : DAQ connecté et opérationnel
  - 🔴 Rouge : Erreur de communication
- **Acquisition** :
  - "En cours" (vert) : Acquisition active
  - "Arrêtée" (gris) : Pas d'acquisition

#### Affichage des Données

**Températures PT100**
- Format : XX.X °C
- Mise à jour en temps réel

**Pressions**
- Format : X.XX bar
- Conversion automatique depuis 4-20 mA

**Thermocouples**
- Format : XX.X °C
- 16 canaux affichés sur 2 colonnes

### Sauvegarde des Données

Les données sont sauvegardées au format CSV avec :
- Timestamp de chaque échantillon
- Toutes les voies avec leurs labels
- En-têtes avec unités

Exemple de fichier CSV :
```
Timestamp,PT100_1 (°C),PT100_2 (°C),...,P_1 (bar),P_2 (bar),...,Th_1 (°C),...
2024-01-15 10:30:00.123,25.5,26.3,...,2.50,3.75,...,45.2,...
```

## Architecture Technique

### Modules Python

#### `main.py`
Point d'entrée simple qui lance l'application Qt.

#### `gui.py`
Interface graphique PyQt5 avec :
- Contrôles utilisateur (boutons, spinbox)
- Affichage temps réel des données
- Gestion des événements
- Communication thread-safe via signals/slots

#### `daq_manager.py`
Gestion de l'acquisition DAQ avec :
- Classe `DAQManager` : Configuration et lecture du DAQ
- Classe `AcquisitionThread` : Thread Qt pour acquisition continue
- Gestion robuste des erreurs

#### `data_processor.py`
Traitement des données avec :
- Conversion des signaux (4-20 mA → bar)
- Formatage pour affichage
- Buffer de données pour sauvegarde CSV

### Architecture Multi-Thread

L'application utilise QThread pour :
- Acquisition continue en arrière-plan
- Interface utilisateur réactive (pas de blocage)
- Communication thread-safe via PyQt signals/slots

## Gestion des Erreurs

L'application gère automatiquement :
- Déconnexion du DAQ
- Erreurs de configuration
- Erreurs de lecture
- Fermeture propre des ressources

Messages d'erreur affichés dans la zone de logs.

## Formules de Conversion

### Pressions (PTX 5072)
```
P_bar = 625 × I_mA - 2.5

Avec :
- I_mA : courant en milliampères (4-20 mA)
- P_bar : pression en bar
```

## Conseils d'Utilisation

1. **Vérification de connexion** : Au démarrage, l'application vérifie automatiquement la connexion au DAQ
2. **Reset en cas de problème** : Utilisez le bouton Reset si le DAQ ne répond plus
3. **Sauvegarde régulière** : Pensez à sauvegarder régulièrement vos données
4. **Fermeture propre** : Utilisez toujours le bouton Quitter pour fermer correctement l'application

## Développement

### Standards de Code
- PEP 8 (formatage Python)
- Commentaires et docstrings en français
- Noms de variables explicites
- Gestion propre des ressources

### Extensions Possibles
- Affichage graphique en temps réel (matplotlib)
- Alertes sur valeurs hors limites
- Configuration des canaux via interface
- Export vers d'autres formats (Excel, HDF5)

## Dépannage

### Le DAQ n'est pas détecté
- Vérifiez la connexion USB
- Vérifiez que NI-DAQmx Runtime est installé
- Utilisez NI MAX pour tester le DAQ

### Erreurs de lecture
- Vérifiez le câblage des capteurs
- Utilisez le bouton Reset
- Redémarrez l'application

### Performance
- Réduisez la fréquence d'échantillonnage si nécessaire
- Sauvegardez et videz régulièrement le buffer

## Licence

Développé pour acquisition de données avec NI cDAQ-9174.

## Support

Pour toute question ou problème, consultez :
- [Documentation NI-DAQmx](https://www.ni.com/documentation/en/ni-daqmx/)
- [Documentation PyQt5](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
