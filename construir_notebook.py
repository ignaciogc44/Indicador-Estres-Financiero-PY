"""Regenera y ejecuta el notebook del proyecto."""

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
nb = nbf.v4.new_notebook(cells=[
    md("""# Indicador de estrés financiero

¿Qué tan bien distingue un modelo logístico los meses de turbulencia financiera a partir de información de meses anteriores?

El proyecto nació en la materia Economía Monetaria. La etiqueta histórica `Crisis` viene de la base original y se construyó a partir del indicador de turbulencia de mercado (MTI), que combina variaciones del tipo de cambio, las reservas y la tasa de interés."""),
    code("""from pathlib import Path
from io import BytesIO
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import plotly.graph_objects as go
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

archivo = Path('Datos Modelo.xlsx')
if not archivo.is_file():
    try:
        from google.colab import files
    except ImportError:
        raise FileNotFoundError(archivo) from None
    archivo = BytesIO(files.upload()[archivo.name])

datos = pd.read_excel(archivo)
datos['Mes'] = pd.to_datetime(datos['Fecha'], errors='raise').dt.to_period('M')
if datos['Mes'].isna().any() or datos['Mes'].duplicated().any():
    raise ValueError('Se necesita una fecha válida y única por mes.')
datos = datos.set_index('Mes').sort_index()
print(f'{len(datos)} meses en la base, de {datos.index.min()} a {datos.index.max()}.')"""),
    md("""## 1. Diseño de la evaluación

Se reserva el último 30 % del calendario como prueba. Cada probabilidad usa predictores desplazados al menos un mes calendario. Se excluye el MTI, que interviene directamente en la construcción de la etiqueta. Las columnas con rezago incorporado en la base conservan ese rezago adicional.

El logit L2 se ajusta una sola vez con el período inicial. La imputación por mediana y la estandarización se aprenden en entrenamiento. La referencia asigna a cada mes la frecuencia de crisis del entrenamiento."""),
    code("""variables = ['Incremento M3', 'i', 'Incremento EMAE', 'DF', 'TCR-M-1',
             'DCC-1', 'IPMP', 'Incremento Reservas', 'Res/Imp', 'Deuda ext']
calendario = pd.period_range(datos.index.min(), datos.index.max(), freq='M')
mensual = datos.reindex(calendario)
etiqueta = mensual['Crisis']
if not set(etiqueta.dropna().unique()) <= {0, 1}:
    raise ValueError('Crisis debe contener etiquetas binarias.')
predictores = mensual[variables].apply(pd.to_numeric, errors='raise').shift(1)
corte = calendario[int(len(calendario) * 0.70)]
utilizable = etiqueta.notna() & predictores.notna().any(axis=1)
entrena = utilizable & (calendario < corte)
prueba = utilizable & (calendario >= corte)
y_train, y_test = etiqueta[entrena], etiqueta[prueba]
if min(y_train.nunique(), y_test.nunique()) < 2:
    raise ValueError('Ambos períodos deben contener meses de ambas clases.')

modelo = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                       LogisticRegression(C=1.0, max_iter=2000))
modelo.fit(predictores[entrena], y_train)
resultado = pd.DataFrame({'Crisis': y_test,
                          'Logit L2': modelo.predict_proba(predictores[prueba])[:, 1],
                          'Referencia': y_train.mean()})
print(f'Entrenamiento: {len(y_train)} meses, {int(y_train.sum())} crisis.')
print(f'Prueba desde {corte}: {len(y_test)} meses, {int(y_test.sum())} crisis.')"""),
    md("""## 2. Desempeño fuera de muestra

La precisión promedio resume qué tan bien se ordenan los episodios de crisis, que son poco frecuentes. El puntaje de Brier mide el error cuadrático de las probabilidades y cuanto menor sea, mejor. El ROC AUC mide la capacidad de ordenar meses con y sin crisis."""),
    code("""metricas = pd.DataFrame({
    nombre: {'Precisión promedio': average_precision_score(y_test, resultado[nombre]),
             'ROC AUC': roc_auc_score(y_test, resultado[nombre]),
             'Brier': brier_score_loss(y_test, resultado[nombre])}
    for nombre in ['Logit L2', 'Referencia']
}).T
display(metricas.round(3))"""),
    md("""## 3. Serie estimada y tendencia

Los puntos señalan los meses etiquetados como crisis. La tendencia es un promedio exponencial que usa el valor del mes y los anteriores. La línea punteada muestra la probabilidad de referencia."""),
    code("""serie = resultado.reindex(calendario[calendario >= corte])
serie['Tendencia'] = serie['Logit L2'].ewm(span=6, adjust=False).mean().where(
    serie['Logit L2'].notna())
serie.index = serie.index.to_timestamp()
crisis = serie.loc[serie['Crisis'].eq(1)]
tinta, azul, cobre = '#123A46', '#438796', '#A64425'

fig, ax = plt.subplots(figsize=(11, 4.4), dpi=150, layout='constrained')
fig.patch.set_facecolor('#F7F5EF')
ax.set_facecolor('#F7F5EF')
ax.plot(serie.index, serie['Logit L2'], color=azul, lw=1.5, label='Logit L2')
ax.plot(serie.index, serie['Tendencia'], color=tinta, lw=2.5, label='Tendencia')
ax.axhline(y_train.mean(), color='#687677', ls=':', label='Referencia')
ax.scatter(crisis.index, crisis['Logit L2'], color=cobre, edgecolor='white',
           s=44, zorder=4, label='Crisis registrada')
ax.set(title='Estrés financiero | Evaluación histórica', ylabel='Probabilidad estimada',
       ylim=(0, 1))
ax.title.set_position((0, 1))
ax.title.set_ha('left')
ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.grid(axis='y', alpha=.2)
ax.spines[['top', 'right', 'left']].set_visible(False)
ax.legend(loc='upper center', bbox_to_anchor=(.5, -.13), ncol=4, frameon=False)
fig.savefig('indicador.png', facecolor=fig.get_facecolor())
plt.show()

interactivo = go.Figure()
for nombre, color, ancho in [('Logit L2', azul, 2), ('Tendencia', tinta, 3),
                             ('Referencia', '#687677', 1)]:
    interactivo.add_scatter(x=serie.index, y=serie[nombre], name=nombre,
                             mode='lines', line=dict(color=color, width=ancho,
                             dash='dot' if nombre == 'Referencia' else 'solid'),
                             hovertemplate='%{y:.1%}')
interactivo.add_scatter(x=crisis.index, y=crisis['Logit L2'], name='Crisis registrada',
                         mode='markers', marker=dict(color=cobre, size=9),
                         hovertemplate='%{y:.1%}')
interactivo.update_layout(title='Estrés financiero | Período de prueba',
                           template='plotly_white', hovermode='x unified',
                           paper_bgcolor='#F7F5EF', plot_bgcolor='#F7F5EF',
                           height=480, legend=dict(orientation='h', y=1.02, yanchor='bottom'),
                           margin=dict(t=110, l=65, r=25, b=45))
interactivo.update_yaxes(tickformat='.0%', range=[0, 1], title='Probabilidad')
interactivo.update_xaxes(tickformat='%Y', hoverformat='%m/%Y', rangeslider_visible=True)
interactivo.write_html('indicador_interactivo.html', include_plotlyjs='cdn')
interactivo.show(renderer='notebook_connected')
serie.rename(columns={'Logit L2': 'Prediccion'}).rename_axis('Fecha').to_excel('DatosLogit.xlsx')"""),
    md("""## Alcance y limitaciones

La base es histórica y puede contener revisiones. Desplazar los predictores un mes reduce la simultaneidad, pero la disponibilidad efectiva en cada fecha depende del calendario de publicación. La etiqueta se conserva tal como viene del Excel y su umbral histórico podría haberse construido con información de todo el período. La prueba es una evaluación retrospectiva sobre esa etiqueta fija. Para una alerta operativa harían falta datos de cada fecha de publicación, un umbral definido con información disponible en ese momento y más períodos de evaluación."""),
], metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})

if __name__ == '__main__':
    NotebookClient(nb, timeout=180).execute()
    nbf.validate(nb)
    nbf.write(nb, 'Indicador_estres.ipynb')
