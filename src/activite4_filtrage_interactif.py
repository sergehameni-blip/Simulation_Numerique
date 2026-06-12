import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')  # Force le backend Qt5 pour Spyder
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import random

# =============================================================================
# ACTIVITÉ 4 — Modélisation d'un Filtre RC (VERSION INTERACTIVE)
# ECE Paris — TP Simulation Numérique avec Python
# =============================================================================


def euler_explicite_rc(E_signal, t, R, C):
    """
    Méthode d'Euler explicite pour résoudre le circuit RC série.
    Equation : dUc/dt = (E(t) - Uc) / (R*C)
    """
    n = len(t)
    Uc = np.zeros(n)
    Uc[0] = 0.0  # Condensateur déchargé à t=0
    dt = t[1] - t[0]
    tau = R * C
    
    for i in range(n - 1):
        dUc_dt = (E_signal[i] - Uc[i]) / tau
        Uc[i + 1] = Uc[i] + dt * dUc_dt
        
    return Uc


def simulate_filter(R1, C1, R2, C2, freq_signal, amp_signal, noise_level, t_max=0.05):
    """
    Simule le filtrage RC avec deux filtres différents.
    """
    dt = 1e-5
    t = np.arange(0, t_max, dt)
    
    # Signal utile (sinusoïdal)
    signal_propre = amp_signal * np.sin(2 * np.pi * freq_signal * t)
    
    # Bruit
    bruit = np.random.normal(0, noise_level, len(t))
    E_t = signal_propre + bruit
    
    # Filtrage avec deux configurations
    Uc1 = euler_explicite_rc(E_t, t, R1, C1)
    Uc2 = euler_explicite_rc(E_t, t, R2, C2)
    
    # Fréquences de coupure
    fc1 = 1.0 / (2 * np.pi * R1 * C1)
    fc2 = 1.0 / (2 * np.pi * R2 * C2)
    
    return t, signal_propre, E_t, Uc1, Uc2, fc1, fc2


def create_interactive_filter():
    """
    Crée une fenêtre interactive avec sliders pour le filtre RC.
    """
    
    # Paramètres par défaut
    R1_init = 1000.0
    C1_init = 1e-6
    R2_init = 10000.0
    C2_init = 1e-6
    freq_init = 50.0
    amp_init = 5.0
    noise_init = 1.0
    
    # Création de la figure
    fig = plt.figure(figsize=(14, 10))
    fig.suptitle('Simulation Interactive du Filtre RC - Faites varier les paramètres', 
                 fontsize=14, fontweight='bold')
    
    # Graphique 1 : Signal d'entrée perturbé
    ax_input = plt.subplot(3, 2, 1)
    ax_input.set_xlabel('Temps (s)')
    ax_input.set_ylabel('Tension (V)')
    ax_input.set_title('Signal d\'entrée E(t) perturbé')
    ax_input.grid(True, alpha=0.3)
    line_input, = ax_input.plot([], [], 'k-', linewidth=1, alpha=0.5, label='E(t) bruité')
    line_clean, = ax_input.plot([], [], 'b--', linewidth=2, label='Signal idéal')
    ax_input.legend(loc='upper right')
    
    # Graphique 2 : Signal filtré (Filtre 1)
    ax_filter1 = plt.subplot(3, 2, 2)
    ax_filter1.set_xlabel('Temps (s)')
    ax_filter1.set_ylabel('Tension (V)')
    ax_filter1.set_title('Signal filtré - Filtre 1')
    ax_filter1.grid(True, alpha=0.3)
    line_filter1_input, = ax_filter1.plot([], [], 'k-', linewidth=0.8, alpha=0.5, label='E(t) bruité')
    line_filter1_out, = ax_filter1.plot([], [], 'g-', linewidth=2, label='Uc1(t)')
    ax_filter1.legend(loc='upper right')
    
    # Graphique 3 : Signal filtré (Filtre 2)
    ax_filter2 = plt.subplot(3, 2, 3)
    ax_filter2.set_xlabel('Temps (s)')
    ax_filter2.set_ylabel('Tension (V)')
    ax_filter2.set_title('Signal filtré - Filtre 2')
    ax_filter2.grid(True, alpha=0.3)
    line_filter2_input, = ax_filter2.plot([], [], 'k-', linewidth=0.8, alpha=0.5, label='E(t) bruité')
    line_filter2_out, = ax_filter2.plot([], [], 'r-', linewidth=2, label='Uc2(t)')
    ax_filter2.legend(loc='upper right')
    
    # Graphique 4 : Comparaison des sorties
    ax_compare = plt.subplot(3, 2, 4)
    ax_compare.set_xlabel('Temps (s)')
    ax_compare.set_ylabel('Tension (V)')
    ax_compare.set_title('Comparaison des deux filtres')
    ax_compare.grid(True, alpha=0.3)
    line_comp_f1, = ax_compare.plot([], [], 'g-', linewidth=2, label='Filtre 1')
    line_comp_f2, = ax_compare.plot([], [], 'r-', linewidth=2, label='Filtre 2')
    ax_compare.legend(loc='upper right')
    
    # Graphique 5 & 6 : Paramètres
    ax_params1 = plt.subplot(3, 2, 5)
    ax_params1.axis('off')
    text_params1 = ax_params1.text(0.05, 0.95, '', transform=ax_params1.transAxes, 
                                   fontsize=9, verticalalignment='top', family='monospace')
    
    ax_params2 = plt.subplot(3, 2, 6)
    ax_params2.axis('off')
    text_params2 = ax_params2.text(0.05, 0.95, '', transform=ax_params2.transAxes, 
                                   fontsize=9, verticalalignment='top', family='monospace')
    
    # Ajustement de l'espace pour les sliders
    plt.subplots_adjust(bottom=0.45, left=0.1, right=0.95)
    
    # Création des sliders
    slider_R1 = Slider(plt.axes([0.2, 0.38, 0.6, 0.02]), 'R1 (Ω)', 100, 100000, valinit=R1_init, valstep=100)
    slider_C1 = Slider(plt.axes([0.2, 0.34, 0.6, 0.02]), 'C1 (F)', 1e-7, 1e-4, valinit=C1_init)
    slider_R2 = Slider(plt.axes([0.2, 0.30, 0.6, 0.02]), 'R2 (Ω)', 100, 100000, valinit=R2_init, valstep=100)
    slider_C2 = Slider(plt.axes([0.2, 0.26, 0.6, 0.02]), 'C2 (F)', 1e-7, 1e-4, valinit=C2_init)
    slider_freq = Slider(plt.axes([0.2, 0.22, 0.6, 0.02]), 'Freq signal (Hz)', 10, 500, valinit=freq_init, valstep=10)
    slider_amp = Slider(plt.axes([0.2, 0.18, 0.6, 0.02]), 'Amplitude (V)', 1, 20, valinit=amp_init)
    slider_noise = Slider(plt.axes([0.2, 0.14, 0.6, 0.02]), 'Niveau de bruit (V)', 0.1, 5, valinit=noise_init)
    
    def update(val):
        """Mise à jour quand un slider est modifié."""
        R1 = slider_R1.val
        C1 = slider_C1.val
        R2 = slider_R2.val
        C2 = slider_C2.val
        freq = slider_freq.val
        amp = slider_amp.val
        noise = slider_noise.val
        
        # Lancer la simulation
        t, signal_propre, E_t, Uc1, Uc2, fc1, fc2 = simulate_filter(
            R1, C1, R2, C2, freq, amp, noise
        )
        
        t_ms = t * 1000  # Convertir en ms pour meilleure lisibilité
        
        # Mettre à jour le signal d'entrée
        ax_input.set_xlim(0, t_ms[-1])
        ax_input.set_ylim(min(E_t) - 1, max(E_t) + 1)
        line_input.set_data(t_ms, E_t)
        line_clean.set_data(t_ms, signal_propre)
        
        # Mettre à jour le filtre 1
        ax_filter1.set_xlim(0, t_ms[-1])
        ax_filter1.set_ylim(min(E_t) - 1, max(E_t) + 1)
        line_filter1_input.set_data(t_ms, E_t)
        line_filter1_out.set_data(t_ms, Uc1)
        
        # Mettre à jour le filtre 2
        ax_filter2.set_xlim(0, t_ms[-1])
        ax_filter2.set_ylim(min(E_t) - 1, max(E_t) + 1)
        line_filter2_input.set_data(t_ms, E_t)
        line_filter2_out.set_data(t_ms, Uc2)
        
        # Comparaison
        ax_compare.set_xlim(0, t_ms[-1])
        ax_compare.set_ylim(min(min(Uc1), min(Uc2)) - 0.5, max(max(Uc1), max(Uc2)) + 0.5)
        line_comp_f1.set_data(t_ms, Uc1)
        line_comp_f2.set_data(t_ms, Uc2)
        
        # Afficher les paramètres du Filtre 1
        tau1 = R1 * C1
        params1_text = f"""FILTRE 1:

R1        = {R1:.0f} Ω
C1        = {C1*1e6:.2f} µF
τ = R1×C1 = {tau1*1e6:.2f} µs
fc1       = {fc1:.1f} Hz

Atténuation à 50 Hz:
-20*log10(√(1+(50/fc1)²))
= {-20*np.log10(np.sqrt(1+(50/fc1)**2)):.2f} dB"""
        
        text_params1.set_text(params1_text)
        
        # Afficher les paramètres du Filtre 2
        tau2 = R2 * C2
        params2_text = f"""FILTRE 2:

R2        = {R2:.0f} Ω
C2        = {C2*1e6:.2f} µF
τ = R2×C2 = {tau2*1e6:.2f} µs
fc2       = {fc2:.1f} Hz

Signal d'entrée:
Freq utile = {freq} Hz
Amplitude  = {amp} V
Bruit      = {noise:.2f} V (rms)

τ1/τ2 = {tau1/tau2:.2f}"""
        
        text_params2.set_text(params2_text)
        
        fig.canvas.draw_idle()
    
    # Connecter les sliders
    slider_R1.on_changed(update)
    slider_C1.on_changed(update)
    slider_R2.on_changed(update)
    slider_C2.on_changed(update)
    slider_freq.on_changed(update)
    slider_amp.on_changed(update)
    slider_noise.on_changed(update)
    
    # Simulation initiale
    update(None)
    
    # Forcer l'affichage et mettre la fenêtre au premier plan
    plt.get_current_fig_manager().window.raise_()
    plt.show(block=False)
    plt.tight_layout()
    print("\n✅ Fenêtre interactive ouverte !")
    print("   Vous pouvez maintenant utiliser les sliders pour modifier les paramètres.")
    
    # Garder la fenêtre active
    plt.show()


if __name__ == "__main__":
    print("="*70)
    print("SIMULATION INTERACTIVE DU FILTRE RC")
    print("="*70)
    print("\n📊 La fenêtre interactive va s'ouvrir...")
    print("   • Utilisez les sliders pour varier les paramètres")
    print("   • Comparez l'effet de deux filtres différents")
    print("   • Observez l'atténuation à différentes fréquences")
    print("\n")
    
    create_interactive_filter()
