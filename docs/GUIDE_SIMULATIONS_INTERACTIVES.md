# 📊 Guide d'utilisation des simulations interactives dans Spyder

## 🎯 Aperçu

Vous avez maintenant **deux versions interactives** de vos simulations :
1. **activite3_pendule_interactif.py** - Simulation du pendule avec sliders
2. **activite4_filtrage_interactif.py** - Simulation du filtre RC avec sliders

Ces applications vous permettent de **faire varier les paramètres en temps réel** et de voir immédiatement l'impact sur les graphiques.

---

## 🚀 Comment lancer les simulations dans Spyder

### Option 1️⃣ : Exécuter le script entier

1. **Ouvrez le fichier** dans Spyder (par exemple `activite3_pendule_interactif.py`)
2. **Appuyez sur F5** (ou `Ctrl+Maj+E` / menu Run → Run)
3. Une fenêtre interactive s'ouvrira avec tous les graphiques et sliders

### Option 2️⃣ : Exécuter directement en Python

Ouvrez la **console Python / IPython** dans Spyder et tapez :

```python
# Pour le pendule
exec(open("activite3_pendule_interactif.py").read())

# Ou pour le filtre RC
exec(open("activite4_filtrage_interactif.py").read())
```

### Option 3️⃣ : Via le terminal

Ouvrez un terminal PowerShell dans le répertoire du projet et exécutez :

```powershell
python activite3_pendule_interactif.py
```

ou

```powershell
python activite4_filtrage_interactif.py
```

---

## 🎮 Comment utiliser les sliders

### Pendule Interactive (activite3_pendule_interactif.py)

**Les 8 sliders permettent de contrôler :**

| Paramètre | Valeur par défaut | Plage | Signification |
|-----------|------------------|-------|---------------|
| **g** | 9.81 | 5 - 15 | Accélération gravitationnelle (m/s²) |
| **L** | 10.0 | 2 - 20 | Longueur du bras du pendule (m) |
| **m** | 500 | 100 - 1000 | Masse de la nacelle (kg) |
| **k** | 10.0 | 0 - 50 | Coefficient de friction turbulente (kg/m) |
| **F0** | 5000 | 0 - 10000 | Amplitude de la force excitatrice (N) |
| **ω_exc** | 1.0 | 0.1 - 5 | Fréquence de l'excitation (rad/s) |
| **θ₀** | 0.5 | 0 - 2π | Angle initial (rad) |
| **t_max** | 30 | 5 - 100 | Durée de la simulation (s) |

**Les graphiques affichés :**
- ✅ **Angle θ vs Temps** : Montre l'angle du pendule au fil du temps
- ✅ **Vitesse ω vs Temps** : Montre la vitesse angulaire
- ✅ **Portrait de phase** : Montre le cycle limite (relation θ ↔ ω)
- ✅ **Paramètres actuels** : Affiche les valeurs et caractéristiques

---

### Filtre RC Interactive (activite4_filtrage_interactif.py)

**Les 7 sliders permettent de contrôler :**

| Paramètre | Valeur par défaut | Plage | Signification |
|-----------|------------------|-------|---------------|
| **R1** | 1000 | 100 - 100k | Résistance du filtre 1 (Ω) |
| **C1** | 1e-6 | 1e-7 - 1e-4 | Capacité du filtre 1 (F = µF) |
| **R2** | 10000 | 100 - 100k | Résistance du filtre 2 (Ω) |
| **C2** | 1e-6 | 1e-7 - 1e-4 | Capacité du filtre 2 (F = µF) |
| **Freq** | 50 | 10 - 500 | Fréquence du signal utile (Hz) |
| **Amplitude** | 5 | 1 - 20 | Amplitude du signal (V) |
| **Bruit** | 1.0 | 0.1 - 5 | Niveau du bruit ajouté (V rms) |

**Les graphiques affichés :**
- ✅ **Signal d'entrée** : Signal utile + bruit
- ✅ **Filtre 1 (vert)** : Résultat du premier filtre
- ✅ **Filtre 2 (rouge)** : Résultat du deuxième filtre
- ✅ **Comparaison** : Vue côte-à-côte des deux filtres
- ✅ **Paramètres** : Fréquences de coupure et atténuations

---

## 💡 Expériences à essayer

### Pour le Pendule :

1. **Sans friction** : Mettez k = 0, augmentez t_max → Voir oscillations perpétuelles
2. **Avec friction** : Mettez k > 0, F0 = 0 → Voir amortissement
3. **Cycle limite** : k > 0, F0 > 0 → Voir le cycle limite dans le portrait de phase
4. **Effet de la longueur** : Augmentez L → La fréquence naturelle diminue
5. **Excitation externe** : Augmentez ω_exc → Observer le changement du cycle limite

### Pour le Filtre RC :

1. **Réduire le bruit** : Baissez fc (augmentez R ou C)
2. **Filtres différents** : Comparez R1=1k avec R2=100k
3. **Atténuation** : Réduisez fc jusqu'à 50 Hz pour voir l'atténuation du signal
4. **Bruits variables** : Augmentez le bruit et observez le filtrage

---

## ⚙️ Configuration avancée dans Spyder

### Pour une meilleure expérience interactive :

1. **Ouvrez Spyder**
2. Allez dans **Tools → Preferences**
3. Naviguez à **IPython console → Graphics**
4. Changez **Graphics backend** en **Qt5** ou **TkAgg**
5. Cochez **Use existing Python console** si vous voulez réutiliser la console

### Pour créer un raccourci clavier :

1. **Tools → Preferences → Keyboard shortcuts**
2. Cherchez "Run file" ou "Execute"
3. Assignez un raccourci personnalisé

---

## 📝 Notes importantes

### Pour Spyder avec Anaconda :

Assurez-vous que vous avez les packages requis :
```powershell
conda list matplotlib numpy
```

Si manquants :
```powershell
conda install matplotlib numpy scipy
```

### Pour une performance optimale :

- La première simulation peut être un peu lente (0.5-1 sec)
- Les sliders répondent rapidement après initialisation
- Pour durées longues (t_max > 50), la mise à jour peut prendre quelques secondes

---

## 🐛 Dépannage

### La fenêtre n'apparaît pas :

1. Vérifiez que le backend matplotlib est activé
2. Essayez de relancer Spyder
3. Vérifiez la console pour les erreurs

### Les sliders ne répondent pas :

1. Attendez la fin de la première simulation
2. Évitez les valeurs extrêmes (très petites ou très grandes)

### Erreur : "FileNotFoundError" :

- Vérifiez que vous êtes dans le bon répertoire
- Utilisez le chemin complet si nécessaire

---

## 📚 Documentation des équations

### Équation du Pendule :

$$m L^2 \frac{d^2\theta}{dt^2} = -mg L \sin(\theta) - k L^2 |\omega| \omega + F_0 L \cos(\omega_{exc} t)$$

### Équation du Filtre RC :

$$\frac{dU_c}{dt} = \frac{E(t) - U_c}{R C}$$

**Fréquence de coupure :** $f_c = \frac{1}{2\pi RC}$

---

## 🎓 Méthodes numériques utilisées

- **Pendule** : Runge-Kutta d'ordre 4 (RK4)
- **Filtre RC** : Euler Explicite

Bon travail ! 🎉 Amusez-vous à explorer les simulations !
