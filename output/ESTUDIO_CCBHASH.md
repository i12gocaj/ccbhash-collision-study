# Estudio de colisiones de CCBHash

Javier González Casares · Revisión 1.5 · 13 de diciembre de 2026

## 1. Qué significa que dos firmas coincidan

**Una firma idéntica no garantiza el mismo retorno.** Lo demostramos con 256 funciones que comparten los trece componentes de CCBHash. Para cualquier entrada común de 32 bits, cada una devuelve un valor distinto.

Una función calcula 3x − 1 y otra calcula 3x + 2. Para x = 1 devuelven 2 y 5. Entre estas dos rutinas cambia una constante que CCBHash deja fuera de la descripción. Cuando llega el momento de comprimir los datos, las dos descripciones ya son iguales.

### ¿Es un error encontrar esa coincidencia?

Depende de qué se esté buscando. Si el objetivo es reunir variantes de una rutina, el parecido puede resultar útil. Si se pretende sustituir una función por otra conservando el retorno, el ejemplo anterior muestra por qué hace falta otra comprobación.

CCBHash se diseñó para buscar código parecido [1, 2]. Otros estudios evalúan la recuperación de funciones o la clasificación de archivos [3–6]. Aquí examinamos una pregunta más concreta. ¿Qué información conserva una firma cuando exigimos que coincidan todos sus componentes?

### Cómo leer los resultados

- **Colisión completa.** Dos entradas distintas tienen los trece componentes iguales. En los datos públicos indicamos cuándo exigimos además que difiera el código recuperado.
- **Coincidencia parcial.** Coinciden algunos componentes, pero no todos. La puntuación de similitud se obtiene sumando los pesos de los componentes iguales.
- **Falso positivo.** La búsqueda acepta una pareja que no cumple el criterio fijado. Por ejemplo, si exigimos el mismo retorno, aceptar las dos funciones anteriores sería un falso positivo.

### Alcance de la revisión

En los 7.224.074 registros públicos evaluables encontramos 25.452.152 pares con firma idéntica y código recuperado distinto. El 97,68 % ya coincidía antes de agrupar cantidades y comprimir textos. La frecuencia varía mucho según los proyectos que se incluyan.

La revisión 1.5 añade tres análisis retrospectivos. Evaluamos búsquedas con empates (p. 7), medimos la influencia de cada proyecto (p. 11) y contrastamos los retornos de una función de zlib (p. 12). Las conclusiones se reúnen en la página 14.

## 2. Cómo se forma y se compara una firma

La implementación estudiada [12] describe una función mediante seis textos y siete cantidades. Llamaremos **descripción inicial** al conjunto de esos trece valores.

Cada texto se resume con BLAKE2b en dos bytes, es decir, 16 bits. Cada cantidad se sustituye por el código del intervalo al que pertenece. Esta agrupación se denomina *cuantización*. Por ejemplo, 41 y 42 instrucciones reciben el mismo código.

| Componente | Representación en la firma original | Peso |
| --- | --- | --- |
| Tipos de operaciones | Resumen de 16 bits | 0,25 |
| Grafo de flujo de control | Resumen de 16 bits | 0,16 |
| Complejidad ciclomática | Uno de 16 códigos | 0,15 |
| Llamadas salientes | Uno de 16 códigos | 0,09 |
| Número de instrucciones | Uno de 256 códigos | 0,07 |
| Grafo de llamadas | Resumen de 16 bits | 0,06 |
| Tipos de argumentos | Resumen de 16 bits | 0,04 |
| Tipos de variables locales | Resumen de 16 bits | 0,04 |
| Número de variables y argumentos | Uno de 16 códigos | 0,04 |
| Número de bloques | Uno de 16 códigos | 0,04 |
| Llamadas entrantes | Uno de 16 códigos | 0,03 |
| Tamaño del marco de pila | Uno de 16 códigos | 0,02 |
| Nombre | Resumen de 16 bits | 0,01 |

### Cómo contamos los pares

Dos funciones con una puntuación de 0,90 pueden parecerse mucho sin compartir la firma completa. Comprobamos la igualdad de los trece valores directamente. Así evitamos que el redondeo de la puntuación decida si hay colisión.

Si tres funciones comparten firma, forman tres pares. Si son cuatro, forman seis. En general, un grupo de k registros aporta k(k − 1)/2 pares sin contar dos veces el mismo cruce. Una sola función puede aparecer en muchos pares.

### Dónde se pierde la diferencia

Para localizar la primera coincidencia, comparamos las descripciones iniciales, después agrupamos las cantidades manteniendo los textos íntegros y por último comprimimos los textos. Este orden permite contar cada par una sola vez. Cuando cambian tanto los textos como los números pueden intervenir los dos pasos.

## 3. Una prueba que cubre todas las entradas

Construimos 256 rutinas de diez instrucciones para x86-64. Solo varía una constante c, desde 0 hasta 255. La función recibe un entero x de 32 bits y conserva solo los últimos 32 bits del resultado. Suponemos una llamada válida y una pila accesible sin interferencias.

**f(x) = 3(x + c) − 1, calculado módulo 2³².**

Para dos constantes distintas c y d, la diferencia de los retornos es 3(c − d) módulo 2³². El término con x se cancela. Antes de reducir, el valor absoluto de la diferencia está entre 3 y 765. Ninguno de esos valores es múltiplo de 2³². Por tanto, las dos rutinas devuelven valores distintos para cualquier entrada común de 32 bits.

### Por qué coinciden las 256 firmas

CCBHash conserva los tipos de operación y omite el valor de esa constante. El nombre recuperado y los demás atributos también coinciden. Ampliar el resumen de cada texto a cuatro u ocho bytes deja intacta la igualdad.

| Resultado de la familia | Valor |
| --- | --- |
| Funciones y ficheros distintos | 256 |
| Descripciones iniciales distintas | 1 |
| Firmas distintas con resúmenes de 2, 4 u 8 bytes | 1 |
| Pares de colisión completa | 32.640 |
| Registros tras descontar uno por firma | 255 |
| Comprobaciones de retorno mediante emulación | 8.192 |

Las 32 entradas ensayadas por rutina sirven para contrastar la ejecución con la fórmula. La demostración algebraica cubre las demás entradas. Una verificación simbólica reconstruye la fórmula a partir de las instrucciones de cada rutina.

**Los 32.640 pares proceden de una sola plantilla.** Contarlos como ensayos independientes exageraría la evidencia sobre su frecuencia.

### ¿Puede coincidir también el retorno?

Sí. En otra pareja, añadir una instrucción que no altera el cálculo cambia el recuento de 41 a 42. Al agrupar ambas cantidades, las firmas coinciden y el retorno se conserva. En cambio, al invertir una condición de salto en otro ejemplo se intercambian los resultados 1 y 2 sin cambiar la firma. El suplemento recoge las cinco comparaciones adicionales.

## 4. Qué aporta la compresión

Dos textos distintos pueden producir el mismo resumen de 16 bits. Para medir ese efecto eliminamos primero los textos repetidos y contamos pares de textos distintos con el mismo resumen. Cada fila de la tabla es un ensayo separado sobre un componente.

| Texto de característica | Textos distintos | Pares con 2 bytes | Pares con 4 bytes | Pares con 8 bytes |
| --- | --- | --- | --- | --- |
| Nombre | 65.536 | 32.960 | 1 | 0 |
| Tipos de operaciones | 65.536 | 32.582 | 0 | 0 |
| Tipos de argumentos | 65.536 | 33.204 | 0 | 0 |
| Grafo de flujo, 4 nodos | 14.641 | 1.622 | 0 | 0 |
| Grafo de llamadas, 4 nodos | 32.114 | 7.910 | 0 | 0 |

En el conjunto de nombres queda un par a cuatro bytes. Esos dos nombres daban valores distintos a dos bytes. BLAKE2b calcula la salida para la longitud solicitada, de modo que una reducción del total puede ir acompañada de coincidencias nuevas.

### Qué esperar por azar

Si cada texto recibiera un valor independiente y uniforme entre 65.536 posibilidades, cada pareja coincidiría con probabilidad 1/65.536. Para 65.536 nombres esperaríamos 32.767,5 pares. El valor observado es próximo a esa referencia. Esto no demuestra que los seis componentes se comporten como sorteos independientes.

En 200 búsquedas de nombres, la mediana hasta la primera repetición fue de 314,5 textos. La referencia uniforme da 302. El suplemento detalla el contraste estadístico y sus supuestos.

### Por qué importan los atributos compartidos

La capacidad nominal de la firma es de 128 bits. Muchos atributos pueden repetirse o depender unos de otros. Si entre 20.000 descripciones artificiales solo varía el nombre, quedan 16 bits para distinguirlas. Observamos 3.108 pares con firma idéntica. Cuando variaban al menos dos textos en los demás grupos de este ensayo, no observamos ninguno.

En paralelo se evaluaron las siete cantidades para cada entero entre 0 y 10.000. A partir del último límite, todos los valores reciben el mismo código. El suplemento indica las fronteras y explica qué se comprobó en cada una.

## 5. Qué cambia al compilar las funciones

Compilamos 64 fórmulas de la sección 3 para cuatro arquitecturas y con cinco niveles de optimización. Las 1.280 funciones resultantes permiten distinguir dos preguntas. ¿Comparten firma? ¿Se acepta la pareja porque su puntuación alcanza un umbral?

Para comprobar el retorno reconstruimos la fórmula de cada una de las 1.280 funciones compiladas y la contrastamos con un total de 20.480 ejecuciones. Dos variantes son equivalentes en esta prueba cuando tienen la misma constante. Esta definición deja fuera otros efectos, como escribir en memoria.

### Elegir el umbral y ponerlo a prueba

Usamos las constantes de 0 a 31 para elegir el umbral y las de 32 a 63 para evaluarlo. Probamos los 101 cortes de 0 a 1 en pasos de 0,01. Elegimos el que maximiza la media de dos proporciones, la de aciertos entre parejas equivalentes (sensibilidad) y la de descartes correctos entre las diferentes (especificidad). En caso de empate tomamos el mayor. El resultado fue 0,58.

| Medida con umbral 0,58 | Calibración | Evaluación separada |
| --- | --- | --- |
| Parejas equivalentes aceptadas | 3.766 | 3.776 |
| Parejas equivalentes descartadas | 2.314 | 2.304 |
| Parejas diferentes aceptadas | 88.536 | 88.288 |
| Parejas diferentes descartadas | 109.864 | 110.112 |
| Sensibilidad | 61,94 % | 62,11 % |
| Fracción de parejas diferentes aceptadas | 44,63 % | 44,50 % |

De los 198.400 pares con retornos distintos en la evaluación, 88.288 alcanzan el umbral. **Ninguno de esos pares comparte los trece componentes.** El 44,50 % mide falsos positivos para la tarea de identificar retornos equivalentes al umbral elegido.

### El nombre y la arquitectura influyen

Los nombres de origen indican qué constante usa la función. En 1.248 pares equivalentes, el peso del nombre eleva la puntuación de 0,57 a 0,58. Al quitar su aportación de las firmas guardadas, la sensibilidad baja al 41,58 %.

A ese umbral se aceptan todos los pares de la misma arquitectura en la evaluación. Entre arquitecturas se acepta el 52 % de los pares equivalentes y el 26 % de los diferentes. Por eso importa qué candidatos se ofrecen en una búsqueda.

## Qué devuelve una búsqueda

Usamos como consultas las 640 funciones del grupo de evaluación. Para cada una buscamos otra que devuelva el mismo valor para cualquier entrada. Retiramos la propia consulta. Entre las 639 candidatas restantes hay 19 equivalentes. Las etiquetas proceden de las fórmulas verificadas, aunque el nombre puede dar pistas sobre ellas.

Consideramos un acierto que la primera candidata sea equivalente. Tomamos la puntuación más alta, sin aplicar un umbral. Si empatan cuatro candidatas y tres son equivalentes, el éxito esperado al elegir una al azar es 3/4. Calculamos esa fracción para cada consulta y promediamos las 640 fracciones con el mismo peso.

| Candidatas por consulta | Con nombre | Sin el nombre | Al azar |
| --- | --- | --- | --- |
| Todas las demás | 75,00 % | 1,73 % | 2,97 % |
| Solo con bytes distintos | 20,00 % | 0,24 % | 2,70 % |
| Solo de otras arquitecturas | 80,63 % | 3,13 % | 3,13 % |

La columna «Al azar» indica qué ocurriría si eligiéramos entre todas las candidatas disponibles sin usar sus puntuaciones.

### De dónde sale el 75 %

Al comparar con todas las demás funciones y usar el nombre, las 640 consultas tuvieron un empate en la primera posición. En 480, todas las candidatas empatadas eran equivalentes. En las otras 160, ninguna lo era. El desempate no cambia la proporción de aciertos.

Al excluir las candidatas cuyos bytes son idénticos a los de la consulta, solo 128 de las 640 búsquedas sitúan una función equivalente en primer lugar. En esta familia, las copias exactas facilitan la búsqueda.

### Qué significa quitar el nombre

Al ignorar el peso del nombre, la mediana de candidatas empatadas en la búsqueda completa pasa de 3 a 127. En 480 consultas se mezclan aciertos y errores en la primera posición. El 1,73 % es una esperanza bajo desempate uniforme. Un sistema que ordene los empates de otra manera puede dar otra cifra.

Cuando limitamos la búsqueda a otras arquitecturas, quedan 15 equivalentes entre 480 candidatas. Sin usar el nombre, el éxito esperado coincide con el de elegir al azar entre todas ellas. Los conjuntos de candidatas de cada fila son distintos. Los resultados describen esta familia aritmética y estas reglas de selección.

## 6. Cuatro programas públicos de control

Volvimos a extraer las características de cuatro binarios de BinRankBench [5, 6]. Usamos dos configuraciones de radare2, el programa que interpreta las instrucciones. Cambian a la vez la versión y el entorno de ejecución. La comparación no permite aislar sus efectos.

| Binario | Funciones con 5.8.8 | Funciones con 6.0.4 WASI |
| --- | --- | --- |
| Git 2.47.1 | 22 | 23 |
| libpng 1.6.43 | 344 | 347 |
| VLC 3.0.20 | 7 | 7 |
| zlib 1.2.3 | 95 | 95 |
| Total | 468 | 472 |

Aplicamos el filtro original. Se descarta una función si tiene menos de diez instrucciones y menos de dos bloques. Tras excluir una pareja con el mismo código recuperado, quedan 109.277 pares en la primera configuración y 111.155 en la segunda.

| Medida | 5.8.8 | 6.0.4 WASI |
| --- | --- | --- |
| Pares evaluados | 109.277 | 111.155 |
| Puntuación ≥ 0,50 | 1.513 | 1.508 |
| Puntuación ≥ 0,75 | 318 | 306 |
| Puntuación ≥ 0,90 | 258 | 252 |
| Colisiones completas | 2 | 2 |
| Pares que ganan puntos al comprimir | 3 | 3 |

### Qué se sabe de las dos colisiones

Ambas configuraciones identificaron las mismas dos parejas entre libpng y VLC. Una corresponde a rutinas de inicio y otra a rutinas de cierre. Difieren los bytes de 3 de 16 operaciones en la primera pareja y de 5 de 14 en la segunda. Las descripciones ya coincidían antes de comprimir.

Es posible que los programas compartan rutinas de ejecución. Los datos disponibles no permiten determinar si sus efectos son iguales.

### Comprobaciones de estabilidad

Repetimos el recuento sin las funciones con destinos de salto fuera de los bloques recuperados. En un segundo control retiramos los registros con posiciones repetidas o con operaciones fuera de segmentos ejecutables. En ambos controles permanecen las dos colisiones. Las tres coincidencias adicionales de nombre tampoco cambian ninguna decisión en los umbrales de la tabla.

## 7. Cuánto cubren los datos públicos

El depósito de Bucci y colaboradores [7] contiene información sobre siete proyectos. Cada **perfil** corresponde a un binario en una configuración de compilación. Se revisaron 5.489 perfiles. De ellos, 5.357 permitieron reconstruir al menos una firma.

Partimos de los datos que radare2 ya había extraído. Para cada función necesitamos, entre otras cosas, el grafo que describe los posibles recorridos por el código (CFG) y la información sobre sus variables. Si falta algún dato necesario, dejamos la función sin evaluar. Sustituir lo desconocido por una lista vacía podría crear coincidencias artificiales.

| Registros del depósito | Funciones |
| --- | --- |
| Funciones del inventario | 26.086.571 |
| Descartadas por el filtro original | 6.664.030 |
| Sin CFG exportado | 11.757.088 |
| Sin variables exportadas para su dirección | 441.379 |
| Registros completos evaluados | 7.224.074 |

### La cobertura varía entre proyectos

Pudimos evaluar el 27,69 % del inventario y el 37,19 % de las funciones que superaban el filtro. La tabla muestra qué parte del inventario completo aporta datos suficientes en cada proyecto.

| Proyecto | Inventario | Evaluables | Cobertura |
| --- | --- | --- | --- |
| ClamAV | 3.839.080 | 1.235.739 | 32,19 % |
| curl | 356.476 | 145.944 | 40,94 % |
| Nmap | 2.131.736 | 623.613 | 29,25 % |
| OpenSSL | 3.459.404 | 1.045.619 | 30,23 % |
| UnRAR | 197.104 | 75.757 | 38,44 % |
| Z3 | 15.967.601 | 4.025.389 | 25,21 % |
| zlib | 135.170 | 72.013 | 53,28 % |

Z3 aporta más de cuatro millones de registros evaluables, aunque solo se pudo reconstruir aproximadamente uno de cada cuatro. En zlib se superó la mitad. Desconocemos la frecuencia de colisiones en los registros incompletos.

La repetición de la versión 1.4.1 partió del archivo completo de metadatos. Coincidieron los identificadores y las ocho columnas de los 7.224.074 registros, incluidos sus avisos. Esta comprobación conserva los límites de las extracciones de origen.

## En qué etapa coinciden las funciones

Encontramos 31.203.109 pares con firma idéntica. En 5.750.957 se repite el código recuperado. Analizamos por separado los **25.452.152 pares con código recuperado distinto**.

Identificamos el código mediante una huella SHA-256 de los bytes recuperados y la posición relativa de los bloques. Una diferencia puede reflejar otra compilación de la misma función. No permite deducir por sí sola que dos funciones devuelvan valores distintos.

| Ámbito de los pares | Descripción inicial | Al agrupar | Al comprimir | Total |
| --- | --- | --- | --- | --- |
| Mismo perfil | 0 | 0 | 112 | 112 |
| Entre perfiles | 24.860.645 | 590.985 | 410 | 25.452.040 |
| Total | 24.860.645 | 590.985 | 522 | 25.452.152 |

### Cómo leer la tabla

Cada columna cuenta solo los pares que coinciden por primera vez en esa etapa. Por eso podemos sumar las tres cifras de cada fila.

El 97,68 % de los pares ya coincidía al principio. En 48 de los 522 pares que se incorporan al comprimir también fue necesario agrupar cantidades. En los otros 474, las cantidades ya eran iguales.

### El resultado cambia dentro de cada perfil

Los 112 pares de código distinto dentro de un mismo perfil necesitan la compresión de textos para coincidir. En ese ámbito no se repite ningún nombre recuperado entre las funciones incluidas. Mientras los nombres se mantengan íntegros, dos funciones de ese perfil no pueden tener una descripción idéntica.

Con resúmenes de cuatro y ocho bytes no aparecieron pares nuevos respecto al paso de agrupación en este conjunto. Ampliar el resumen deja intactos los pares que ya coincidían antes.

### Pares y funciones son unidades distintas

Los 25.452.152 pares afectan a 3.105.981 registros. Un grupo grande de variantes genera muchos cruces. El 95,80 % de los pares comparte proyecto y nombre. El propio nombre forma parte de la firma, por lo que su coincidencia no demuestra que las dos funciones tengan el mismo origen.

## Cuánto influye cada proyecto

Para comparar conjuntos de distinto tamaño dividimos los pares con firma igual y código recuperado distinto entre todos los pares con código recuperado distinto del conjunto. Expresamos el resultado por millón de pares. Al retirar un proyecto también eliminamos sus cruces con los demás.

![Frecuencia al retirar cada proyecto](figures/sensibilidad.svg)

Figura 1. Coincidencias completas por millón de pares con código recuperado distinto. La primera fila usa los siete proyectos. Las demás muestran qué sucede al retirar un solo proyecto cada vez.

### Dos efectos en sentidos opuestos

ClamAV aporta el 17,11 % de los registros y sus pares internos suponen el 74,48 % de las coincidencias. Al retirarlo, la frecuencia baja de 0,975 a 0,317 por millón. Al retirar Z3, sube a 4,391. Z3 aporta muchas comparaciones con pocas coincidencias en proporción a su tamaño.

Si limitamos el cálculo a pares del mismo proyecto, la frecuencia es 2,534 por millón al reunir los pares y 18,274 al dar el mismo peso a cada proyecto. La primera cifra describe un par elegido al azar entre los internos. La segunda corresponde a elegir primero el proyecto con igual probabilidad y luego un par dentro de él.

### Control de los avisos

Al retirar los 425.659 registros con avisos de conversión de grafos quedan 25.078.459 coincidencias en 23.109.207.754.090 pares de código distinto, o 1,085 por millón. Cambian tanto el numerador como el denominador. Estas comparaciones describen la sensibilidad al conjunto elegido. No miden una tasa de error en otras aplicaciones.

## Qué devuelve una función real de zlib

Para averiguar algo más sobre los retornos elegimos una función con un resultado que se puede calcular por otra vía. La función *adler32_z* de zlib calcula una suma de comprobación sobre una secuencia de bytes. La especificación pública [13] permite calcular el resultado esperado sin utilizar CCBHash ni el nombre como prueba de equivalencia.

### Qué seleccionamos y qué quedó fuera

Tomamos las 40 variantes de esa función en la biblioteca libz 1.2.11 para x86-64 presentes en los registros evaluables. La selección fue exploratoria. Escogimos una función aritmética que tenía parejas coincidentes y para la que conservábamos datos de las instrucciones [7, 14].

| Resultado de la comprobación | Variantes |
| --- | --- |
| Completaron las 329 entradas | 33 |
| Se interrumpieron tras 265 entradas | 2 |
| Se excluyeron antes de la emulación | 5 |

Simulamos la ejecución de la función con los bytes recuperados y el valor inicial 1. Incluimos la secuencia vacía, los 256 valores de un byte y 72 secuencias más largas. Probamos, entre otras, longitudes a ambos lados de los límites de 16 y 5.552 bytes. Contrastamos cada retorno completado con la fórmula y con la función de la biblioteca de Python.

### Qué aportan las dos parejas de código distinto

De las 780 parejas posibles, siete tenían firma idéntica. Cinco de las siete compartían también la clave de código. Las dos restantes comparten una variante y, por tanto, son observaciones relacionadas.

**En esas dos parejas, los retornos coincidieron con la referencia en las 329 entradas.** Las tres variantes implicadas completaron las pruebas. Dos de ellas comparten el mismo código recuperado. La prueba cubre esos mensajes y ese valor inicial. No demuestra equivalencia para toda entrada ni cubre otros efectos de ejecución.

La emulación se hizo a partir de los datos recuperados. No se verificó cada byte contra la biblioteca original. La guía de los análisis nuevos identifica las cinco exclusiones y las dos interrupciones.

## 8. Cómo interpretar el comparador

### Puntuación de dos funciones

La comparación de dos funciones completas suma los pesos de sus componentes iguales. La suma exacta llega a uno solo si coinciden los trece, porque todos los pesos son positivos. Se comprobaron los 8.192 patrones posibles de coincidencia.

En los cuatro binarios de control, el redondeo del ordenador afecta a un par por configuración en el corte 0,90. Al comparar sin margen se obtienen 257 y 251 pares. Con una tolerancia de 10⁻¹² se recuperan los 258 y 252 que corresponden a las centésimas exactas. La igualdad de firma se determina directamente y permanece igual.

### Por qué importa el sentido de la comparación

Para comparar archivos, el programa busca la mejor candidata de cada función del archivo de partida y promedia las puntuaciones. Varias funciones pueden elegir la misma candidata.

Imaginemos que un archivo contiene una sola función y otro contiene esa función y una segunda sin coincidencias. Del primero al segundo, la puntuación es 1,00. En sentido contrario se promedian 1 y 0, con resultado 0,50. Este caso se comprobó en las pruebas del comparador.

Por tanto, una puntuación de archivo igual a uno, en aritmética exacta y con firmas completas y archivos no vacíos, significa que cada función de partida tiene al menos una coincidencia completa. Puede haber funciones adicionales en el destino.

### Cómo se representan los recorridos

Al describir los saltos, el algoritmo puede perder la distinción entre seguir una condición o tomar la alternativa. También influye el orden en que se recorren los bloques. En un ejemplo, desplazar todas las direcciones por igual altera el orden porque se comparan como texto hexadecimal.

El grafo de llamadas también depende del orden de visita. Una misma estructura puede producir descripciones diferentes. El suplemento conserva los ejemplos y el dominio finito en el que se comprobó esta propiedad.

## 9. Qué queda demostrado

### Una firma idéntica puede ocultar diferencias de retorno

En la familia de 256 rutinas se pierde una constante necesaria para calcular el resultado. La prueba cubre todas las entradas de 32 bits. Basta este caso para descartar que una firma idéntica garantice siempre el mismo retorno.

### La etapa decisiva depende de qué se compare

En el conjunto público predominan las coincidencias que ya existían en la descripción inicial. Al limitar el análisis a pares del mismo perfil con código distinto, las 112 coincidencias requieren comprimir los textos. Una cifra global ocultaría esa diferencia.

No sabemos qué parte de las coincidencias iniciales se debe a recompilaciones, a propiedades omitidas o a la extracción. Los recuentos por etapas no separan esas causas.

### La utilidad depende de la decisión

Si se busca una variante de una rutina, una coincidencia puede ser una buena pista. Si se necesita garantizar el mismo retorno, hace falta una comprobación adicional. Las pruebas de zlib aportan ejemplos de coincidencia en entradas concretas. Las búsquedas controladas muestran cuánto pueden influir los nombres y las copias exactas.

### Hasta dónde llegan los resultados

Los proyectos tienen coberturas distintas y muchos pares comparten funciones. Las cifras describen los registros disponibles. Para medir falsos positivos en una aplicación concreta habría que fijar su criterio de acierto y probarlo con etiquetas independientes, proyectos separados y consultas representativas de ese uso [8–11].

**El estudio no estima una tasa de falsos positivos en malware.** Tampoco se ha realizado una replicación externa. Los programas, los datos de verificación y los criterios de exclusión se distribuyen para que otros equipos puedan contrastar los resultados.

## Anexo. Cómo comprobar el estudio

### Material de partida

Usamos el código original de CCBHash [12]. El adaptador traduce las claves que usa radare2 para identificar direcciones y variables. El algoritmo conserva sus propios filtros, pesos y reglas de agrupación. Las llamadas que no generan firma quedan fuera de los pares.

La campaña original se hizo en Windows 11. La revisión 1.5 se realizó en macOS con los datos de la [versión 1.4.1](https://zenodo.org/records/25166848) y extractos de zlib del depósito [7]. En la 1.4.1 se probaron ejecutables de Windows con Wine 11.0. Sin adaptación se obtuvieron 256 resultados vacíos en radare2 5.8.8 y 256 errores de clave con 6.0.4 para Windows. Las 1.024 llamadas con adaptador reprodujeron las firmas previstas con 5.8.8 y 6.0.4 WASI. Queda sin repetir el proceso completo en Windows nativo.

### Cómo repetir las comprobaciones

Extraiga el paquete íntegro en una carpeta nueva. Desde su raíz, con Python 3.12 de 64 bits en un entorno virtual limpio, ejecute las tres órdenes en este orden.

```bash
python -m pip install -r study/requirements-review.txt
python study/provenance.py --verify-manifest
python study/review_saved.py
```

La primera verificación coteja los archivos. La segunda vuelve a calcular resultados y escribe informes en la copia de trabajo. Recuenta las columnas completas y reconstruye una muestra fija de 15.528 casos. El cotejo integral desde el archivo de metadatos de 29 GB se realizó por separado en la 1.4.1. Sus huellas por perfil se verifican de nuevo en esta revisión.

### Dónde consultar el detalle

- **Métodos y tablas.** El archivo `output/DETALLE.md` desarrolla las pruebas secundarias y enlaza las figuras y los datos.
- **Análisis nuevos.** La carpeta `study/ampliacion` incluye la matriz de proyectos, las reglas de desempate y las pruebas de Adler-32.
- **Reproducción.** La guía `docs/REPRODUCCION.md` explica las dependencias, el alcance de cada programa y cómo contrastar otra extracción.

La preparación del código, los análisis y la redacción han contado con asistencia de inteligencia artificial.

## Referencias

[1] Pérez Jiménez, P., Onieva González, J. A., Fernández, G. (2022). *CCBHash (Compound Code Block Hash) para Análisis de Malware*. XVII RECSI, pp. 168-173. [Texto de los autores](https://www.nics.uma.es/wp-content/papers/2033.pdf).

[2] Onieva, J. A., Pérez Jiménez, P., López, J. (2024). *Malware similarity and a new fuzzy hash: Compound Code Block Hash (CCBHash)*. Computers & Security 142, 103856. [DOI](https://doi.org/10.1016/j.cose.2024.103856).

[3] Ross, N., Olukoya, O., Martínez del Rincón, J. *On the limitations of fuzzy hashing for malware similarity: an analysis of vulnerable code detection in malware*. TrustCom 2025, pp. 332-343. [DOI](https://doi.org/10.1109/Trustcom66490.2025.00044), [ficha y resumen de QUB](https://pure.qub.ac.uk/en/publications/on-the-limitations-of-fuzzy-hashing-for-malware-similarity-an-ana/).

[4] Ross, N. et al. *fuzzy-vulnerable-malware*. [Repositorio de evaluación](https://github.com/nross12/fuzzy-vulnerable-malware).

[5] Bucci, V., Olukoya, O., Martínez del Rincón, J. (2026). *Bridging the compilation gap: a taxonomy and evaluation of fuzzy hashes for binary function similarity analysis*. Computers & Security 171, 105077. [Texto institucional](https://pureadmin.qub.ac.uk/ws/files/706016442/Bridging_the_compilation_gap_2026.pdf), [DOI](https://doi.org/10.1016/j.cose.2026.105077).

[6] Bucci, V. et al. *BinRankBench*, commit `6cfda141e0d8ce76d58f1c5e8fc9969b4ba8d8a3`. [Repositorio](https://github.com/valbucci/binrankbench).

[7] Bucci, V. et al. (2026). *Dataset for Bridging the compilation gap*. [Zenodo, DOI 10.5281/zenodo.20439493](https://zenodo.org/records/20439493).

[8] Breitinger, F. et al. (2014). *Approximate Matching: Definition and Terminology*. NIST SP 800-168. [Documento oficial](https://csrc.nist.gov/pubs/sp/800/168/final).

[9] Martín-Pérez, M., Rodríguez, R. J., Breitinger, F. (2021). *Bringing order to approximate matching: Classification and attacks on similarity digest algorithms*. FSI Digital Investigation 36, 301120. [DOI](https://doi.org/10.1016/j.fsidi.2021.301120).

[10] Göbel, T., Uhlig, F., Baier, H., Breitinger, F. (2022). *FRASHER: A framework for automated evaluation of similarity hashing*. FSI Digital Investigation 42, 301407. [DFRWS, artículo y presentación](https://dfrws.org/presentation/frasher-a-framework-for-automated-evaluation-of-similarity-hashing/).

[11] Botacin, M. et al. (2021). *Understanding uses and misuses of similarity hashing functions for malware detection and family clustering in actual scenarios*. FSI Digital Investigation 38, 301220. [DOI](https://doi.org/10.1016/j.fsidi.2021.301220).

[12] Pérez Jiménez, P. *CCBHash*, implementación objeto del estudio. [Commit fijado](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0).

[13] Deutsch, P. y Gailly, J. L. (1996). *ZLIB Compressed Data Format Specification version 3.3*. RFC 1950, apartado 2.2. [Especificación de Adler-32](https://www.rfc-editor.org/rfc/rfc1950.html#section-2.2).

[14] Adler, M. *Adler-32*, zlib 1.2.11. [Código de referencia](https://github.com/madler/zlib/blob/v1.2.11/adler32.c).
