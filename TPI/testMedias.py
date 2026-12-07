import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

base = pd.read_csv('resultados_base.csv', sep=';', decimal=',')
falla = pd.read_csv('resultados_rotura.csv', sep=';', decimal=',')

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


filas = []
colores_filas = []

for col, nombre in metricas.items():
    m_base = base[col].mean()
    m_falla = falla[col].mean()
    _, p_val = stats.ttest_ind(falla[col], base[col], equal_var=False)

    if col.startswith('util'):
        str_base = f"{m_base * 100:.2f} %"
        str_falla = f"{m_falla * 100:.2f} %"
    else:
        str_base = f"{m_base:.2f}"
        str_falla = f"{m_falla:.2f}"

    var_pct = ((m_falla - m_base) / m_base) * 100
    str_diff = f"{var_pct:+.1f} %"
    str_pval = f"{p_val:.4e}" if p_val < 0.001 else f"{p_val:.4f}"

    if p_val < 0.05:
        conclusion = "Significativa (Rechaza H₀)"
        color_fila = ["#fee2e2"] * 6  # Rojo suave
    else:
        conclusion = "No significativa (No rechaza H₀)"
        color_fila = ["#f8fafc"] * 6  # Gris muy claro

    filas.append([nombre, str_base, str_falla, str_diff, str_pval, conclusion])
    colores_filas.append(color_fila)

# 3. Crear figura y tabla en Matplotlib
fig, ax = plt.subplots(figsize=(12.5, 5.2))
ax.axis('off')

encabezados = [
    "Medida de Desempeño",
    "Media Base",
    "Media Rotura",
    "Variación",
    "p-value",
    "Conclusión (α = 0,05)"
]

tabla = ax.table(
    cellText=filas,
    colLabels=encabezados,
    cellColours=colores_filas,
    colColours=["#1e3a8a"] * 6,
    loc='center',
    cellLoc='center',
    colWidths=[0.30, 0.12, 0.12, 0.10, 0.14, 0.22]
)

# 4. Estilizar fuentes, bordes y alineación
tabla.auto_set_font_size(False)
tabla.set_fontsize(9.5)
tabla.scale(1, 1.8)

for (fila_idx, col_idx), celda in tabla.get_celld().items():
    celda.set_edgecolor("#cbd5e1")
    celda.set_linewidth(0.8)
    if fila_idx == 0:  # Encabezado
        celda.get_text().set_color("white")
        celda.get_text().set_weight("bold")
    else:
        if col_idx == 0:  # Alinear nombres a la izquierda
            celda.get_text().set_ha("left")
        if colores_filas[fila_idx - 1][0] == "#fee2e2":
            celda.get_text().set_color("#991b1b")
        else:
            celda.get_text().set_color("#1e293b")

plt.title(
    "Test de Medias: Escenario Base vs. Rotura Inesperada (n = 100 réplicas)",
    fontsize=13,
    fontweight="bold",
    color="#0f172a",
    pad=12
)

plt.tight_layout()
plt.savefig("tabla_test_medias.png", dpi=300, bbox_inches="tight")  # Guarda imagen lista para el TP
plt.show()