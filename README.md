# Indicador de estrés financiero

Proyecto de Economía Monetaria que evalúa si las variables macroeconómicas rezagadas permiten distinguir meses de turbulencia financiera. La base abarca 234 meses, de enero de 2004 a junio de 2023.

![Probabilidades fuera de muestra, tendencia y meses de crisis](indicador.png)

## Diseño y resultados

La etiqueta histórica `Crisis` se basa en el índice de turbulencia de mercado (MTI), que combina variaciones del tipo de cambio nominal, las reservas internacionales y las tasas de interés. La definición original del proyecto identifica 26 episodios mensuales.

Se ajusta una regresión logística con regularización L2 y predictores rezagados al menos un mes. La imputación y el escalado se ajustan con los 162 meses de entrenamiento. La prueba temporal comprende 71 meses desde agosto de 2017, incluidos 13 episodios de crisis. La referencia usa la tasa de crisis del entrenamiento.

| Modelo | Precisión promedio | ROC AUC | Brier ↓ |
| --- | ---: | ---: | ---: |
| Logit L2 | 0,370 | 0,662 | 0,154 |
| Referencia | 0,183 | 0,500 | 0,160 |

El logit mejora el ordenamiento de los episodios y reduce ligeramente el error cuadrático de las probabilidades. La evaluación es retrospectiva. Las revisiones de la base, los rezagos de publicación y la construcción histórica de la etiqueta limitan su uso como alerta operativa.

## Reproducción

El [notebook ejecutado](Indicador_estres.ipynb) contiene el análisis y el gráfico de Plotly. En Colab podés cargar `Datos Modelo.xlsx` cuando se solicite. En local, desde la carpeta del proyecto, ejecutá:

```powershell
python -m pip install -r requirements.txt
python construir_notebook.py
```

El script regenera el notebook, la imagen, la vista HTML interactiva y `DatosLogit.xlsx` con las probabilidades y la tendencia del período de prueba.
