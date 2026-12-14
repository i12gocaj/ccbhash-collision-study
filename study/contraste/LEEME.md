# Verificación de las secciones 4, 5 y 6 de CCBHash 1.5

La revisión usa los archivos conservados en el paquete completo 1.5. No vuelve a compilar ni a desensamblar. Evalúa de nuevo las observaciones guardadas y contrasta sus medidas con las tablas, las curvas y los ficheros de pares. Se emplean los reductores del código original de CCBHash para reconstruir las características desde las capturas. El recuento y los contrastes se implementan aparte de los del estudio.

En un entorno con Python 3.12 y las dependencias de `study/requirements-review.txt`, ejecutar desde este directorio lo siguiente.

```sh
python -B comprobar.py /ruta/al/paquete_1.5
```

La ruta debe apuntar a la carpeta que contiene `study`, `references`, `ccbhash-src` y `output`. La comprobación coteja los JSON entregados sin escribir sobre los datos. Exige coincidencia exacta de enteros y cadenas y tolerancia absoluta de 10⁻¹² para resultados de coma flotante. Cada programa se puede ejecutar por separado con el mismo argumento.

| Programa | Objeto de comprobación |
| --- | --- |
| `evaluar.py` | Capturas de las 1.280 rutinas, las 818.560 parejas, las 202 filas de métricas y los valores de la figura 3. Produce el contenido de `compiled.json`. |
| `controles.py` | Cuatro controles, dos extracciones propias, sensibilidad a destinos CFG externos, JSON de referencia y datos de la figura 4. |
| `ocurrencias.py` | Bytes de los ficheros PE y ELF, direcciones repetidas, memoria marcada para ejecución y sensibilidades adicionales. |
| `redondeo.py` | Comparación de la API original, centésimas enteras y resultados con tolerancia en los cuatro binarios. |
| `dominios.py` | Reconstrucción de los cinco dominios, bits de salida, primera repetición, Monte Carlo, intervalos numéricos, testigos, estratos y datos de las figuras 1 y 2. |
| `contraste_discreto.py` | Cotas deterministas para el valor p de la distancia discreta respecto al modelo ideal. |
| `grafos.py` | Isomorfismo del subgrafo alcanzable en los grafos de llamadas sintéticos de cuatro vértices. |

Las referencias a las figuras 1 a 5 de la tabla siguen la numeración de la 1.4.1. Esas cinco figuras se conservan en el suplemento de la 1.5. La figura nueva se contrasta por separado.

## Precisiones de interpretación

Las 243.363 filas de texto corresponden a 243.353 cadenas distintas en la unión de los dominios. Una cadena aparece en operaciones y argumentos, y nueve en CFG y grafos de llamadas. El recuento original elimina duplicados dentro de cada dominio. La prueba de cada bit se refiere a los textos distintos de su dominio.

La comparación Monte Carlo usa 2.000 réplicas. El programa adicional `contraste_discreto.py` calcula la probabilidad de obtener una distancia igual o mayor que la observada bajo 200 tiempos de primera repetición independientes de una fuente uniforme de 65.536 valores. Es la distribución ideal sin censura. El recuento de búsquedas aún sin repetición después del paso t, condicionado a u búsquedas que seguían activas tras t−1, tiene distribución binomial con u ensayos y probabilidad de supervivencia (65.537−t)/65.536. Se propagan únicamente estados cuya distancia de la referencia sigue estrictamente por debajo de la observada. Se calculan las fronteras con enteros y se redondean las probabilidades hacia fuera a 50 decimales. En el paso 2.700 la masa descartada acota por abajo la probabilidad buscada. La masa de trayectorias que no han cruzado la frontera y ya han terminado permite acotarla por arriba restándola de uno. Se valida el cálculo por enumeración de 563 muestras con dominios pequeños. La probabilidad resultante se redondea a 0,341730. El valor Monte Carlo publicado, 0,330835, es una estimación con error estándar aproximado de 0,01052. Bajo ese mismo modelo, la probabilidad de agotar 10.000 extracciones en alguna búsqueda sin repetición es, por la cota de la unión y la desigualdad 1−x ≤ exp(−x), como máximo 200 exp(−10.000 × 9.999 / 131.072), menor que 10⁻³²⁹. No hubo censura observada.

Las comprobaciones de grafos, las cotas del contraste, la comparación de redondeos y la sensibilidad a direcciones y segmentos son posteriores al protocolo. No constituyen réplicas externas. Los cambios de denominador en los controles son análisis de sensibilidad que conservan las firmas ya calculadas. Los datos no determinan por sí mismos qué operaciones se ejecutan realmente ni la equivalencia de las funciones de los binarios públicos.
