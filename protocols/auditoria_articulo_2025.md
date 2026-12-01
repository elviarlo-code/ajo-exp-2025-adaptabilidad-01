# Auditoría inicial del artículo de ajo 2025

## Diseño y trazabilidad

La base [por parcela](../data/processed/parcelas_cuantitativas.csv) coincide con el [registro de diseño](../data/raw/diseno_experimental.csv) en la identificación, el bloque, el cultivar, el área y el número de plantas consignado. Contiene 24 parcelas, con una parcela de cada uno de los seis cultivares en cada uno de los cuatro bloques. El área consignada es de 3 m² por parcela. La [base biométrica procesada](../data/processed/biometria_con_calibre.csv) contiene 240 registros, diez por parcela, sin claves parcela–planta duplicadas.

Se verificaron las sumas de peso de la submuestra, la suma comercial de los bulbos clasificados con calibre ≥ 5, el peso del [resto cosechado](../data/raw/rend_extra_muestra_coma.csv) y la reproducción de ambos rendimientos. El rendimiento total usa el peso observado de la submuestra más el peso del resto cosechado. El comercial estima el peso comercial del resto usando la proporción comercial en peso de la submuestra. Ambos se expresan en t/ha y se dividen por el área registrada antes de convertir unidades. La definición de campo del área útil y la correspondencia del calibre con el protocolo se deben cotejar con la [Ficha 10](FICHA_10_AJO_2025.pdf) y el registro de cosecha.

## Inclusión de Ajo Santeño

T5 corresponde a Ajo Santeño, parcelas 101, 206, 302 y 405. Las cuatro tienen diez bulbos muestreados y peso del resto cosechado. Los 40 registros biométricos indican 140 días después de la siembra, frente a 172 días en los otros cultivares. El [archivo de 20 parcelas](../data/processed/parcelas_cuantitativas_sin_T5.csv) coincide con la base completa después de filtrar T5. El responsable del ensayo confirmó que Santeño alcanzó el criterio de madurez previsto a los 140 días y los demás cultivares a los 172 días. Se adoptan las 24 parcelas como conjunto principal para comparar el desempeño a la madurez de cada cultivar. La diferencia de 32 días se reportará como duración observada del ciclo. El responsable del ensayo confirmó que la decisión de cosecha se basó en observar que los dientes del bulbo estaban formados y diferenciados entre sí.

## Sensibilidad del ANOVA a la inclusión de Santeño

Se recalculó el efecto global de cultivar con el modelo aditivo `respuesta ~ bloque + cultivar`, usando una observación por parcela. Los grados de libertad del efecto y del error fueron 5 y 15 para seis cultivares y 4 y 12 para cinco cultivares.

| Variable | p con seis cultivares | p con cinco cultivares |
|---|---:|---:|
| Rendimiento total | 0,012273 | 0,230080 |
| Rendimiento comercial estimado | 0,013372 | 0,109385 |
| Peso medio de bulbo | 0,000780 | 0,000426 |
| Ancho de bulbo | 0,001929 | 0,000623 |
| Longitud de bulbo | 0,000040 | 0,000716 |

La conclusión global sobre rendimiento cambia al incluir T5. Santeño promedió 5,29 t/ha de rendimiento total y 4,71 t/ha de rendimiento comercial estimado. INIA 104 Blanco registró 8,82 y 8,68 t/ha, respectivamente. 

## Implicaciones para el manuscrito

- Usar la parcela como unidad experimental y las diez plantas como submuestra.
- Distinguir rendimiento total observado y rendimiento comercial estimado.
- Actualizar la sección 2.4. El manuscrito indica que no se hicieron comparaciones múltiples y el repositorio contiene una salida de Tukey calculada sin incorporar el bloque. Los contrastes finales deben provenir del modelo en bloques.
- Indicar en Métodos que cada cultivar se cosechó al observar dientes formados y diferenciados en el bulbo.

## Contrastes del análisis principal

El script `python scripts/analisis_articulo_2025.py` recalcula el ANOVA y los contrastes de Tukey desde el error residual del modelo en bloques. La comparación INIA 104 Blanco menos Ajo Santeño dio 3,53 t/ha en rendimiento total (IC simultáneo del 95 % de 0,86 a 6,19; p ajustado = 0,0068) y 3,97 t/ha en rendimiento comercial estimado (IC de 0,66 a 7,27; p ajustado = 0,0146). Santeño alcanzó la madurez 32 días antes en esta campaña. El script incluye Shapiro–Wilk como diagnóstico orientativo. 

## Diagnóstico gráfico de residuos

La [figura de diagnóstico](../results/diagnostico_residuos_2025.svg) reúne gráficos de residuos frente a valores ajustados y gráficos Q–Q para las cinco variables. En ambos rendimientos no se aprecia un patrón claro de curvatura o embudo. El rendimiento comercial estimado muestra un residuo negativo más apartado y la longitud de bulbo presenta una desviación más visible de la recta Q–Q. Con 24 parcelas, estos gráficos permiten detectar señales evidentes y la revisión tiene alcance diagnóstico.

Para reproducir la figura, ejecutar desde la raíz del repositorio:

```bash
python scripts/analisis_articulo_2025.py --diagnostics results/diagnostico_residuos_2025.svg
```
