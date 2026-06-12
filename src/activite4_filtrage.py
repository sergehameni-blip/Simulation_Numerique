import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider, RadioButtons

# =============================================================================
# ACTIVITÉ 4 — Étude du Circuit RC (Version Minimale Interactive)
# =============================================================================

def euler_rc(E, t, R, C):
    """Résolution par méthode d'Euler explicite de dUc/dt = (E - Uc) / (R*C)"""
    Uc = np.zeros(len(t))
    dt = t[1] - t[0]
    tau = R * C
    for i in range(len(t)-1):
        Uc[i+1] = Uc[i] + dt * (E[i] - Uc[i]) / tau
    return Uc

# --- INTERFACE ---
BG, PNL, ACC = '#0d1117', '#161b22', '#58a6ff'
fig = plt.figure(figsize=(14, 8), facecolor=BG)
fig.canvas.manager.set_window_title('Filtrage RC Interactif')
fig.text(0.5, 0.95, 'SIMULATION INTERACTIVE — Circuit RC', ha='center', color='w', fontsize=14, weight='bold')

gs = gridspec.GridSpec(2, 1, left=0.08, right=0.95, top=0.88, bottom=0.45, hspace=0.3)
ax_plot = fig.add_subplot(gs[0, 0], facecolor=PNL)
ax_info = fig.add_subplot(gs[1, 0], facecolor=PNL)

ax_plot.tick_params(colors='#8b949e')
ax_plot.spines[:].set_color('#30363d')
ax_plot.grid(color='#30363d', alpha=0.5)
ax_plot.set_title("Tensions d'entrée E(t) et de sortie Uc(t)", color='w', fontsize=10)
ax_plot.set_ylabel('Tension (V)', color='#8b949e')
ax_plot.set_xlabel('Temps (s)', color='#8b949e')
ax_info.axis('off')

line_E,  = ax_plot.plot([], [], color='#8b949e', lw=1.5, alpha=0.8, label='E(t) Entrée')
line_Uc, = ax_plot.plot([], [], color=ACC, lw=2.5, label='Uc(t) Sortie')
ax_plot.legend(facecolor=PNL, labelcolor='w', edgecolor='#30363d', loc='upper right')

txt_info = ax_info.text(0.05, 0.5, '', color='w', fontfamily='monospace', va='center', fontsize=12)

# --- SLIDERS & CONTROLES ---
def mk_sl(y, lbl, vmin, vmax, val, fmt='%1.1f'):
    ax = fig.add_axes([0.15, y, 0.45, 0.02], facecolor='#21262d')
    sl = Slider(ax, lbl, vmin, vmax, valinit=val, color=ACC, valfmt=fmt)
    sl.label.set_color('w'); sl.valtext.set_color(ACC)
    return sl

sls = {
    'R':  mk_sl(0.30, 'R (Ω)', 10, 5000, 1000, '%d'),
    'C':  mk_sl(0.26, 'C (µF)', 0.1, 100, 10, '%1.1f'),
    'f':  mk_sl(0.22, 'Fréq (Hz)', 1, 200, 20, '%d'),
    'V':  mk_sl(0.18, 'Amp (V)', 1, 20, 5, '%1.1f'),
    'Br': mk_sl(0.14, 'Bruit (V)', 0, 10, 3.0, '%1.1f'),
    't':  mk_sl(0.10, 'Temps (s)', 0.01, 0.5, 0.2, '%1.2f')
}

radio = RadioButtons(fig.add_axes([0.65, 0.15, 0.30, 0.15], facecolor=PNL),
                     ('Cas 1 : Charge/Décharge (Signal Créneau)', 
                      'Cas 2 : Atténuation passe-bas (Signal Sinus)', 
                      'Cas 3 : Filtrage Haute Fréquence (Sinus + Bruit)'), activecolor=ACC)
for l in radio.labels: l.set_color('w')

cas_actuel = [1]

def maj(*args):
    c = cas_actuel[0]
    R = sls['R'].val
    C = sls['C'].val * 1e-6
    f = sls['f'].val
    V = sls['V'].val
    t_max = sls['t'].val
    bruit = sls['Br'].val if c == 3 else 0
    
    t = np.linspace(0, t_max, 5000)
    
    # Génération du signal selon le cas
    if c == 1:
        E = V * np.sign(np.sin(2 * np.pi * f * t))  # Signal carré
    else:
        E = V * np.sin(2 * np.pi * f * t)           # Signal sinus
        if c == 3:
            E += np.random.normal(0, bruit, len(t)) # Ajout du bruit
            
    # Résolution numérique
    Uc = euler_rc(E, t, R, C)
    
    # Mise à jour graphique
    line_E.set_data(t, E)
    line_Uc.set_data(t, Uc)
    ax_plot.set(xlim=(0, t_max), ylim=(E.min()-1, E.max()+1))
    
    # Textes physiques
    tau = R * C
    fc = 1 / (2 * np.pi * tau) if tau > 0 else float('inf')
    att = 1 / np.sqrt(1 + (f/fc)**2) if fc > 0 else 0
    
    txt_info.set_text(f"CARACTÉRISTIQUES DU FILTRE RC :\n\n"
                      f"  Résistance R      = {R:.0f} Ω\n"
                      f"  Capacité C        = {C*1e6:.1f} µF\n"
                      f"  Constante τ (RC)  = {tau*1000:.1f} ms\n"
                      f"  Fréq. coupure fc  = {fc:.1f} Hz\n\n"
                      f"  Atténuation (G) du signal utile ({f:.0f} Hz) : {att:.2f} (soit {(att)*100:.0f}% du signal passe)")
    fig.canvas.draw_idle()

def on_rad(lbl):
    cas_actuel[0] = 1 if '1' in lbl else (2 if '2' in lbl else 3)
    # Griser le slider de bruit si non pertinent
    sls['Br'].ax.set_facecolor('#21262d' if cas_actuel[0] == 3 else '#1a1a2e')
    maj()

for s in sls.values(): s.on_changed(maj)
radio.on_clicked(on_rad)

# Init
on_rad('1')
plt.show()
