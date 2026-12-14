# Análisis complementarios de la versión 1.5

Estos análisis son internos, exploratorios y posteriores al protocolo original. Se reutilizan las entradas de la [1.4.1](https://zenodo.org/records/25166848). El [plan de preguntas](PLAN.md) documenta qué se pretendía contrastar. Las observaciones de una misma clase, familia o proyecto comparten información. No se asignan intervalos binomiales a los pares como si fueran ensayos independientes.

## Reproducción

Ejecutar en la raíz de la distribución íntegra tras instalar las dependencias de revisión. El recorrido principal `study/review_saved.py` ya incluye estos cuatro pasos y exige sus referencias. Para una repetición aislada se pueden ejecutar en este orden.

```sh
python study/ampliacion/proyectos.py
python study/ampliacion/contrastar.py
python study/ampliacion/consultas.py
python study/ampliacion/adler.py
```

Al existir las tablas JSON se comparan los resultados con ellas, sin sustituirlas. Para regenerarlas desde cero, usar una copia separada y reservar los archivos de referencia fuera de ella. El orden de perfiles, las versiones de las dependencias y los bytes de las entradas deben corresponder al paquete. Se requiere suficiente memoria para ordenar las columnas completas.

## Composición y cobertura

[proyectos.json](proyectos.json) contiene las causas de exclusión por proyecto, las 28 celdas que se obtienen al combinar sin orden los siete proyectos, los totales y los resultados de retirar uno cada vez. Las diagonales cuentan pares del mismo proyecto, incluidos los cruces entre distintos perfiles. Un perfil identifica un binario en una configuración de compilación. Se asigna el proyecto según el primer elemento de la ruta del perfil. Los contadores que el extractor omite cuando no hay casos se interpretan como cero. Para cada perfil se exige que las cuatro categorías excluyentes sumen el inventario.

Para cada conjunto de registros, el denominador es el número de pares de código recuperado distinto. Primero se cuentan todos los pares posibles y se descuentan las parejas de igual clave de código. Entre los restantes, el numerador cuenta los que comparten los trece componentes. El producto del cociente por un millón expresa la frecuencia observada. La tasa por proyecto incluye solo pares internos de ese proyecto. Promediar las siete tasas da el mismo peso a cada proyecto. Reunir sus numeradores y denominadores pondera por el número de pares elegibles.

- `proyectos.py` coteja los identificadores con los rangos de los perfiles. Ordena por código y por firma y enumera los pares de cada grupo a distancias crecientes. Para el control sin avisos exige cero avisos en ambos registros.
- `contrastar.py` vuelve a leer los identificadores y separa los proyectos sin usar los rangos. Dentro de cada clase, dos proyectos con a y b registros aportan a × b pares. Un único proyecto con a registros aporta a(a − 1)/2. Se restan las coincidencias que comparten también clave de código. Se reconstruyen las tres etapas por diferencias de recuentos y se repite el cálculo tras filtrar las filas con avisos.
- Se contrastan las 28 celdas, el total y las siete exclusiones para cada una de las siete magnitudes. Ambos métodos comparten los datos de partida. La segunda vía comprueba los cálculos, sin certificar la extracción original. Los valores de la figura están en [sensibilidad.csv](../../output/figures/sensibilidad.csv).

## Consultas de la familia compilada

[consultas.json](consultas.json) registra el acierto esperado en primer lugar y las consultas en las que cualquier desempate acierta, ninguno acierta o depende del candidato elegido. Cada consulta tiene peso 1/640. La fracción exacta es la media de equivalentes entre los candidatos empatados en la puntuación máxima. Las tablas del informe redondean los porcentajes a dos decimales, con los empates hacia arriba. La referencia aleatoria elige uniformemente entre todos los candidatos disponibles para cada consulta.

Se contrastan 204.480 pares sin orden del grupo de evaluación con el CSV original. Se verifica la correspondencia de los 640 registros con las expresiones simbólicas de los objetos compilados. Se usan las constantes 32 a 63. Cada fórmula tiene 20 variantes. La fórmula da la etiqueta sin consultar el nombre, aunque las funciones de origen se nombraron a partir de sus constantes. Esta relación limita la validez externa de la búsqueda. Ignorar el peso del nombre en las firmas guardadas mantiene todos los demás componentes. No simula una extracción sin símbolos.

| Candidatas | Cantidad por consulta | Siempre acierta | Depende del empate | Nunca acierta |
| --- | ---: | ---: | ---: | ---: |
| Todas salvo la consulta | 639 | 480 | 0 | 160 |
| Solo con bytes distintos | 636 a 639 | 128 | 0 | 512 |
| Solo de otras arquitecturas | 480 | 512 | 128 | 0 |

La tabla usa los trece componentes. En el tercer caso la expectativa es 129/160. Sin el nombre, los tres resultados esperados son 2.091/120.650, 189/79.375 y 1/32, respectivamente. Búsqueda y aceptación por umbral son evaluaciones distintas. En la primera siempre se devuelve una candidata y ninguna consulta queda sin equivalentes disponibles.

## Retornos en zlib

**Selección.** Se examinaron los registros disponibles de libz 1.2.11 para x86-64 tras consultar qué funciones tenían pares coincidentes. Se eligió `sym.adler32_z` por disponer de una fórmula pública y por tener casos de interés. La muestra depende del nombre recuperado, la disponibilidad de datos y el resultado de la comparación. No es una muestra para estimar la proporción de colisiones equivalentes. Los índices empiezan en cero.

**Origen.** [adler_datos.json](adler_datos.json) deriva de los metadatos de [Bucci, Olukoya y Martínez del Rincón](https://zenodo.org/records/20439493), bajo CC BY 4.0. Se conservan las claves de los 40 registros y se extraen los bytes de las operaciones de las 35 variantes aptas, ordenados por bloque y con direcciones relativas. Se verifican el tamaño y CRC de los 40 miembros y la clave SHA-256 de cada registro frente a las columnas de la 1.4.1. Se usan metadatos extraídos por terceros. No se redistribuyen aquí archivos completos de libz. La función original es obra de Mark Adler, [zlib 1.2.11](https://github.com/madler/zlib/blob/v1.2.11/adler32.c), con [licencia de zlib](https://github.com/madler/zlib/blob/v1.2.11/zlib.h). Estas representaciones parciales son material derivado, separado de la implementación original.

Para reproducir la selección desde el archivo de Bucci, extraer los 40 miembros que corresponden al patrón `zlib/x64-*_libz.so.1.2.11_func-cfg.jsonl`, conservando su carpeta. Desde la raíz de la distribución ejecutar lo siguiente, indicando la carpeta que contiene `zlib`.

```sh
python study/ampliacion/extraer_adler.py /ruta/a/metadatos
```

**Referencia.** Se empieza con a = 1 y b = 0. Por cada byte v se sustituye a por (a + v) módulo 65.521 y luego b por (b + a) módulo 65.521. El resultado es 65.536 × b + a, según [RFC 1950, apartado 2.2](https://www.rfc-editor.org/rfc/rfc1950.html#section-2.2). Se coteja también con `zlib.adler32` de Python. La comprobación de la fórmula no usa etiquetas de similitud.

**Entradas.** Se ensayan la secuencia vacía, todas las de un byte y cuatro patrones a cada una de 18 longitudes, desde 2 hasta 11.105. Los patrones son ceros, bytes de valor 255, secuencia ascendente cíclica y salida determinista de SHAKE-256. Las longitudes y la cadena fija figuran en [adler.py](adler.py). El valor inicial es 1, con memoria de datos válida incluso para longitud cero. Se usa Unicorn 2.1.4, sin ejecución nativa. Se comprueba que la función retorne, que la pila tenga la posición esperada y que coincida todo el valor de retorno. El resultado se refiere a esas condiciones de emulación y a los bytes disponibles.

**Cobertura.** Se descartan antes de emular los registros con operaciones marcadas como ilegibles, interrupción o entrada/salida en los metadatos, o con discontinuidades internas de bloque. La presencia de una marca no demuestra que esa operación sea ejecutable. En esta muestra cinco variantes presentaban operaciones no admitidas. En dos variantes distintas la emulación se interrumpió al llegar al primer mensaje de siete bytes. Se conservan los primeros 265 resultados de cada una y se dejan sin evaluar las 64 entradas restantes. No se atribuye el incidente al programa original.

| Estado | Índices |
| --- | --- |
| Excluidas | 347294, 4728373, 5229994, 5787666, 6187183 |
| Interrumpidas | 32820, 3646855 |
| Primera pareja con código distinto y firma idéntica | 2743922 y 5770691 |
| Segunda pareja con código distinto y firma idéntica | 4732497 y 5770691 |

Se completaron 33 × 329 + 2 × 265 = 11.387 comparaciones de retorno. Las siete parejas con firma idéntica se cuentan entre las 40 variantes, antes de filtrar por emulación. Seis completaron las pruebas por ambos lados. La restante une las dos variantes interrumpidas y comparte la misma clave de código. Las dos parejas de código distinto cubren tres registros, dos claves de código y una firma común. Solo constituyen un ejemplo. [adler.json](adler.json) registra el número de entradas y la huella de las salidas por índice.

## Controles de redacción

[mutaciones.json](mutaciones.json) registra las sustituciones ensayadas sobre copias temporales. En cada caso se cambia solo la primera aparición del fragmento, buscando primero en el manuscrito y luego en el suplemento. Se parte del texto original para cada ensayo. El programa `study/check_manuscript.py` debe aceptar la copia intacta y rechazar la alterada con una aserción. Para evitar confundir una instalación incompleta con un rechazo, se comprobó primero la copia intacta.
