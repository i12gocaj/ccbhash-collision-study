# Métodos y datos complementarios · CCBHash 1.5

[Informe](ESTUDIO_CCBHASH.md) · [Guía de reproducción](../docs/REPRODUCCION.md) · [Análisis de la 1.5](../study/ampliacion/LEEME.md)

## 1 y 2. Criterios de comparación

Los artículos de los autores [1, 2] motivan la búsqueda de código similar. Ross y colaboradores [3, 4] agrupan coincidencias para relacionarlas con etiquetas de archivo. Bucci y colaboradores [5–7] estudian la recuperación entre compilaciones con filtros de procedencia, duplicados y disponibilidad. Sus métricas responden a otras preguntas. La bibliografía del informe y el [registro de lectura](../study/results/literature/) separan los antecedentes de los resultados propios.

Un vector bruto contiene seis textos y siete números. Dos firmas coinciden exactamente si los seis resúmenes y los siete códigos de intervalo coinciden componente a componente. El formato de salida de la implementación es un diccionario. La capacidad nominal de 128 bits no describe el tamaño de su JSON.

La extracción recupera las variables de `afvj` cuando faltan en `afij` y conserva el campo `kind`. El algoritmo solo cuenta las clases `arg` y `var`. En 353 y 356 funciones de control, respectivamente, también hay entradas `reg` que quedan fuera. Las conversiones se detallan en [compat.py](../study/compat.py).

## 3. Rutinas de control

Los 256 ejecutables distintos comparten el nombre recuperado `entry0`. La entrada se recibe en ECX y el resultado se toma de EAX. Se decodifican los bytes, se comprueba la fórmula y se verifican los dos caminos de los ejemplos condicionales. Como 3 es impar, multiplicar por 3 es invertible módulo 2³². Con entrada uniforme las 256 rutinas tienen la misma distribución de salida aunque sus retornos difieran para la misma entrada.

Las siete rutinas adicionales incluyen el caso base reutilizado. Las cinco comparaciones seleccionadas se contrastaron con dos configuraciones de radare2, tres tamaños de resumen y 224 emulaciones en total.

| Cambio evaluado | Retornos o propiedad comprobada | Resultado |
| --- | --- | --- |
| Intercambiar multiplicación y resta | 3x−1 frente a 3x−5 | Firma completa igual |
| Cambiar una suma por una resta sin cambiar el conjunto de tipos | 3x−1 frente a 3x−3 | Firma completa igual |
| Comparar las dos variantes anteriores | 3x−5 frente a 3x−3 | Firma completa igual |
| Invertir `je` y `jne` | Retornos 1 y 2 intercambiados para toda entrada | Firma completa igual |
| Añadir un NOP: 41 frente a 42 instrucciones | Mismo retorno 3x−1 | Firma completa igual |

En el caso condicional, para entrada cero los retornos son 1 y 2. Para las demás entradas se intercambian. El campo de operaciones recoge tipos distintos y descarta orden y frecuencia. El resultado depende de la representación obtenida en estos ejemplos.

## 4. Dominios de los componentes

Los grafos de flujo admiten cuatro vértices con cero, uno o dos destinos distintos por vértice. Cada uno tiene once opciones y se obtienen 14.641 grafos. Para llamadas se enumeran 65.536 grafos dirigidos de cuatro vértices etiquetados con lazos, raíz 0 y destinos ordenados por índice. Resultan 32.114 textos. Al comparar solo la parte alcanzable, hasta isomorfismo que fija la raíz e ignora el orden de los destinos, hay 6.898 estructuras. Ningún texto reúne dos estructuras distintas en ese dominio. En 6.704 estructuras aparecen varias representaciones.

El resumen de tipos de variables locales usa la misma transformación que el de argumentos. Se conservaron ejemplos propios sin duplicar el dominio. Los 18 ejemplos de compresión con los demás atributos fijos son vectores construidos. Se desconoce si todos corresponden a programas realizables.

![Frecuencias por componente](figures/partial_collisions.png)

Bajo independencia y uniformidad, para N textos y b bits la esperanza de pares es N(N − 1)/(2 × 2ᵇ). La probabilidad de que no haya repetición hasta el texto n es el producto de (1 − j/65.536) desde j = 1 hasta n − 1 para 16 bits. Las 200 búsquedas de nombres terminaron antes de 10.000 textos. Media 323,695, mínimo 10 y máximo 878. Las colas se calcularon en doble precisión y se tuvieron en cuenta los empates en la distribución discreta.

![Primera repetición de nombres](figures/birthday_cdf.png)

En 661 de 2.000 réplicas la distancia fue al menos la observada (0,064584). Con corrección Monte Carlo, p = 662/2.001 ≈ 0,331 y error estándar aproximado 0,011. Para los 80 contrastes binomiales de equilibrio de bits, el mínimo p ajustado por Holm fue 0,562604. El [contraste discreto](../study/contraste/LEEME.md) obtiene 0,341730 bajo el modelo ideal, dentro del orden del error de simulación. Ambos análisis son exploratorios. No rechazar la referencia al 5 % no establece independencia ni uniformidad fuera de los dominios ensayados.

| Cantidad | Códigos posibles | Saturación desde |
| --- | --- | --- |
| Número de instrucciones | 256 | 996 |
| Llamadas entrantes | 16 | 43 |
| Llamadas salientes | 16 | 28 |
| Variables y argumentos | 16 | 28 |
| Complejidad ciclomática | 16 | 31 |
| Número de bloques | 16 | 51 |
| Marco de pila | 16 | 620 |

Se contrastaron las fronteras por ambos lados y se guardaron 278 ejemplos de números distintos en un mismo intervalo. A partir de la última frontera todas las comparaciones de umbral resultan verdaderas, lo que cubre también los enteros superiores a 10.000.

Los ensayos de concentración usaron un control con textos y cantidades pseudoaleatorios y seis grupos con las siete cantidades fijas y de cero a cinco textos compartidos. Cada grupo contiene 20.000 vectores. En el último se obtuvieron 17.203 firmas y 2.507 grupos repetidos, de hasta cinco entradas. El control con dos bytes tampoco produjo colisiones completas. En los seis grupos con números fijos no hubo ninguna al utilizar cuatro u ocho bytes.

## 5. Compilación y puntuación

Usamos aritmética sin signo y accesos locales volátiles. Clang 19.1.7 de Zig 0.14.1 produjo objetos para x86-64, ARM32, AArch64 y RISC-V64 con O0, O1, O2, O3 y Os. Capstone decodifica los símbolos y se propagan pares (a, b) que representan ax + b módulo 2³². Se comprueban lecturas inicializadas, marcos de pila, escalados y operaciones modeladas. Una operación no contemplada detiene la prueba. Cada expresión terminó en (3, 3c − 1) módulo 2³². La conclusión presupone decodificación correcta y semántica de las operaciones modeladas. Unicorn contrastó 16 entradas por función.

De las 818.560 parejas, 817.408 difieren en bytes. Las que cruzan calibración y evaluación se excluyeron de ambas mediciones. Ninguno de los 806.400 pares de constantes diferentes de la familia completa compartió los trece componentes.

| Regla en evaluación | Aceptados de 6.080 equivalentes | Aceptados de 198.400 diferentes |
| --- | --- | --- |
| Umbral 0,58 original | 3.776 | 88.288 |
| Umbral 0,58 sin nombre | 2.528 | 88.288 |
| Solo igualdad del digest del nombre | 3.936 | 6 |
| Igualdad de los trece componentes | 672 | 0 |
| Igualdad de los otros doce | 672 | 30.752 |

De los 672 pares equivalentes con firma igual, 576 tienen bytes idénticos y 96 difieren en bytes. En los seis pares de constantes diferentes con el mismo resumen del nombre, el nombre recuperado coincidía literalmente. El nombre de fuente sigue el patrón `case_XX`. Ignorar su aportación al comparar no equivale a volver a extraer los atributos de binarios sin símbolos.

Al quitar el nombre se requieren 58 de 99 puntos porque 0,58 × 99 = 57,42. La mejor exactitud equilibrada sobre los cortes enteros de 0 a 99 fue 50 % en ambos grupos. Al retirar las parejas de bytes idénticos quedan 3.200 positivos aceptados de 5.504 (58,14 %) con la puntuación completa.

| Arquitecturas en evaluación | Equivalentes aceptados / total | Diferentes aceptados / total |
| --- | --- | --- |
| Misma arquitectura | 1.280 / 1.280 | 49.600 / 49.600 |
| Arquitecturas distintas | 2.496 / 4.800 | 38.688 / 148.800 |

![Curva de evaluación con el umbral de calibración](figures/compiled_roc.png)

## 6. Controles de extracción

Con radare2 5.8.8 y 6.0.4 WASI se detectaron 645 y 649 registros. Se descartaron 177 en ambos casos. Los dos registros excluidos como pareja de igual código son dos funciones de libpng. Las 48.750 y 45.535 operaciones cotejadas corresponden a 48.692 y 45.477 posiciones iniciales por archivo y dirección. Que los bytes estén presentes no garantiza que todas las operaciones sean ejecutables.

Las coincidencias completas se dan entre rutinas llamadas `entry.init0` y entre las llamadas `entry.fini0`. En cada configuración se añaden tres coincidencias del nombre tras comprimir. Cada una aporta 0,01. Una pareja puede reunir varios componentes cuantizados. Sumar sus recuentos duplicaría observaciones.

![Distribución de las puntuaciones por procedencia en 5.8.8](figures/corpus_score_tail.png)

La escala vertical logarítmica omite los ceros. En 5.8.8 hay 63.712 pares internos y 45.565 externos. Alcanzan 0,90 respectivamente 255 y tres. En 6.0.4 son 64.769 y 46.386, con 249 y tres que alcanzan el corte.

- Se contaron 54 destinos externos en 41 funciones y 114 en 44. Al retirarlas quedan 90.950 y 91.377 pares.
- Al retirar por separado cuatro registros con posiciones repetidas y otro con operaciones fuera de segmentos ejecutables quedan 106.952 y 108.810 pares.
- En la captura del benchmark se pueden reconstruir 224 de 649 funciones. Reaparecen las dos parejas aunque sus grafos difieren de las extracciones propias. No se acumulan como réplicas independientes.

## 7. Depósito y claves de igualdad

El inventario cubre seis arquitecturas, ocho combinaciones de compilador y versión y cinco niveles de optimización. Se vinculan función y variables por perfil y dirección. Se cotejaron 1.298 conversiones de destinos de grafos y 2.659 entradas de variables. Las firmas se calculan desde los metadatos de radare2 6.0.4. No se importan las firmas precalculadas del benchmark.

El subconjunto evaluable aporta 26.093.618.966.701 pares entre las filas reconstruidas. Hay 26.093.606.574.499 pares con código recuperado distinto. Para las claves de código, descripción inicial y descripción agrupada se emplea SHA-256. La igualdad de esas claves se usa como referencia, sin comparar directamente cada cadena. La firma final se compara byte a byte.

| Nivel de comparación | Representaciones distintas | Pares iguales | Pares con código diferente |
| --- | --- | --- | --- |
| Vector bruto (SHA-256) | 4.663.106 | 30.538.415 | 24.860.645 |
| Después de cuantizar (SHA-256) | 4.577.923 | 31.202.521 | 25.451.630 |
| Firma con digests de 2 bytes | 4.577.773 | 31.203.109 | 25.452.152 |
| Firma con digests de 4 bytes | 4.577.923 | 31.202.521 | 25.451.630 |
| Firma con digests de 8 bytes | 4.577.923 | 31.202.521 | 25.451.630 |

Cada grupo de descripciones iniciales queda dentro de un solo grupo tras cuantizar. Lo mismo se comprueba entre la cuantización y cada longitud de resumen. Con cuatro y ocho bytes además coincide el número de grupos con el de la etapa anterior. Se deduce la igualdad de las particiones en esta muestra. No se presupone que los tres tamaños estén anidados.

| Unidad de recuento | Cantidad |
| --- | --- |
| Pares con el mismo proyecto y nombre | 24.383.639 |
| Pares internos de ClamAV | 18.956.557 |
| Registros con al menos una pareja de código distinto y firma igual | 3.105.981 |
| Registros con alguna pareja adicional al comprimir | 419 |
| Registros que solo tienen esas parejas al comprimir | 177 |

Las dos primeras filas cuentan pares de código distinto. Las demás cuentan registros únicos. La compresión de dos bytes añade el 0,00205 % de los pares. En 314 de los 522 difiere el nombre. Hay 373.693 pares con al menos un aviso, incluidos cinco de los 522 añadidos por compresión. El término «internos» en la fila de ClamAV se refiere al proyecto completo y puede abarcar varios binarios.

![Registros completos por proyecto](figures/large_projects.png)

La versión en C del recorrido de llamadas conserva la cola de visita. Al revisitar un nodo ya se emitieron sus aristas. Actualizar su identificador sin repetir ese trabajo conserva la salida. Se realizaron 66.476 comparaciones y cinco casos dirigidos adicionales. Los recuentos en SQL y NumPy coinciden. Se cotejaron 50.568.518 cantidades. El recorrido portable reconstruye hasta los tres primeros casos válidos por perfil. Es una selección determinista.

## 8. Grafos y comparación

Al ordenar direcciones hexadecimales como texto, desplazar 0x10, 0xf0 y 0x100 en 0x1000 cambia su orden relativo. Intercambiar los destinos de salto y continuación en el ejemplo guardado conserva la descripción del grafo. En las llamadas, la reasignación de identificadores también depende del recorrido.

El comparador se contrastó con 2.016 parejas de semilla fija y controles de empates, dirección y reutilización. Los 35 grupos de pruebas de la interfaz cubren también Unicode, persistencia, entradas vacías y excepciones esperadas.

## Inventario de verificaciones de partida

| Campaña | Evidencia de cierre |
| --- | --- |
| Siete cantidades e intervalos | 70.007 valores, todas las fronteras, saturación y 278 testigos |
| Compresión textual | 243.363 registros de texto, deduplicados por dominio, digests de 2/4/8 bytes y 18 testigos completos |
| Primera colisión y equilibrio de bits | 200 búsquedas, 2.000 réplicas Monte Carlo y 80 contrastes con Holm |
| Familia aritmética | 256 PE, 8.192 emulaciones y 1.024 llamadas públicas de API |
| Casos adicionales | Siete rutinas, 224 emulaciones y cinco parejas en dos versiones |
| Familia compilada | 1.280 funciones, cuatro arquitecturas, cinco optimizaciones, 20.480 emulaciones y 818.560 parejas |
| Atributos compartidos | Seis estratos, 120.000 vectores distintos y tres tamaños de digest |
| Binarios públicos de control | Dos extracciones completas, bytes cotejados y todos los pares recalculados |
| Depósito público, casos reconstruibles | 5.489 perfiles, 7.224.074 vectores, todos los pares contados y verificación NumPy independiente |
| Equivalencia del acelerador | 66.476 comparaciones con el original, cinco casos dirigidos y controles de esquema |
| Sensibilidad del CFG | Exclusión completa de funciones con destinos externos en ambas versiones |
| Contratos de API | 35 grupos de aserciones y las 8.192 combinaciones del comparador |
| Intérprete original | Paridad del núcleo con Python 3.9.0 y cinco sondas de API |
| Revisión lógica y matemática | Pesos racionales, retornos simbólicos de los PE y refinamiento de todas las particiones |

Las pruebas de la versión 1.5 se detallan aparte en [el protocolo adicional](../study/ampliacion/PLAN.md) y [sus resultados](../study/ampliacion/LEEME.md). Los datos archivados de la repetición anterior están en [la memoria de la 1.4.1](../study/replica/LEEME.md).
