# ANALYSE DES PARTIES IMPORTANTES — Activité 3 : Pendule
## ECE Paris — TP Simulation Numérique avec Python

---

## SOMMAIRE

1. [Équation physique du pendule — `f_pendule`](#1-équation-physique-du-pendule)
2. [Solveur Runge-Kutta 4 — `runge_kutta_4`](#2-solveur-runge-kutta-4)
3. [Paramètres physiques de base](#3-paramètres-physiques-de-base)
4. [Cas 1 — Pendule libre](#4-cas-1--pendule-libre)
5. [Cas 2 — Frottement fluide turbulent](#5-cas-2--frottement-fluide-turbulent)
6. [Cas 3 — Frottement + Force d'excitation](#6-cas-3--frottement--force-dexcitation)
7. [Schéma récapitulatif](#7-schéma-récapitulatif)

---

## 1. Équation physique du pendule

### Contexte physique

Le pendule modélise une **attraction de type nacelle** (manège) suspendue à un bras de longueur L.
L'équation du mouvement est obtenue par la **2e loi de Newton en rotation** appliquée au pendule :

```
m·L² · θ̈ = −m·g·L·sin(θ)   −   k·L²·|ω|·ω   +   F0·L·cos(ω_exc·t)
              ↑                        ↑                    ↑
         Rappel gravit.         Frottement turbulent   Force excitatrice
```

En divisant par m·L², on obtient l'équation normalisée :

```
θ̈ = −(g/L)·sin(θ)  −  (k/m)·|ω|·ω  +  (F0/m·L)·cos(ω_exc·t)
```

Pour résoudre numériquement, on décompose en **système d'ordre 1** :
- `y[0] = θ`  →  dθ/dt = ω
- `y[1] = ω`  →  dω/dt = équation ci-dessus

### Code Python

```python
def f_pendule(t, y, g, L, k, m, F0, omega_exc):
    theta, omega = y

    dtheta = omega                                          # dθ/dt = ω

    domega = -(g / L) * np.sin(theta)                      # Rappel gravitationnel
             - (k / m) * np.abs(omega) * omega             # Frottement turbulent
             + (F0 / (m * L)) * np.cos(omega_exc * t)      # Force excitatrice

    return np.array([dtheta, domega])
```

### Signification de chaque terme

| Terme                        | Formule                       | Signification physique                          |
|------------------------------|-------------------------------|-------------------------------------------------|
| Rappel gravitationnel        | `−(g/L)·sin(θ)`              | Force qui ramène le pendule à l'équilibre       |
| Frottement turbulent         | `−(k/m)·\|ω\|·ω`            | Résistance de l'air (proportionnelle à ω²)      |
| Force excitatrice            | `+(F0/mL)·cos(ω_exc·t)`      | Moteur qui pousse la nacelle périodiquement     |

### Remarque importante

- Le terme `sin(θ)` rend l'équation **non-linéaire** → pas de solution analytique exacte → nécessite une méthode numérique
- Pour petits angles (θ < 15°) : `sin(θ) ≈ θ` → équation linéarisée → solution analytique possible

---

## 2. Solveur Runge-Kutta 4

### Principe

La méthode RK4 intègre numériquement une équation différentielle en calculant **4 estimations de la pente** sur l'intervalle [tᵢ, tᵢ + dt] et en les combinant en une moyenne pondérée.

```
k1 ──► pente au début de l'intervalle
k2 ──► pente au milieu (estimée avec k1)
k3 ──► pente au milieu (estimée avec k2, plus précis)
k4 ──► pente à la fin de l'intervalle

y[i+1] = y[i] + (dt/6) · (k1 + 2·k2 + 2·k3 + k4)
```

Les poids sont : **1/6, 2/6, 2/6, 1/6** — les pentes du milieu comptent double.

### Code Python

```python
def runge_kutta_4(f, y0, t, args):
    n  = len(t)
    y  = np.zeros((n, len(y0)))
    y[0] = y0
    dt = t[1] - t[0]

    for i in range(n - 1):
        k1 = f(t[i],          y[i],              *args)
        k2 = f(t[i] + dt/2,   y[i] + dt/2 * k1,  *args)
        k3 = f(t[i] + dt/2,   y[i] + dt/2 * k2,  *args)
        k4 = f(t[i] + dt,     y[i] + dt   * k3,   *args)
        y[i+1] = y[i] + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    return y
```

### Comparaison avec Euler

| Méthode         | Ordre | Erreur locale | Nb évaluations | Avantage                    |
|-----------------|-------|---------------|----------------|-----------------------------|
| Euler explicite | 1     | O(dt²)        | 1 par pas      | Simple                      |
| RK4             | 4     | O(dt⁵)        | 4 par pas      | Très précis, stable         |

> ✅ Pour ce projet, RK4 avec `dt = 0.01 s` donne des résultats très proches de la réalité physique.

---

## 3. Paramètres physiques de base

```python
# ── Constantes physiques ────────────────────────────────────────────
g         = 9.81    # Pesanteur terrestre          (m/s²)
L         = 10.0    # Longueur du bras de la nacelle (m)
m         = 500.0   # Masse nacelle + passagers      (kg)
k_turb    = 10.0    # Coefficient frottement turbulent (kg/m)
F0        = 5000.0  # Amplitude de la force excitatrice (N)
omega_exc = 1.0     # Pulsation de la force excitatrice (rad/s)

# ── Discrétisation temporelle ───────────────────────────────────────
t_max = 30.0              # Durée totale de simulation (s)
dt    = 0.01              # Pas de temps (s)
t     = np.arange(0, t_max, dt)   # Vecteur temps

# ── Conditions initiales ────────────────────────────────────────────
theta0 = np.pi / 3   # Angle initial = 60° (en radians)
omega0 = 0.0         # Vitesse angulaire initiale (rad/s)
y0     = [theta0, omega0]
```

### Grandeurs dérivées importantes

```
Pulsation propre  :  ω₀ = √(g/L) = √(9.81/10) ≈ 0.9905 rad/s
Période propre    :  T₀ = 2π/ω₀ ≈ 6.34 s
Fréquence propre  :  f₀ = 1/T₀  ≈ 0.158 Hz
```

> ⚠️ La résonance se produit quand `ω_exc ≈ ω₀ ≈ 0.99 rad/s` (Cas 3 uniquement)

---

## 4. Cas 1 — Pendule libre

### Condition physique
- Aucun frottement : `k = 0`
- Aucune excitation : `F0 = 0`
- Oscillations libres, **non amorties**

### Code Python

```python
# Variation de l'angle initial θ₀ : 30°, 60°, 90°
angles_initiaux = [np.pi/6, np.pi/3, np.pi/2]

for theta_init in angles_initiaux:
    y_sim = runge_kutta_4(f_pendule, [theta_init, 0.0], t,
                          args=(g, L, 0.0, m, 0.0, omega_exc))
    # y_sim[:,0] = θ(t)  │  y_sim[:,1] = ω(t)
```

### Résultats observés

| Angle initial θ₀ | Comportement                                               |
|------------------|------------------------------------------------------------|
| 30° (petit)      | Oscillations quasi-sinusoïdales (proche de la linéarisation) |
| 60° (moyen)      | Oscillations légèrement asymétriques                       |
| 90° (grand)      | Oscillations très non-linéaires, période plus longue       |

### Graphiques produits
1. **θ(t)** — Évolution de l'angle au cours du temps
2. **Portrait de phase (θ, ω)** — Ellipse fermée = oscillation périodique conservée

---

## 5. Cas 2 — Frottement fluide turbulent

### Condition physique
- Frottement **turbulent** actif : `k > 0` (régime turbulent → force ∝ ω²)
- Aucune excitation : `F0 = 0`
- Les oscillations **s'amortissent** progressivement

### Code Python

```python
# ── Influence du coefficient de frottement k ──────────────────────
coeffs_k = [0.0, 5.0, 10.0, 50.0]    # kg/m
for k in coeffs_k:
    y_sim = runge_kutta_4(f_pendule, y0, t,
                          args=(g, L, k, m, 0.0, omega_exc))

# ── Influence de la masse m ───────────────────────────────────────
masses = [200.0, 500.0, 1000.0, 2000.0]    # kg
for masse in masses:
    y_sim = runge_kutta_4(f_pendule, y0, t,
                          args=(g, L, k_turb, masse, 0.0, omega_exc))

# ── Influence de la longueur L ────────────────────────────────────
longueurs = [5.0, 10.0, 15.0, 20.0]    # m
for longueur in longueurs:
    y_sim = runge_kutta_4(f_pendule, y0, t,
                          args=(g, longueur, k_turb, m, 0.0, omega_exc))
```

### Résultats observés

| Paramètre varié | Effet sur l'oscillation                                         |
|-----------------|-----------------------------------------------------------------|
| **k augmente**  | Amortissement plus rapide, pendule revient à 0° plus vite       |
| **m augmente**  | Amortissement plus lent (l'inertie résiste mieux au frottement) |
| **L augmente**  | Période plus longue, ω₀ = √(g/L) diminue                       |

### Portrait de phase — Cas 2
La trajectoire dans (θ, ω) est une **spirale convergeant vers (0, 0)** : le pendule perd de l'énergie à chaque oscillation.

---

## 6. Cas 3 — Frottement + Force d'excitation

### Condition physique
- Frottement turbulent : `k > 0`
- Force excitatrice active : `F0 > 0`
- Équation complète : `F = F0·cos(ω_exc·t)`
- **Résonance possible** si `ω_exc ≈ ω₀ = √(g/L)`

### Code Python

```python
# ── Influence de l'amplitude F0 ───────────────────────────────────
amplitudes_F0 = [0.0, 2000.0, 5000.0, 10000.0]    # N
for F0_var in amplitudes_F0:
    y_sim = runge_kutta_4(f_pendule, y0, t,
                          args=(g, L, k_turb, m, F0_var, omega_exc))

# ── Influence de la pulsation d'excitation ω_exc ─────────────────
omega_propre = np.sqrt(g / L)    # ≈ 0.9905 rad/s

pulsations = [0.5, 1.0, np.sqrt(g/L), 2.0]   # inclut la résonance
for omega_var in pulsations:
    y_sim = runge_kutta_4(f_pendule, y0, t,
                          args=(g, L, k_turb, m, F0, omega_var))

# ── Comparaison des 3 cas (même conditions initiales) ─────────────
y_cas1 = runge_kutta_4(f_pendule, y0, t, args=(g, L, 0.0,    m, 0.0, omega_exc))
y_cas2 = runge_kutta_4(f_pendule, y0, t, args=(g, L, k_turb, m, 0.0, omega_exc))
y_cas3 = runge_kutta_4(f_pendule, y0, t, args=(g, L, k_turb, m, F0,  omega_exc))
```

### Phénomène de résonance

```
Si ω_exc = ω₀ = √(g/L) ≈ 0.99 rad/s :
   → La force excitatrice est en phase avec le mouvement naturel
   → L'amplitude CROÎT de manière importante
   → C'est la RÉSONANCE (dangereux pour une attraction !)
```

### Résultats observés

| F0 (N)    | Comportement                                            |
|-----------|---------------------------------------------------------|
| 0         | Amortissement pur (Cas 2)                               |
| 2 000     | Légère amplification, oscillation entretenue            |
| 5 000     | Oscillation stable de grande amplitude                  |
| 10 000    | Très grande amplitude, risque de dépassement physique   |

| ω_exc (rad/s) | Comportement                                        |
|---------------|-----------------------------------------------------|
| 0.5           | Loin de la résonance → faible amplitude             |
| ≈ 0.99        | **RÉSONANCE** → amplitude maximale                  |
| 2.0           | Au-delà de la résonance → amplitude faible          |

---

## 7. Schéma récapitulatif

```
                    ACTIVITÉ 3 — PENDULE
                    =====================

  PHYSIQUE                           CODE
  ────────                           ────

  Équation du mouvement          →   f_pendule(t, y, g, L, k, m, F0, ω_exc)
  (2e loi de Newton)

  Intégration numérique          →   runge_kutta_4(f, y0, t, args)
  (Runge-Kutta 4)

  Résultats                      →   sol[:,0] = θ(t)   sol[:,1] = ω(t)

  Visualisation                  →   matplotlib (θ(t), ω(t), phase, comparaison)


  CAS 1 : k = 0,  F0 = 0        →   Pendule libre, oscillation non amortie
  CAS 2 : k > 0,  F0 = 0        →   Frottement turbulent, amortissement
  CAS 3 : k > 0,  F0 > 0        →   Excitation + frottement, résonance possible


  PARAMÈTRE CLÉ : ω₀ = √(g/L)
  ─────────────────────────────
  Pulsation propre du pendule.
  Si ω_exc = ω₀  →  RÉSONANCE (Cas 3)
```

---

## Fichiers du projet

| Fichier                              | Rôle                                              |
|--------------------------------------|---------------------------------------------------|
| `activite3_pendule.py`               | Simulation statique — génère 3 figures PNG        |
| `activite3_pendule_interactif.py`    | Simulation interactive — sliders matplotlib       |
| `cas1_pendule_libre.png`             | Résultat graphique Cas 1                          |
| `cas2_frottement_turbulent.png`      | Résultat graphique Cas 2                          |
| `cas3_excitation.png`                | Résultat graphique Cas 3                          |
| `ANALYSE_ACTIVITE3_PENDULE.md`       | Ce fichier — documentation des parties importantes|

---

*ECE Paris — TP Simulation Numérique — Activité 3*
