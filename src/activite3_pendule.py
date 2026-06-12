 import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider, RadioButtons, Button
import matplotlib.patches as patches

# =============================================================================
# ACTIVITÉ 3 — Pendule Interactif (Version Minimale)
# =============================================================================

def f_pendule(t, y, g, L, k, m, F0, omega_exc):
    theta, omega = y
    dtheta = omega
    domega = -(g/L)*np.sin(theta) - (k/m)*np.abs(omega)*omega + (F0/(m*L))*np.cos(omega_exc*t)
    return np.array([dtheta, domega])

def runge_kutta_4(f, y0, t, args):
    n = len(t)
    y = np.zeros((n, 2))
    y[0] = y0
    dt = t[1] - t[0]
    for i in range(n - 1):
        k1 = f(t[i],        y[i],            *args)
        k2 = f(t[i] + dt/2, y[i] + dt/2*k1,  *args)
        k3 = f(t[i] + dt/2, y[i] + dt/2*k2,  *args)
        k4 = f(t[i] + dt,   y[i] + dt*k3,    *args)
        y[i+1] = y[i] + (dt/6.0) * (k1 + 2*k2 + 2*k3 + k4)
    return y

def simuler(g, L, m, k, F0, omega_exc, theta0_deg, t_max):
    t = np.arange(0, t_max + 0.01, 0.01)
    sol = runge_kutta_4(f_pendule, [np.radians(theta0_deg), 0], t, (g, L, k, m, F0, omega_exc))
    return t, np.degrees(sol[:, 0]), sol[:, 0]

# --- INTERFACE ---
BG, PNL, ACC = '#0d1117', '#161b22', '#58a6ff'
fig = plt.figure(figsize=(14, 8), facecolor=BG)
fig.canvas.manager.set_window_title('Pendule Interactif')
fig.text(0.5, 0.95, 'SIMULATION INTERACTIVE — Pendule (Angle θ)', ha='center', color='w', fontsize=14, weight='bold')

gs = gridspec.GridSpec(2, 2, left=0.08, right=0.95, top=0.88, bottom=0.45, wspace=0.3, hspace=0.3, width_ratios=[1.5, 1])
ax_th   = fig.add_subplot(gs[0, 0], facecolor=PNL)
ax_info = fig.add_subplot(gs[1, 0], facecolor=PNL)
ax_pend = fig.add_subplot(gs[:, 1], facecolor=PNL, aspect='equal')

for ax in [ax_th, ax_pend]:
    ax.tick_params(colors='#8b949e')
    ax.spines[:].set_color('#30363d')
ax_th.grid(color='#30363d', alpha=0.5)
ax_th.set_title('Angle θ en fonction du temps', color='w', fontsize=10)
ax_th.set_ylabel('Angle θ (°)', color='#8b949e')
ax_info.axis('off')

ax_pend.set(xlim=(-1.2, 1.2), ylim=(-1.2, 0.2))
ax_pend.set_xticks([]); ax_pend.set_yticks([])

line_th, = ax_th.plot([], [], color=ACC, lw=2)
bras,    = ax_pend.plot([], [], color='#8b949e', lw=3)
masse    = plt.Circle((0,-1), 0.1, color=ACC, zorder=5)
ax_pend.add_patch(masse)
ax_pend.add_patch(plt.Circle((0,0), 0.04, color='w', zorder=6))
txt_th   = ax_pend.text(0.05, 0.05, '', color='w', transform=ax_pend.transAxes)
txt_info = ax_info.text(0, 0.5, '', color='w', fontfamily='monospace', va='center')

# --- SLIDERS & CONTROLES ---
def mk_sl(y, lbl, vmin, vmax, val):
    ax = fig.add_axes([0.15, y, 0.5, 0.02], facecolor='#21262d')
    sl = Slider(ax, lbl, vmin, vmax, valinit=val, color=ACC)
    sl.label.set_color('w'); sl.valtext.set_color(ACC)
    return sl

sls = {
    'g': mk_sl(0.30, 'g (m/s²)', 1, 20, 9.81), 'L': mk_sl(0.27, 'L (m)', 1, 20, 10.0),
    'm': mk_sl(0.24, 'm (kg)', 50, 2000, 500), 'k': mk_sl(0.21, 'k (kg/m)', 0, 50, 10),
    'F0':mk_sl(0.18, 'F₀ (N)', 0, 10000, 5000),'w': mk_sl(0.15, 'ω_exc', 0.1, 5, 1.0),
    'th':mk_sl(0.12, 'θ₀ (°)', 1, 179, 60),    't': mk_sl(0.09, 't_max (s)', 5, 100, 30)
}
radio = RadioButtons(fig.add_axes([0.75, 0.12, 0.2, 0.18], facecolor=PNL),
                     ('Cas 1: Libre', 'Cas 2: Frottement', 'Cas 3: Frot+Exc'), activecolor=ACC)
for l in radio.labels: l.set_color('w')

cas_actuel = [1]

def maj(*args):
    c = cas_actuel[0]
    k  = sls['k'].val if c>1 else 0
    f0 = sls['F0'].val if c==3 else 0
    w  = sls['w'].val
    t, th_deg, th_rad = simuler(sls['g'].val, sls['L'].val, sls['m'].val, k, f0, w, sls['th'].val, sls['t'].val)
    
    line_th.set_data(t, th_deg)
    ax_th.set(xlim=(0, sls['t'].val), ylim=(th_deg.min()-5, th_deg.max()+5))
    
    x, y = np.sin(th_rad[-1]), -np.cos(th_rad[-1])
    bras.set_data([0, x], [0, y])
    masse.set_center((x, y))
    txt_th.set_text(f'θ final = {np.degrees(th_rad[-1]):.1f}°')
    
    w0 = np.sqrt(sls['g'].val/sls['L'].val)
    res = ' ⚠️ RÉSONANCE !' if c==3 and abs(w-w0)<0.1 else ''
    txt_info.set_text(f"Pulsation propre ω₀ = {w0:.2f} rad/s\nAmplitude max = {abs(th_deg).max():.1f}°{res}")
    fig.canvas.draw_idle()

def on_rad(lbl):
    cas_actuel[0] = 1 if '1' in lbl else (2 if '2' in lbl else 3)
    maj()

for s in sls.values(): s.on_changed(maj)
radio.on_clicked(on_rad)
maj()
plt.show()
