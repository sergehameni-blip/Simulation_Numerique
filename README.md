# Projet de Simulation Numérique en Python

Ce dépôt contient l'ensemble des travaux réalisés dans le cadre du projet de **Simulation Numérique**. Le projet est divisé en deux grandes activités distinctes mettant en œuvre des méthodes d'intégration numérique pour résoudre des problèmes de mécanique physique et de traitement du signal.

## 🚀 Description des Activités

### 🎡 Activité 3 : Modélisation d'une Attraction Pendulaire (Mécanique)
L'objectif de cette activité est de simuler le comportement d'une attraction de fête foraine de type pendule. Afin de garantir un réalisme maximal, le modèle prend en compte plusieurs contraintes physiques complexes :
- **Système Non-Linéaire** : L'approximation des petits angles a été délibérément écartée pour modéliser des mouvements de grande amplitude ($\sin(\theta)$ conservé).
- **Frottement Turbulent** : Intégration d'une force de frottement aérodynamique s'opposant au mouvement et proportionnelle au carré de la vitesse.
- **Excitation Externe** : Ajout d'une force motrice périodique simulant la motorisation de l'attraction.

**Méthode numérique utilisée :** La résolution du système d'équations différentielles est effectuée à l'aide de la méthode de **Runge-Kutta d'ordre 4 (RK4)**. Le script étudie l'influence de divers paramètres (longueur du bras, masse de la charge, aérodynamisme) et met en évidence la formation d'un cycle limite via des portraits de phase.

### ⚡ Activité 4 : Modélisation d'un Filtre RC (Traitement du signal)
Cette activité se concentre sur l'électrocinétique et le traitement du signal. L'objectif est de nettoyer un signal utile (50 Hz) fortement perturbé par un bruit additif haute fréquence à l'aide d'un filtre passe-bas RC.

**Méthode numérique utilisée :** La charge et décharge du condensateur sont régies par une équation différentielle du premier ordre, intégrée numériquement grâce à la méthode d'**Euler Explicite**. Le script compare différents dimensionnements du filtre (optimal vs excessif) et démontre l'impact de la fréquence de coupure sur la qualité du signal reconstitué.

---

## 🛠️ Installation et Utilisation

### Prérequis
Assurez-vous d'avoir [Python 3](https://www.python.org/) installé sur votre machine. Les bibliothèques requises sont :
- `numpy`
- `matplotlib`

Pour les installer, vous pouvez exécuter :
```bash
pip install numpy matplotlib
```

### Exécution des simulations
Pour lancer la simulation de l'attraction pendulaire (Activité 3) :
```bash
python src/activite3_pendule.py
```

Pour lancer la simulation du filtrage de signal (Activité 4) :
```bash
python src/activite4_filtrage.py
```

Les scripts généreront automatiquement des fenêtres graphiques (`matplotlib`) et sauvegarderont les résultats sous forme d'images (`.png`) dans le répertoire courant.

## 📄 Rapport
L'analyse physique détaillée, les développements mathématiques ainsi que l'interprétation des graphiques sont disponibles dans le dossier `docs/` :
- **[Analyse de l'Activité 3 - Pendule](docs/ANALYSE_ACTIVITE3_PENDULE.md)**
- **[Guide des Simulations Interactives](docs/GUIDE_SIMULATIONS_INTERACTIVES.md)**
