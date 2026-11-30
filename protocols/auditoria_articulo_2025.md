# Auditoría inicial del artículo de ajo 2025

## Diseño y trazabilidad

La base [por parcela](../data/processed/parcelas_cuantitativas.csv) coincide con el [registro de diseño](../data/raw/diseno_experimental.csv) en la identificación, el bloque, el cultivar, el área y el número de plantas consignado. Contiene 24 parcelas, con una parcela de cada uno de los seis cultivares en cada uno de los cuatro bloques. El área consignada es de 3 m² por parcela. La [base biométrica procesada](../data/processed/biometria_con_calibre.csv) contiene 240 registros, diez por parcela, sin claves parcela–planta duplicadas.

Se verificaron las sumas de peso de la submuestra, la suma comercial de los bulbos clasificados con calibre ≥ 5, el peso del [resto cosechado](../data/raw/rend_extra_muestra_coma.csv) y la reproducción de ambos rendimientos. El rendimiento total usa el peso observado de la submuestra más el peso del resto cosechado. El comercial estima el peso comercial del resto usando la proporción comercial en peso de la submuestra. Ambos se expresan en t/ha y se dividen por el área registrada antes de convertir unidades. La definición de campo del área útil y la correspondencia del calibre con el protocolo se deben cotejar con la [Ficha 10](FICHA_10_AJO_2025.pdf) y el registro de cosecha.

## Inclusión de Ajo Santeño

T5 corresponde a Ajo Santeño, parcelas 101, 206, 302 y 405. Las cuatro tienen diez bulbos muestreados y peso del resto cosechado. Los 40 registros biométricos indican 140 días después de la siembra, frente a 172 días en los otros cultivares. El [archivo de 20 parcelas](../data/processed/parcelas_cuantitativas_sin_T5.csv) coincide con la base completa después de filtrar T5. Los archivos tabulares revisados permiten identificar qué se excluyó. El motivo de la exclusión y el criterio de cosecha de Santeño requieren confirmación en el registro de campo.

Si la cosecha a 140 días respondió a la madurez comercial prevista en el protocolo, la comparación principal puede incluir las 24 parcelas y describir el rendimiento a la cosecha de cada cultivar. Si respondió a una incidencia o a un criterio diferente, corresponde documentarlo y delimitar qué variables siguen siendo comparables.

## Sensibilidad del ANOVA a la inclusión de Santeño

Se recalculó el efecto global de cultivar con el modelo aditivo `respuesta ~ bloque + cultivar`, usando una observación por parcela. Los grados de libertad del efecto y del error fueron 5 y 15 para seis cultivares y 4 y 12 para cinco cultivares.

| Variable | p con seis cultivares | p con cinco cultivares |
|---|---:|---:|
| Rendimiento total | 0,012273 | 0,230080 |
| Rendimiento comercial estimado | 0,013372 | 0,109385 |
| Peso medio de bulbo | 0,000780 | 0,000426 |
| Ancho de bulbo | 0,001929 | 0,000623 |
| Longitud de bulbo | 0,000040 | 0,000716 |

La conclusión global sobre rendimiento cambia al incluir T5. Santeño promedió 5,29 t/ha de rendimiento total y 4,71 t/ha de rendimiento comercial estimado. INIA 104 Blanco registró 8,82 y 8,68 t/ha, respectivamente. Para determinar cuáles pares difieren se requieren contrastes ajustados por bloques y comparaciones múltiples. Quedan pendientes los diagnósticos de residuos y la decisión sobre el conjunto principal.

## Implicaciones para el manuscrito

- Usar la parcela como unidad experimental y las diez plantas como submuestra.
- Distinguir rendimiento total observado y rendimiento comercial estimado.
- Actualizar la sección 2.4. El manuscrito indica que no se hicieron comparaciones múltiples y el repositorio contiene una salida de Tukey calculada sin incorporar el bloque. Los contrastes finales deben provenir del modelo en bloques.
- Cotejar el criterio de cosecha y el motivo de exclusión de Santeño antes de cerrar el resumen, las tablas y la conclusión de rendimiento.
