# =============================================================================
# ACTIVITÉ 3 — Simulation Interactive du Pendule
# ECE Paris — TP Simulation Numérique avec Python
# =============================================================================
# Auteur  : Étudiant ECE Paris
# Méthode : Runge-Kutta d'ordre 4 (RK4)
#
# COMMENT LANCER DANS SPYDER :
#   1. Ouvrez ce fichier dans Spyder
#   2. Allez dans : Outils > Préférences > Console IPython
#                   > Graphiques > Backend  →  choisir "Qt5" ou "Automatic"
#   3. Redémarrez la console IPython (clic droit sur la console > Redémarrer)
#   4. Appuyez sur F5 ou cliquez sur "Exécuter"
#   5. La fenêtre interactive apparaît automatiquement
#
# Trois cas étudiés :
#   Cas 1 : Pendule libre — sans frottement, sans excitation (k=0, F0=0)
#   Cas 2 : Frottement fluide turbulent (k > 0, F0=0)
#   Cas 3 : Frottement turbulent + force d'excitation F0·cos(ω_exc·t)
# =============================================================================

import numpy as np
import matplotlib
matplotlib.use('TkAgg')           # Backend TkAgg — fonctionne sans PyQt5
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider, RadioButtons, Button
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────────────────────────────────────
#  PHYSIQUE DU PENDULE
# ─────────────────────────────────────────────────────────────────────────────

def f_pendule(t, y, g, L, k, m, F0, omega_exc):
    """
    Équations différentielles du pendule non-linéaire.

    Équation du mouvement (2e loi de Newton en rotation) :
        m·L² · θ̈ = −m·g·L·sin(θ) − k·L²·|ω|·ω + F0·L·cos(ω_exc·t)

    En divisant par m·L² :
        θ̈ = −(g/L)·sin(θ) − (k/m)·|ω|·ω + (F0/(m·L))·cos(ω_exc·t)

    Paramètres
    ----------
    t        : float  – temps courant (s)
    y        : array  – état [θ (rad), ω (rad/s)]
    g        : float  – pesanteur (m/s²)
    L        : float  – longueur du bras (m)
    k        : float  – coefficient frottement turbulent (kg/m)
    m        : float  – masse nacelle (kg)
    F0       : float  – amplitude force excitatrice (N)
    omega_exc: float  – pulsation force excitatrice (rad/s)
    """
    theta, omega = y
    dtheta = omega
    domega = (-(g / L) * np.sin(theta)
              - (k / m) * np.abs(omega) * omega
              + (F0 / (m * L)) * np.cos(omega_exc * t))
    return np.array([dtheta, domega])


def runge_kutta_4(f, y0, t_arr, args):
    """
    Intégrateur Runge-Kutta d'ordre 4.

    Paramètres
    ----------
    f     : fonction – dérivée f(t, y, *args)
    y0    : array    – conditions initiales
    t_arr : array    – vecteur temps
    args  : tuple    – paramètres supplémentaires

    Retourne
    --------
    y : array (N×2)  – trajectoire [θ(t), ω(t)]
    """
    n  = len(t_arr)
    y  = np.zeros((n, 2))
    y[0] = y0
    dt = t_arr[1] - t_arr[0]
    for i in range(n - 1):
        k1 = f(t_arr[i],        y[i],            *args)
        k2 = f(t_arr[i] + dt/2, y[i] + dt/2*k1,  *args)
        k3 = f(t_arr[i] + dt/2, y[i] + dt/2*k2,  *args)
        k4 = f(t_arr[i] + dt,   y[i] + dt*k3,    *args)
        y[i+1] = y[i] + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
    return y


def simuler(g, L, m, k, F0, omega_exc, theta0_deg, t_max, dt=0.01):
    """
    Lance la simulation RK4 et retourne (t, theta_deg, omega, theta_rad).
    """
    theta0 = np.radians(theta0_deg)
    t = np.arange(0, t_max + dt, dt)
    y0 = np.array([theta0, 0.0])
    args = (g, L, k, m, F0, omega_exc)
    sol = runge_kutta_4(f_pendule, y0, t, args)
    theta_rad = sol[:, 0]
    omega     = sol[:, 1]
    theta_deg = np.degrees(theta_rad)
    return t, theta_deg, omega, theta_rad


# ─────────────────────────────────────────────────────────────────────────────
#  PARAMÈTRES PAR DÉFAUT
# ─────────────────────────────────────────────────────────────────────────────

DEFAULTS = dict(
    g         = 9.81,    # Pesanteur (m/s²)
    L         = 10.0,    # Longueur du bras (m)
    m         = 500.0,   # Masse nacelle + passagers (kg)
    k         = 10.0,    # Coefficient de frottement turbulent (kg/m)
    F0        = 5000.0,  # Amplitude force excitatrice (N)
    omega_exc = 1.0,     # Pulsation force excitatrice (rad/s)
    theta0    = 60.0,    # Angle initial (°)
    t_max     = 30.0,    # Durée simulation (s)
)

# Cas courant : 1 = libre, 2 = frottement, 3 = excitation
cas_courant = [1]


# ─────────────────────────────────────────────────────────────────────────────
#  CONSTRUCTION DE L'INTERFACE
# ─────────────────────────────────────────────────────────────────────────────

# Couleurs
BG_COLOR    = '#0d1117'    # Fond noir-bleu profond
PANEL_COLOR = '#161b22'    # Panneaux légèrement plus clairs
ACCENT1     = '#58a6ff'    # Bleu vif (Cas 1)
ACCENT2     = '#f0883e'    # Orange (Cas 2)
ACCENT3     = '#ff7b72'    # Rouge-rose (Cas 3)
GRID_COLOR  = '#30363d'    # Gris grille
TEXT_COLOR  = '#c9d1d9'    # Texte principal
TITLE_COLOR = '#ffffff'    # Blanc pour les titres
SLIDER_CLR  = '#21262d'    # Fond slider

CAS_COLORS  = {1: ACCENT1, 2: ACCENT2, 3: ACCENT3}
CAS_LABELS  = {
    1: 'Cas 1 — Pendule libre (k=0, F₀=0)',
    2: 'Cas 2 — Frottement turbulent (k>0, F₀=0)',
    3: 'Cas 3 — Frottement + Excitation F₀·cos(ω·t)',
}

fig = plt.figure(figsize=(17, 10), facecolor=BG_COLOR)
fig.canvas.manager.set_window_title('Simulation Interactive — Pendule — Activité 3')

# ── Titre principal ──────────────────────────────────────────────────────────
fig.text(0.5, 0.975,
         'SIMULATION INTERACTIVE DU PENDULE  ·  Activité 3 — ECE Paris',
         ha='center', va='top',
         fontsize=15, fontweight='bold', color=TITLE_COLOR,
         fontfamily='DejaVu Sans')
fig.text(0.5, 0.955,
         'Méthode Runge-Kutta 4  ·  Faites varier les paramètres avec les sliders',
         ha='center', va='top',
         fontsize=9, color='#8b949e')

# ── GridSpec principal ───────────────────────────────────────────────────────
#  Colonnes :  [graphes 65%]  [pendule animé 20%]  [paramètres 15%]
gs_main = gridspec.GridSpec(
    3, 3,
    left=0.06, right=0.98,
    top=0.92,  bottom=0.35,
    hspace=0.45, wspace=0.35,
    width_ratios=[1.0, 1.0, 0.75]
)

ax_theta = fig.add_subplot(gs_main[0, 0], facecolor=PANEL_COLOR)
ax_omega = fig.add_subplot(gs_main[0, 1], facecolor=PANEL_COLOR)
ax_phase = fig.add_subplot(gs_main[1, 0], facecolor=PANEL_COLOR)
ax_comp  = fig.add_subplot(gs_main[1, 1], facecolor=PANEL_COLOR)
ax_pend  = fig.add_subplot(gs_main[:, 2],  facecolor=PANEL_COLOR, aspect='equal')
ax_info  = fig.add_subplot(gs_main[2, :2], facecolor=PANEL_COLOR)

# ── Style commun des axes ────────────────────────────────────────────────────
def style_ax(ax, title, xlabel, ylabel):
    ax.set_facecolor(PANEL_COLOR)
    ax.set_title(title,  color=TEXT_COLOR,  fontsize=9,  pad=6)
    ax.set_xlabel(xlabel, color='#8b949e', fontsize=8)
    ax.set_ylabel(ylabel, color='#8b949e', fontsize=8)
    ax.tick_params(colors='#8b949e', labelsize=7)
    ax.spines[:].set_color(GRID_COLOR)
    ax.grid(True, color=GRID_COLOR, linewidth=0.5, alpha=0.7)

style_ax(ax_theta, 'Angle θ(t)', 'Temps (s)', 'θ (°)')
style_ax(ax_omega, 'Vitesse angulaire ω(t)', 'Temps (s)', 'ω (rad/s)')
style_ax(ax_phase, 'Portrait de phase  θ–ω', 'θ (rad)', 'ω (rad/s)')
style_ax(ax_comp,  'Comparaison des 3 cas', 'Temps (s)', 'θ (°)')

ax_pend.set_xlim(-1.3, 1.3)
ax_pend.set_ylim(-1.3, 0.25)
ax_pend.set_facecolor(PANEL_COLOR)
ax_pend.tick_params(colors='#8b949e', labelsize=7)
ax_pend.spines[:].set_color(GRID_COLOR)
ax_pend.set_title('Pendule (vue normalisée)', color=TEXT_COLOR, fontsize=9, pad=6)
ax_pend.set_aspect('equal')
ax_pend.set_xticks([])
ax_pend.set_yticks([])

ax_info.axis('off')

# ── Éléments graphiques initiaux ─────────────────────────────────────────────
line_theta, = ax_theta.plot([], [], color=ACCENT1, lw=1.8, label='θ(t)')
line_omega, = ax_omega.plot([], [], color=ACCENT2, lw=1.8, label='ω(t)')
line_phase, = ax_phase.plot([], [], color=ACCENT3, lw=1.2, alpha=0.9)
line_c1,    = ax_comp.plot([], [], color=ACCENT1, lw=1.5, ls='--',  label='Cas 1')
line_c2,    = ax_comp.plot([], [], color=ACCENT2, lw=1.5, ls='-.',  label='Cas 2')
line_c3,    = ax_comp.plot([], [], color=ACCENT3, lw=1.5, ls='-',   label='Cas 3')
ax_comp.legend(fontsize=7, facecolor=PANEL_COLOR, labelcolor=TEXT_COLOR,
               edgecolor=GRID_COLOR, loc='upper right')

# ── Pendule animé ─────────────────────────────────────────────────────────────
pivot_x, pivot_y = 0.0, 0.0
(bras_line,)  = ax_pend.plot([], [], color='#8b949e', lw=2.5)
bob_circle    = plt.Circle((0, -1), 0.1, color=ACCENT1, zorder=5)
ax_pend.add_patch(bob_circle)
pivot_dot     = plt.Circle((pivot_x, pivot_y), 0.04, color=TEXT_COLOR, zorder=6)
ax_pend.add_patch(pivot_dot)
angle_arc     = patches.Arc((0, 0), 0.5, 0.5, angle=90,
                             theta1=0, theta2=0,
                             color='#f0883e', lw=1.5)
ax_pend.add_patch(angle_arc)
theta_text    = ax_pend.text(0.05, 0.05, '', color=TEXT_COLOR, fontsize=9,
                              ha='center', va='center',
                              transform=ax_pend.transAxes)

# ── Zone d'information textuelle ──────────────────────────────────────────────
info_text = ax_info.text(0.02, 0.95, '',
                          transform=ax_info.transAxes,
                          fontsize=8.5, va='top', ha='left',
                          color=TEXT_COLOR, fontfamily='monospace',
                          linespacing=1.6)

# ─────────────────────────────────────────────────────────────────────────────
#  SLIDERS
# ─────────────────────────────────────────────────────────────────────────────

SLIDER_H    = 0.022
SLIDER_X    = 0.12
SLIDER_W    = 0.55
LABEL_COLOR = TEXT_COLOR

def make_slider(bottom, label, vmin, vmax, vinit, step=None):
    ax_sl = fig.add_axes([SLIDER_X, bottom, SLIDER_W, SLIDER_H],
                          facecolor=SLIDER_CLR)
    sl = Slider(ax_sl, label, vmin, vmax, valinit=vinit,
                color=ACCENT1, track_color=GRID_COLOR)
    if step is not None:
        sl.valstep = step
    sl.label.set_color(LABEL_COLOR)
    sl.label.set_fontsize(8.5)
    sl.valtext.set_color(ACCENT1)
    sl.valtext.set_fontsize(8.5)
    return sl

sl_g      = make_slider(0.295, 'g  pesanteur (m/s²)', 1.0,  20.0, DEFAULTS['g'])
sl_L      = make_slider(0.265, 'L  longueur bras (m)', 1.0,  25.0, DEFAULTS['L'])
sl_m      = make_slider(0.235, 'm  masse (kg)',       50.0, 2000., DEFAULTS['m'])
sl_k      = make_slider(0.205, 'k  frottement (kg/m)',0.0,  100.0, DEFAULTS['k'])
sl_F0     = make_slider(0.175, 'F₀ amplitude (N)',    0.0, 20000., DEFAULTS['F0'])
sl_omega  = make_slider(0.145, 'ω_exc  (rad/s)',      0.1,   8.0,  DEFAULTS['omega_exc'])
sl_theta0 = make_slider(0.115, 'θ₀  angle initial (°)', 1.0, 179.0, DEFAULTS['theta0'])
sl_tmax   = make_slider(0.085, 't_max  durée (s)',     5.0, 120.0, DEFAULTS['t_max'], step=5)

# ── Labels séparateurs ────────────────────────────────────────────────────────
fig.text(SLIDER_X - 0.005, 0.322, '── PARAMÈTRES PHYSIQUES ──────────────────',
         fontsize=7.5, color='#8b949e')

# ─────────────────────────────────────────────────────────────────────────────
#  BOUTONS RADIO — Sélection du cas
# ─────────────────────────────────────────────────────────────────────────────

ax_radio = fig.add_axes([0.70, 0.085, 0.27, 0.22], facecolor=PANEL_COLOR)
ax_radio.spines[:].set_color(GRID_COLOR)

radio = RadioButtons(
    ax_radio,
    labels=('Cas 1 — Libre\n(k=0, F₀=0)',
            'Cas 2 — Frottement\n(k>0, F₀=0)',
            'Cas 3 — Frottement + Excitation\nF = F₀·cos(ω·t)'),
    active=0,
    activecolor=ACCENT1
)
for lbl in radio.labels:
    lbl.set_fontsize(7.5)
    lbl.set_color(TEXT_COLOR)
ax_radio.set_title('Sélection du CAS', color=TEXT_COLOR, fontsize=8, pad=4)

# ── Bouton RESET ──────────────────────────────────────────────────────────────
ax_reset = fig.add_axes([0.735, 0.048, 0.10, 0.028], facecolor=PANEL_COLOR)
btn_reset = Button(ax_reset, 'Reset', color=GRID_COLOR, hovercolor=ACCENT1)
btn_reset.label.set_color(TEXT_COLOR)
btn_reset.label.set_fontsize(8)


# ─────────────────────────────────────────────────────────────────────────────
#  LOGIQUE DE MISE À JOUR
# ─────────────────────────────────────────────────────────────────────────────

def get_k_F0_for_cas(cas, k_val, F0_val, omega_val):
    """Retourne (k, F0, omega_exc) selon le cas sélectionné."""
    if cas == 1:
        return 0.0, 0.0, omega_val
    elif cas == 2:
        return k_val, 0.0, omega_val
    else:
        return k_val, F0_val, omega_val


def update_pendule_dessin(theta_rad_last):
    """Dessine la position courante du pendule (angle = dernier point de simu)."""
    x_bob = np.sin(theta_rad_last)
    y_bob = -np.cos(theta_rad_last)
    bras_line.set_data([0, x_bob], [0, y_bob])
    bob_circle.set_center((x_bob, y_bob))
    # Mise à jour couleur selon le cas
    bob_circle.set_color(CAS_COLORS[cas_courant[0]])
    theta_text.set_text(f'θ = {np.degrees(theta_rad_last):.1f}°')


def update(val=None):
    """
    Recalcule la simulation et rafraîchit tous les graphiques.
    Appelée à chaque modification d'un slider ou du bouton radio.
    """
    # Lecture des paramètres depuis les sliders
    g         = sl_g.val
    L         = sl_L.val
    m         = sl_m.val
    k_sl      = sl_k.val
    F0_sl     = sl_F0.val
    omega_exc = sl_omega.val
    theta0_d  = sl_theta0.val
    t_max     = sl_tmax.val

    cas = cas_courant[0]
    k_use, F0_use, omega_use = get_k_F0_for_cas(cas, k_sl, F0_sl, omega_exc)

    # ── Simulation principale (cas sélectionné) ───────────────────────────
    t, th_deg, omega_arr, th_rad = simuler(g, L, m, k_use, F0_use,
                                           omega_use, theta0_d, t_max)

    # ── Graphe 1 : θ(t) ──────────────────────────────────────────────────
    line_theta.set_data(t, th_deg)
    line_theta.set_color(CAS_COLORS[cas])
    ax_theta.set_xlim(0, t_max)
    pad_y = max(abs(th_deg.max()), abs(th_deg.min())) * 0.12 + 1
    ax_theta.set_ylim(th_deg.min() - pad_y, th_deg.max() + pad_y)
    ax_theta.set_title(f'Angle θ(t)  —  {CAS_LABELS[cas]}',
                       color=CAS_COLORS[cas], fontsize=8, pad=6)

    # ── Graphe 2 : ω(t) ──────────────────────────────────────────────────
    line_omega.set_data(t, omega_arr)
    line_omega.set_color(CAS_COLORS[cas])
    ax_omega.set_xlim(0, t_max)
    pad_w = max(abs(omega_arr.max()), abs(omega_arr.min())) * 0.12 + 0.1
    ax_omega.set_ylim(omega_arr.min() - pad_w, omega_arr.max() + pad_w)

    # ── Graphe 3 : Portrait de phase (dernière moitié) ────────────────────
    half = len(t) // 2
    line_phase.set_data(th_rad[half:], omega_arr[half:])
    line_phase.set_color(CAS_COLORS[cas])
    ax_phase.set_xlim(th_rad.min() - 0.1, th_rad.max() + 0.1)
    ax_phase.set_ylim(omega_arr.min() - 0.2, omega_arr.max() + 0.2)

    # ── Graphe 4 : Comparaison des 3 cas ─────────────────────────────────
    _, td1, _, _  = simuler(g, L, m, 0.0,   0.0,    omega_exc, theta0_d, t_max)
    _, td2, _, _  = simuler(g, L, m, k_sl,  0.0,    omega_exc, theta0_d, t_max)
    _, td3, _, _  = simuler(g, L, m, k_sl,  F0_sl,  omega_exc, theta0_d, t_max)

    line_c1.set_data(t, td1)
    line_c2.set_data(t, td2)
    line_c3.set_data(t, td3)
    all_vals = np.concatenate([td1, td2, td3])
    pad_c = max(abs(all_vals.max()), abs(all_vals.min())) * 0.12 + 1
    ax_comp.set_xlim(0, t_max)
    ax_comp.set_ylim(all_vals.min() - pad_c, all_vals.max() + pad_c)

    # ── Pendule animé (position finale) ──────────────────────────────────
    update_pendule_dessin(th_rad[-1])

    # ── Zone info ─────────────────────────────────────────────────────────
    omega0_propre = np.sqrt(g / L)
    T_propre      = 2 * np.pi / omega0_propre
    amp_max       = abs(th_deg).max()
    resonance_str = ''
    if cas == 3 and abs(omega_use - omega0_propre) < 0.15:
        resonance_str = '  ⚠ RÉSONANCE APPROCHÉE !'

    info_str = (
        f"  {'─'*90}\n"
        f"  CAS {cas} | g={g:.2f} m/s²  L={L:.2f} m  m={m:.0f} kg  "
        f"k={k_use:.2f} kg/m  F₀={F0_use:.0f} N  ω_exc={omega_use:.3f} rad/s  "
        f"θ₀={theta0_d:.1f}°  t_max={t_max:.0f} s\n"
        f"  Pulsation propre ω₀ = √(g/L) = {omega0_propre:.4f} rad/s  │  "
        f"Période propre T₀ = {T_propre:.3f} s  │  "
        f"Amplitude max = {amp_max:.2f}°{resonance_str}\n"
        f"  {'─'*90}"
    )
    info_text.set_text(info_str)

    fig.canvas.draw_idle()


def on_radio(label):
    """Callback des boutons radio."""
    if 'Cas 1' in label:
        cas_courant[0] = 1
        # Cas 1 : k et F0 n'ont pas d'effet, on le signale visuellement
        sl_k.ax.set_facecolor('#1a1a2e')
        sl_F0.ax.set_facecolor('#1a1a2e')
        sl_omega.ax.set_facecolor('#1a1a2e')
    elif 'Cas 2' in label:
        cas_courant[0] = 2
        sl_k.ax.set_facecolor(SLIDER_CLR)
        sl_F0.ax.set_facecolor('#1a1a2e')
        sl_omega.ax.set_facecolor('#1a1a2e')
    else:
        cas_courant[0] = 3
        sl_k.ax.set_facecolor(SLIDER_CLR)
        sl_F0.ax.set_facecolor(SLIDER_CLR)
        sl_omega.ax.set_facecolor(SLIDER_CLR)
    update()


def on_reset(event):
    """Remet les sliders aux valeurs par défaut."""
    sl_g.set_val(DEFAULTS['g'])
    sl_L.set_val(DEFAULTS['L'])
    sl_m.set_val(DEFAULTS['m'])
    sl_k.set_val(DEFAULTS['k'])
    sl_F0.set_val(DEFAULTS['F0'])
    sl_omega.set_val(DEFAULTS['omega_exc'])
    sl_theta0.set_val(DEFAULTS['theta0'])
    sl_tmax.set_val(DEFAULTS['t_max'])


# ── Connexion des callbacks ───────────────────────────────────────────────────
for sl in [sl_g, sl_L, sl_m, sl_k, sl_F0, sl_omega, sl_theta0, sl_tmax]:
    sl.on_changed(update)

radio.on_clicked(on_radio)
btn_reset.on_clicked(on_reset)


# ─────────────────────────────────────────────────────────────────────────────
#  LANCEMENT INITIAL
# ─────────────────────────────────────────────────────────────────────────────

# Effet : griser les sliders non pertinents pour le Cas 1 initial
sl_k.ax.set_facecolor('#1a1a2e')
sl_F0.ax.set_facecolor('#1a1a2e')
sl_omega.ax.set_facecolor('#1a1a2e')

update()    # Premier tracé

plt.show()


# ─────────────────────────────────────────────────────────────────────────────
#  INSTRUCTIONS CONSOLE
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 65)
print("  SIMULATION INTERACTIVE DU PENDULE  —  Activité 3  —  ECE Paris")
print("=" * 65)
print()
print("  ✅ Fenêtre matplotlib ouverte.")
print()
print("  UTILISATION :")
print("  • Bougez les SLIDERS pour modifier les paramètres en temps réel")
print("  • Sélectionnez le CAS avec les boutons radio (bas-droite)")
print("  • Bouton RESET pour revenir aux valeurs par défaut")
print()
print("  3 CAS ÉTUDIÉS :")
print("   Cas 1 — Pendule libre      : k=0, F₀=0   (oscillations libres)")
print("   Cas 2 — Frottement turbul. : k>0, F₀=0   (amortissement)")
print("   Cas 3 — + Force excitatrice: k>0, F₀>0   (résonance possible)")
print()
print("  RAPPEL pour Spyder :")
print("  Outils > Préférences > Console IPython > Graphiques > Backend = Qt5")
print("=" * 65)
