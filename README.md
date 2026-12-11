# Indicador de estrés financiero

Proyecto de Economía Monetaria que evalúa si las variables macroeconómicas rezagadas permiten distinguir meses de turbulencia financiera. La base abarca 234 meses, de enero de 2004 a junio de 2023.

![Probabilidad ajustada y tendencia del indicador histórico](indicador.png)

El indicador histórico se ajusta con toda la muestra utilizable. La serie y su tendencia comienzan en el primer mes con predictores rezagados. El notebook presenta la prueba temporal en un gráfico aparte.

## Diseño y resultados

La etiqueta histórica `Crisis` se basa en el índice de turbulencia de mercado (MTI). El trabajo de clase, inspirado en Cerro y Meloni (2004), combina variaciones del tipo de cambio nominal, las reservas internacionales y las tasas de interés, cada una dividida por su desvío estándar. La definición original identifica 26 meses cuyo MTI supera el valor de un desvío estándar.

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

El script regenera el notebook, la imagen, la vista HTML interactiva y `DatosLogit.xlsx` con las probabilidades ajustadas y la tendencia histórica.

## Diccionario de variables

| Variable | Descripción |
| --- | --- |
| i | Tasa de interés nominal |
| Incremento M3 | Incremento mensual del M3 |
| EMAE | Estimador Mensual de Actividad Económica |
| DF | Déficit fiscal |
| TCR | Tipo de cambio real |
| TCR-M | Tipo de cambio promedio del mes menos su promedio histórico |
| TCR-M-1 | TCR-M en el mes anterior |
| DCC | Déficit de cuenta corriente |
| DCC-1 | Déficit de cuenta corriente del mes anterior |
| IPMP | Índice de precios de las materias primas |
| Imp | Importaciones en millones de dólares |
| Reservas | Reservas brutas del BCRA en millones de dólares |
| Incremento Reservas | Variación porcentual anual de las reservas |
| Res/Imp | Cociente entre reservas e importaciones |
| Deuda ext | Deuda externa en millones de dólares |
