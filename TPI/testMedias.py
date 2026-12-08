import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# 1. Cargar los resultados de las simulaciones
base = pd.read_csv('resultados_base.csv', sep=';', decimal=',')
falla = pd.read_csv('resultados_rotura.csv', sep=';', decimal=',')

alfa = 0.05
z_critico = stats.norm.ppf(1 - alfa / 2)  # 1.96

metricas = {
    'wqGuardado':     'Tiempo medio espera en cola (min)',
    'tBotado':        'Tiempo medio de botado (min)',
    'tTotalGuardado': 'Tiempo total de guardado (min)',
    'ascRetenido':    'Tiempo medio ascensor retenido (min)',
    'utilAsc1':       'Utilización Ascensor 1 (%)',
    'utilAsc2':       'Utilización Ascensor 2 (%)',
    'utilGrua1':      'Utilización Grúa 1 (%)',
    'utilGrua2':      'Utilización Grúa 2 (%)',
    'picoCola':       'Pico máximo de embarcaciones en cola'
}

resultados_consola = []
filas_tabla = []
colores_filas = []

for col, nombre in metricas.items():
    x1 = base[col].dropna().to_numpy()
    x2 = falla[col].dropna().to_numpy()
    
    n1, n2 = len(x1), len(x2)
    
    # Ecuación (2): Media, varianza, desvío e IC 95% individual
    x1_bar = np.mean(x1)
    s1_sq = np.var(x1, ddof=1)
    s1 = np.sqrt(s1_sq)
    t_crit_1 = stats.t.ppf(1 - alfa / 2, df=n1 - 1)
    ic1_inf = x1_bar - t_crit_1 * (s1 / np.sqrt(n1))
    ic1_sup = x1_bar + t_crit_1 * (s1 / np.sqrt(n1))
    
    x2_bar = np.mean(x2)
    s2_sq = np.var(x2, ddof=1)
    s2 = np.sqrt(s2_sq)
    t_crit_2 = stats.t.ppf(1 - alfa / 2, df=n2 - 1)
    ic2_inf = x2_bar - t_crit_2 * (s2 / np.sqrt(n2))
    ic2_sup = x2_bar + t_crit_2 * (s2 / np.sqrt(n2))
    
    # Ecuaciones (3) y (4): Estadístico Z
    diferencia = x2_bar - x1_bar
    error_estandar = np.sqrt((s2_sq / n2) + (s1_sq / n1))
    Z = diferencia / error_estandar
    
    # Ecuación (5): Verificación Test t de Welch
    numerador_nu = ((s1_sq / n1) + (s2_sq / n2)) ** 2
    denominador_nu = ((s1_sq / n1) ** 2) / (n1 - 1) + ((s2_sq / n2) ** 2) / (n2 - 1)
    nu = numerador_nu / denominador_nu
    
    t_crit_welch = stats.t.ppf(1 - alfa / 2, df=nu)
    ic_welch_inf = diferencia - t_crit_welch * error_estandar
    ic_welch_sup = diferencia + t_crit_welch * error_estandar
    
    p_value = 2 * stats.t.sf(abs(Z), df=nu)
    
    factor = 100.0 if col.startswith('util') else 1.0
    sufijo = " %" if col.startswith('util') else ""
    var_pct = ((x2_bar - x1_bar) / x1_bar) * 100
    
    if abs(Z) > z_critico and p_value < alfa:
        conclusion = "Significativa (Rechaza H₀)"
        color_fila = ["#fee2e2"] * 8
    else:
        conclusion = "No significativa (No rechaza H₀)"
        color_fila = ["#f8fafc"] * 8

    filas_tabla.append([
        nombre,
        f"{x1_bar * factor:.2f}{sufijo}",
        f"{x2_bar * factor:.2f}{sufijo}",
        f"{var_pct:+.1f} %",
        f"{Z:.2f}",
        f"[{ic_welch_inf * factor:.2f}; {ic_welch_sup * factor:.2f}]{sufijo}",
        f"{p_value:.4e}" if p_value < 0.001 else f"{p_value:.4f}",
        conclusion
    ])
    colores_filas.append(color_fila)

    resultados_consola.append({
        "Metrica": nombre,
        "Media_Base": round(x1_bar * factor, 2),
        "IC95_Base": f"[{ic1_inf * factor:.2f}; {ic1_sup * factor:.2f}]",
        "Media_Rotura": round(x2_bar * factor, 2),
        "IC95_Rotura": f"[{ic2_inf * factor:.2f}; {ic2_sup * factor:.2f}]",
        "Estadistico_Z": round(Z, 2),
        "GL_Welch_nu": round(nu, 2),
        "IC95_Welch_Dif": f"[{ic_welch_inf * factor:.2f}; {ic_welch_sup * factor:.2f}]",
        "p_value": f"{p_value:.4e}" if p_value < 0.001 else f"{p_value:.4f}",
        "Conclusion": conclusion
    })

# 2. Imprimir resultados detallados en consola
df_resultados = pd.DataFrame(resultados_consola)
print(df_resultados.to_string(index=False))

# 3. Mostrar la imagen de la tabla en pantalla (sin guardarla)
fig, ax = plt.subplots(figsize=(15.5, 5.5))
ax.axis('off')

encabezados = [
    "Medida de Desempeño",
    "Media Base",
    "Media Rotura",
    "Variación",
    "Estadístico Z",
    "IC 95% Welch (Dif.)",
    "p-value",
    "Conclusión (α = 0,05)"
]

tabla = ax.table(
    cellText=filas_tabla,
    colLabels=encabezados,
    cellColours=colores_filas,
    colColours=["#1e3a8a"] * 8,
    loc='center',
    cellLoc='center',
    colWidths=[0.24, 0.09, 0.09, 0.08, 0.09, 0.15, 0.10, 0.16]
)

tabla.auto_set_font_size(False)
tabla.set_fontsize(9.0)
tabla.scale(1, 1.8)

for (fila_idx, col_idx), celda in tabla.get_celld().items():
    celda.set_edgecolor("#cbd5e1")
    celda.set_linewidth(0.8)
    if fila_idx == 0:
        celda.get_text().set_color("white")
        celda.get_text().set_weight("bold")
    else:
        if col_idx == 0:
            celda.get_text().set_ha("left")
        if colores_filas[fila_idx - 1][0] == "#fee2e2":
            celda.get_text().set_color("#991b1b")
        else:
            celda.get_text().set_color("#1e293b")

plt.title(
    "Test de Medias (Z y Verificación t de Welch): Escenario Base vs. Rotura (n = 100 réplicas)",
    fontsize=13,
    fontweight="bold",
    color="#0f172a",
    pad=12
)

plt.tight_layout()
plt.show()