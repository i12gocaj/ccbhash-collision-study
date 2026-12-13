# Estudio de colisiones de CCBHash

Javier González Casares · Revisión 1.4.1 · 13 de diciembre de 2026

## Resumen

¿Qué significa que dos funciones compartan exactamente los trece componentes de CCBHash? Este trabajo distingue tres preguntas. ¿En qué etapa dejan de distinguirse sus representaciones? ¿Difieren sus valores de retorno para una misma entrada? ¿Resulta útil recuperar una como candidata de la otra? Las dos primeras pueden resolverse en los ejemplos controlados. La tercera requiere definir la tarea y su referencia de evaluación.

Una familia de 256 rutinas x86-64 forma una sola clase de firma y devuelve 256 valores distintos para cada entrada de 32 bits. Las 32.640 parejas ya comparten el vector bruto. Esta observación es independiente del tamaño del digest. En otra familia, de 1.280 funciones compiladas, la coincidencia del nombre resulta decisiva para 1.248 pares equivalentes en la evaluación al umbral 0,58. En 7.224.074 registros reconstruibles de un depósito público se observan 25.452.152 pares con código recuperado distinto y firma igual. De ellos, 522 se añaden al comprimir los textos a 16 bits.

Una firma idéntica no garantiza el mismo retorno. Que una coincidencia sea útil o perjudicial depende de la decisión que se tome con ella.

## 1. La pregunta y los antecedentes

CCBHash se diseñó para buscar código parecido. Los autores [2] admiten que dos programas con resultados de ejecución distintos pueden conservar similitudes útiles. Eligen atributos tolerantes a ciertas transformaciones y dan prioridad a evitar que se pierdan candidatos. Este estudio examina qué distinciones se conservan cuando exigimos igualdad de firma y qué inferencias permite esa igualdad. La equivalencia de retorno se usa como propiedad de contraste, sin atribuir esa garantía al diseño original.

Se evalúa el repositorio público `pblprz/ccbhash`, en el commit fijado en el anexo. CCBHash se presentó en RECSI 2022 [1] y se desarrolló en Computers & Security en 2024 [2]. Esos trabajos sitúan la propuesta en la comparación de malware mediante características de código. La revisión bibliográfica sirve para entender esa finalidad; las mediciones siguientes se han obtenido sobre la implementación, que se conserva sin modificar.

Se emplean cuatro binarios de control de BinRankBench [5, 6] y los datos brutos exportados del depósito de Bucci y colaboradores [7]. Se vuelven a extraer las características de los cuatro controles. En el depósito amplio se reconstruyen vectores desde metadatos ya extraídos. En ninguno de los dos casos se reutilizan las firmas precalculadas de la variante del benchmark.

Se consultaron los textos completos de [1-3, 5], sus métodos y resultados, junto con los repositorios asociados. Ross y sus colaboradores estudian clasificación y recuperación de funciones vulnerables; las etiquetas del malware se asignan al archivo y su evaluación agrupa coincidencias para relacionarlas con esas etiquetas [3]. Bucci y sus colaboradores estudian recuperación de funciones entre compilaciones, con filtros de procedencia, duplicados y disponibilidad de características [5]. Esas tareas responden a preguntas diferentes de la igualdad exacta de las trece componentes. Aquí se conserva esa distinción: las tasas publicadas no se convierten en tasas propias de colisión.

Las referencias sobre terminología y evaluación de hashes de similitud [8-11] ayudan a separar igualdad, semejanza y errores de una tarea concreta. El registro bibliográfico identifica las fuentes y la fecha de consulta; los experimentos propios se distinguen de los resultados de otros autores.

## 2. Qué se compara y cómo se cuenta

La firma se obtiene en tres etapas. Primero se extrae y reduce la información de la función. Después se comprimen seis textos con BLAKE2b de dos bytes y se agrupan siete cantidades en intervalos. Finalmente, la comparación suma los pesos de las componentes iguales.

| Componente | Representación en la firma original | Peso |
| --- | --- | --- |
| Tipos de operaciones | Digest textual de 16 bits | 0,25 |
| Grafo de flujo de control, CFG | Digest textual de 16 bits | 0,16 |
| Complejidad ciclomática | Uno de 16 códigos | 0,15 |
| Llamadas salientes, outdegree | Uno de 16 códigos | 0,09 |
| Número de instrucciones | Uno de 256 códigos | 0,07 |
| Grafo de llamadas, callgraph | Digest textual de 16 bits | 0,06 |
| Tipos de argumentos | Digest textual de 16 bits | 0,04 |
| Tipos de variables locales | Digest textual de 16 bits | 0,04 |
| Número de variables y argumentos | Uno de 16 códigos | 0,04 |
| Número de bloques | Uno de 16 códigos | 0,04 |
| Llamadas entrantes, indegree | Uno de 16 códigos | 0,03 |
| Tamaño del marco de pila | Uno de 16 códigos | 0,02 |
| Nombre | Digest textual de 16 bits | 0,01 |

Los pesos suman uno. La capacidad nominal de las componentes equivale a 128 bits, pero eso no convierte la firma en una salida aleatoria uniforme de 128 bits. Los atributos están relacionados y algunos pueden permanecer constantes en un conjunto entero de funciones. La implementación entrega un diccionario; su JSON tampoco es una codificación binaria de dieciséis bytes.

Una colisión completa es una igualdad exacta de los trece componentes entre dos entradas distintas según la unidad de cada ensayo. Una coincidencia de puntuación 0,90 no satisface esta definición. En una clase de tamaño k hay k(k−1)/2 pares no ordenados y k−1 registros excedentes. Los recuentos se refieren a pares de registros, incluso si un mismo patrón se repite en varios perfiles. Cada sección indica si se excluyen códigos iguales.

Se conserva el vector de seis textos y siete cantidades anterior a la compresión. Dos vectores idénticos producen la misma firma. Cuando los artefactos difieren, esa igualdad describe el resultado de la extracción y la representación. Por sí sola no identifica qué propiedad se descartó, si los artefactos comparten origen ni si la invariancia resulta deseable. Una colisión textual requiere textos distintos con el mismo digest. La cuantización reúne cantidades distintas en un mismo intervalo.

Sean t₁…t₆ los textos y n₁…n₇ las cantidades. Dos firmas completas son iguales si, y solo si, coinciden los seis digests H(tᵢ) y los siete códigos Qⱼ(nⱼ). Esto se deduce de la comparación componente a componente del diccionario. Clasificamos cada par por la primera igualdad en el orden vector bruto, vector cuantizado con textos íntegros y firma comprimida. Si difieren textos y cantidades, pueden intervenir ambos mecanismos. El incremento asignado al digest incluye esos casos mixtos. La clasificación es exhaustiva en esas etapas y no constituye una atribución causal única del comportamiento.

Los bytes distintos son compatibles con un mismo comportamiento. Los ejemplos controlados incluyen una fórmula de retorno y comprobaciones simbólicas y por emulación. En el corpus público, donde no se ha establecido la equivalencia semántica de cada pareja, los recuentos se presentan como descripciones de la muestra.

### Extracción y controles de fidelidad

La extracción utiliza un adaptador explícito de esquema. Renombra claves de direcciones y variables; cuando `afij` no incluye variables, obtiene las listas reales de `afvj`. Conserva las entradas, sus tipos y su campo `kind`. No añade características, ni cambia los intervalos, los digests, los pesos o los reductores de CCBHash. Se ejecutan ambas entradas públicas de la API con ese adaptador sobre toda la familia controlada.

Se utiliza radare2 5.8.8 nativo y radare2 6.0.4 en su distribución oficial WASI. El alojamiento WASI se describe en el anexo, con sus hashes y opciones. Las extracciones se informan por separado. Varían tanto la versión como el entorno de ejecución, por lo que su efecto no puede aislarse. Una segunda implementación reconstruye las características desde los JSON brutos y coteja los bytes de las instrucciones con los PE y ELF originales.

## 3. Funciones distintas con una firma idéntica

### Una familia de 256 funciones

Los binarios controlados comparten una plantilla de diez instrucciones, con un inmediato c que toma los valores de 0 a 255. La entrada x se recibe en ECX y el resultado se devuelve en EAX. El retorno se calcula con esta expresión.

f_c(x) = 3(x + c) − 1, módulo 2³².

Supóngase que la rutina recibe su argumento en ECX, dispone de una pila válida y puede retornar sin interferencias. Para c y d distintos, la diferencia de los retornos bajos es 3(c−d) módulo 2³². Antes de reducir, su valor absoluto está entre 3 y 765, así que nunca se anula módulo 2³². Cada par discrepa para toda entrada común. Además, como 3 es impar, cada función es una permutación del dominio de 32 bits. Con entradas uniformes todas inducen la misma distribución de salida. Son propiedades compatibles.

Los 256 PE tienen SHA-256 diferentes. Radare2 recupera una función admisible de cada uno y CCBHash les asigna el mismo vector: nombre `entry0`, diez instrucciones, un bloque, el mismo conjunto de tipos de operación y las mismas características restantes. El inmediato, que cambia el resultado, no participa en la descripción de operaciones.

| Resultado de la familia | Valor |
| --- | --- |
| Funciones y ficheros distintos | 256 |
| Vectores de características distintos | 1 |
| Firmas distintas, con digests de 2, 4 u 8 bytes | 1 |
| Pares de colisión completa | 32.640 |
| Excedentes de firma | 255 |
| Comprobaciones de retorno mediante emulación | 8.192 |

Las 32 entradas por rutina incluyen fronteras y valores pseudoaleatorios de semilla fija. Las 8.192 emulaciones contrastan casos concretos. La cobertura del dominio procede del argumento algebraico y de la reconstrucción simbólica. Las dos entradas de la API con el adaptador y las dos versiones de radare2 suman 1.024 llamadas. Los 32.640 pares pertenecen a una única clase construida con el mismo nombre recuperado y una plantilla común. No son réplicas independientes.

Una comprobación simbólica separada decodifica los bytes de los PE y recupera sus expresiones de retorno módulo 2³². Verifica la fórmula sin enumerar entradas y cubre también las siete rutinas adicionales, con sus dos caminos en los ejemplos condicionales.

La igualdad persiste con digests de cuatro y ocho bytes porque los textos ya eran iguales. Ampliar el hash puede evitar coincidencias entre textos diferentes, pero no recupera el inmediato que la representación dejó fuera.

### Orden, multiplicidades y condiciones de salto

La ampliación estudia siete rutinas PE64. Una reutiliza el caso base de la familia anterior; no se cuenta como un nuevo artefacto independiente. Las demás permiten aislar otras pérdidas de información.

| Cambio evaluado | Retornos o propiedad comprobada | Resultado |
| --- | --- | --- |
| Intercambiar multiplicación y resta | 3x−1 frente a 3x−5 | Firma completa igual |
| Cambiar una suma por una resta sin cambiar el conjunto de tipos | 3x−1 frente a 3x−3 | Firma completa igual |
| Comparar las dos variantes anteriores | 3x−5 frente a 3x−3 | Firma completa igual |
| Invertir `je` y `jne` | Retornos 1 y 2 intercambiados para toda entrada | Firma completa igual |
| Añadir un NOP: 41 frente a 42 instrucciones | Mismo retorno 3x−1 | Firma completa igual |

Las tres parejas aritméticas difieren en dos o cuatro unidades módulo 2³². Para x igual a cero, los dos ejemplos condicionales devuelven 1 y 2, respectivamente. Para las demás entradas se intercambian. El par con NOP conserva el retorno y presenta una sola diferencia en el vector bruto, el recuento 41 frente a 42. Ambos recuentos pertenecen al mismo intervalo.

Se seleccionaron cinco comparaciones entre las siete rutinas. Las 224 emulaciones complementan el análisis simbólico. Las dos versiones de radare2 y los tres tamaños de digest reproducen las cinco igualdades. En la pareja condicional, el tipo de instrucción ya coincide en la captura. El campo de operaciones conserva tipos distintos y descarta su orden y frecuencia. Estos ejemplos aíslan efectos en las rutinas estudiadas, sin garantizar invariancia ante cualquier cambio de ese tipo.

## 4. Colisiones de componentes y concentración

### Compresión de textos

Se enumeran dominios finitos de nombres, subconjuntos de categorías de operación, subconjuntos de tipos de argumentos y grafos pequeños. Antes de contar digests se eliminan los textos de característica repetidos.

| Texto de característica | Textos distintos | Pares con 2 bytes | Pares con 4 bytes | Pares con 8 bytes |
| --- | --- | --- | --- | --- |
| Nombre | 65.536 | 32.960 | 1 | 0 |
| Tipos de operaciones | 65.536 | 32.582 | 0 | 0 |
| Tipos de argumentos | 65.536 | 33.204 | 0 | 0 |
| CFG de cuatro vértices | 14.641 | 1.622 | 0 | 0 |
| Callgraph de cuatro vértices | 32.114 | 7.910 | 0 | 0 |

Los CFG cubren todas las opciones del dominio declarado: cuatro vértices, con cero, uno o dos destinos distintos por vértice. Cada vértice tiene once opciones y hay 11⁴ = 14.641 grafos. Se enumeran los 65.536 grafos dirigidos de llamadas con cuatro vértices etiquetados, lazos permitidos, raíz 0 y destinos ordenados por índice. Hay 32.114 textos distintos y 33.422 registros excedentes. Al comparar solo la parte alcanzable, hasta isomorfismo que fija la raíz e ignora el orden de los destinos, hay 6.898 estructuras. Ningún texto reúne dos estructuras diferentes en este dominio. En cambio, 6.704 estructuras dan más de un texto según su presentación.

Los tipos de variables locales emplean la misma operación de digest que los argumentos. Se incluyen testigos propios para esa componente, pero no se duplica el mismo dominio como si aportara observaciones independientes. También se guardan 18 parejas de vectores completos que aíslan una colisión de compresión mientras fijan los otros atributos. Son testigos de la transformación, sin afirmar que cada vector sea realizable por un programa.

Bajo un modelo de salidas independientes y uniformes de b bits, cada par de textos distintos coincide con probabilidad 1/2ᵇ. Por linealidad de la esperanza, se esperan N(N−1)/(2·2ᵇ) pares. Uniformidad marginal sin un supuesto sobre las parejas no basta. La referencia se aplica a cada dominio declarado. El acuerdo aproximado no prueba uniformidad, independencia entre atributos ni resistencia criptográfica.

En los 65.536 nombres, el único par coincidente a cuatro bytes tenía valores distintos a dos bytes. Se calcula BLAKE2b con cada longitud de salida. La ampliación reduce aquí el total, pero no conserva necesariamente las mismas parejas.

![Pares observados y referencia uniforme](figures/partial_collisions.png)

Figura 1. Colisiones parciales de 16 bits sobre textos distintos. La referencia se calcula por separado con el tamaño de cada dominio; no se aplica a la firma completa.

### Búsqueda de la primera colisión

Se realizan 200 búsquedas de nombres en espacios separados, con semilla fija y un máximo de 10.000 textos por búsqueda. Todas encuentran una primera colisión antes del límite. La media es 323,695 textos; la mediana, 314,5; el mínimo, 10; y el máximo, 878. La mediana exacta del modelo uniforme de 16 bits es 302.

Se compara la distribución empírica con el modelo independiente uniforme. La probabilidad de no repetir tras n extracciones es el producto de (1−j/65.536) para j de 1 a n−1. Se usa una tabla de la distribución discreta de 2 a 65.537 en doble precisión y se respeta el salto conjunto de los empates. Con 2.000 réplicas, 661 distancias son al menos tan grandes como la observada (0,064584). La corrección Monte Carlo da (661+1)/(2.000+1) ≈ 0,331 y un error estándar aproximado de 0,011. No se rechaza la referencia al 5 %. La tabla evalúa la fórmula en coma flotante, que redondea las colas extremas.

![Primera colisión: referencia y búsquedas](figures/birthday_cdf.png)

Figura 2. Distribución acumulada del número de textos necesarios hasta la primera colisión. Las búsquedas se refieren a nombres, no a colisiones completas entre funciones.

En los cinco dominios se contrasta que cada bit tenga probabilidad marginal 1/2 bajo la referencia de salidas independientes entre textos distintos. Los 80 contrastes binomiales forman una familia con corrección de Holm. El menor valor p ajustado es 0,562604. Este análisis exploratorio es distinto del ensayo de primera repetición. Ninguno demuestra que el algoritmo determinista produzca salidas independientes o uniformes en otros dominios.

### Cuantización numérica

Para cada cantidad se evalúan todos los enteros de 0 a 10.000, un total de 70.007 valores. Se comprueban además las fronteras por ambos lados y valores grandes. Los intervalos completos y 278 testigos de vectores con una cantidad diferente y firma igual están en los anexos de datos.

| Cantidad | Códigos posibles | Saturación desde |
| --- | --- | --- |
| Número de instrucciones | 256 | 996 |
| Llamadas entrantes | 16 | 43 |
| Llamadas salientes | 16 | 28 |
| Variables y argumentos | 16 | 28 |
| Complejidad ciclomática | 16 | 31 |
| Número de bloques | 16 | 51 |
| Marco de pila | 16 | 620 |

Para cualquier entero no negativo igual o superior a la última frontera, todas las comparaciones de umbral resultan verdaderas y el código queda saturado. Este argumento cubre la cola infinita del dominio numérico; no depende de probar cada entero mayor de 10.000. La concentración de valores en el código final explica por qué un recuento de pares sobre 0 a 10.000 sería muy alto. Esa cifra describe la transformación y no una tasa de error de funciones reales.

### Atributos compartidos

Un control de 20.000 vectores con textos y cantidades pseudoaleatorios no produce colisiones completas. Para estudiar una distribución más concentrada se añaden seis estratos de 20.000 vectores distintos cada uno. Los siete números quedan fijos y se comparten progresivamente de cero a cinco textos. El nombre siempre puede variar.

Con dos o más textos variables no aparecen colisiones completas en estos estratos. Cuando solo varía el nombre, aparecen 3.108 pares en 2.507 clases, con 17.203 firmas distintas y una clase máxima de cinco entradas. Con digests de cuatro y ocho bytes no aparecen colisiones completas en ninguno de los seis estratos.

El último estrato deja solo dieciséis bits variables en la firma original. Por eso sería incorrecto usar una referencia uniforme de 128 bits para todos sus pares. Se trata de vectores artificiales: sirven para examinar la dependencia del resultado respecto a la distribución de atributos, sin estimar una frecuencia de programas ni de errores semánticos.

## 5. Funciones compiladas y equivalencia de retorno

Para estudiar el efecto de la compilación se escribe una familia de 64 funciones en C sin aritmética con signo ni dependencias de bibliotecas. Cada función devuelve 3(x+c)−1 módulo 2³². Sus variables locales volátiles conservan una secuencia de accesos que permite analizar las funciones incluso después de optimizarlas. Una misma constante c define una pareja equivalente respecto al valor de retorno; dos constantes distintas definen retornos diferentes para cualquier x. La etiqueta procede de esa propiedad demostrada, antes de calcular CCBHash.

Con Clang 19.1.7 de Zig 0.14.1 se compilan cuatro arquitecturas (x86-64, ARM32, AArch64 y RISC-V64) en O0, O1, O2, O3 y Os. Los símbolos ELF identifican 64 funciones por objeto. Se conserva el nombre recuperado por radare2, que a veces difiere del símbolo. Los bytes se cotejan con los del símbolo y las 20.480 ejecuciones en Unicorn, 16 por función, concuerdan con la fórmula.

En la revisión 1.4 se decodifican también los 1.280 símbolos completos con Capstone. Se representan los valores bajos de registros y posiciones locales mediante pares (a,b) que denotan ax+b módulo 2³². Se comprueban los marcos de pila, lecturas de posiciones ya definidas, sumas, restas, escalados y operaciones neutras. La secuencia debe terminar en el retorno previsto. Las operaciones no contempladas interrumpen la comprobación. Cada símbolo produce (3, 3c−1) reducido al módulo. La prueba presupone decodificación correcta, llamada válida, pila accesible sin interferencias y la semántica de las instrucciones modeladas. No se extiende a otros efectos ni a otras compilaciones.

Se calculan las 818.560 parejas posibles. De ellas, 817.408 contienen código recuperado diferente. Para elegir un umbral se utilizan solo las constantes 0-31; las constantes 32-63 forman la evaluación separada. Las parejas que mezclan ambos grupos se guardan, pero no intervienen en la elección ni en la medición del umbral. Así, ninguna variante de una función del segundo grupo entra en calibración.

Cada grupo contiene 204.480 parejas: 6.080 equivalentes y 198.400 diferentes. Se evalúan los 101 umbrales de 0 a 1, separados por 0,01. Una pareja se acepta si su puntuación es igual o superior al umbral. La regla fijada elige el que maximiza la media de sensibilidad y especificidad; si hay empate, toma el mayor. En calibración se obtiene 0,58 y se mantiene ese valor para la evaluación.

| Medida con umbral 0,58 | Calibración | Evaluación separada |
| --- | --- | --- |
| Parejas equivalentes aceptadas | 3.766 | 3.776 |
| Parejas equivalentes descartadas | 2.314 | 2.304 |
| Parejas diferentes aceptadas | 88.536 | 88.288 |
| Parejas diferentes descartadas | 109.864 | 110.112 |
| Sensibilidad | 61,94% | 62,11% |
| Fracción de parejas diferentes aceptadas | 44,63% | 44,50% |

Ninguno de los 806.400 pares de constantes diferentes de toda la familia comparte firma completa, incluidos los cruces entre los dos grupos. El umbral 0,58 se eligió para la igualdad del retorno. El 44,50 % de la evaluación mide aceptación de pares con retornos diferentes a ese umbral. La fracción de esos pares con firma idéntica es cero.

![Comportamiento del umbral en la familia compilada](figures/compiled_roc.png)

Figura 3. Sensibilidad frente a aceptación de parejas con retorno distinto en la evaluación separada. El punto señala el umbral elegido exclusivamente en calibración. Las proporciones describen la familia aritmética compilada, cuyas etiquetas se conocen por construcción.

### Sensibilidad al nombre, la arquitectura y las repeticiones

Los análisis siguientes se añadieron después de observar los resultados originales. Los nombres de fuente siguen el patrón `case_XX`, donde XX codifica la constante. Separar las fórmulas entre calibración y evaluación impide reutilizar una misma constante, pero mantiene esa relación entre nombre y etiqueta. Se vuelven a comparar las firmas ya extraídas. Eliminar una columna en esta comparación no reproduce lo que ocurriría al quitar símbolos antes de desensamblar.

| Regla en evaluación | Aceptados de 6.080 equivalentes | Aceptados de 198.400 diferentes |
| --- | --- | --- |
| Umbral 0,58 original | 3.776 | 88.288 |
| Umbral 0,58 sin nombre | 2.528 | 88.288 |
| Solo igualdad del digest del nombre | 3.936 | 6 |
| Igualdad de los trece componentes | 672 | 0 |
| Igualdad de los otros doce | 672 | 30.752 |

De los 672 pares equivalentes con firma completa igual, 576 tienen bytes idénticos y 96 difieren en bytes. En los seis pares de constantes diferentes que coinciden en el digest del nombre, el nombre recuperado es literalmente el mismo.

El nombre aporta una centésima. En 1.248 pares equivalentes eleva la puntuación de 0,57 a 0,58. Sin el nombre quedan 99 puntos enteros. El umbral 0,58 requiere al menos 58 porque 0,58 × 99 = 57,42. La sensibilidad baja del 62,11 % al 41,58 %. En ambos grupos, al recorrer todos los cortes enteros de 0 a 99 sobre los doce componentes, la mejor exactitud equilibrada es 50 %. Estas observaciones describen una familia que deliberadamente comparte operaciones y estructura.

| Arquitecturas en evaluación | Equivalentes aceptados / total | Diferentes aceptados / total |
| --- | --- | --- |
| Misma arquitectura | 1.280 / 1.280 | 49.600 / 49.600 |
| Arquitecturas distintas | 2.496 / 4.800 | 38.688 / 148.800 |

Al umbral fijado, se acepta todo par de la misma arquitectura. Entre arquitecturas, se acepta el 52 % de los equivalentes y el 26 % de los diferentes. Las 640 variantes de evaluación contienen 320 secuencias de bytes distintas. Si se excluyen los 576 pares con bytes idénticos quedan 3.200 positivos aceptados de 5.504 (58,14 %) y 88.288 negativos aceptados de 198.400. Excluir esos pares no elimina la dependencia entre variantes.

Ninguna de estas medidas estima la eficacia de recuperación en una base externa. Las parejas comparten funciones y no constituyen ensayos binomiales independientes.

## 6. Resultados sobre cuatro binarios públicos

Se extraen de nuevo Git, libpng, VLC y zlib de los fixtures públicos de BinRankBench. Se recorren todos los registros detectados y se aplica exclusivamente el filtro original, que descarta una función si tiene menos de diez instrucciones y menos de dos bloques. La extracción 5.8.8 detecta 645 registros e incluye 468; la 6.0.4 detecta 649 e incluye 472. En ambas se filtran 177 y no quedan exclusiones por falta de JSON o de esquema en esta campaña.

| Binario | Funciones con 5.8.8 | Funciones con 6.0.4 WASI |
| --- | --- | --- |
| Git 2.47.1 | 22 | 23 |
| libpng 1.6.43 | 344 | 347 |
| VLC 3.0.20 | 7 | 7 |
| zlib 1.2.3 | 95 | 95 |
| Total | 468 | 472 |

Se cotejan los bytes de 48.750 y 45.535 operaciones desensambladas. Corresponden a 48.692 y 45.477 posiciones iniciales distintas por fichero y dirección. El cotejo acredita la presencia de los bytes. No garantiza que cada operación sea una instrucción ejecutable. Se excluye un par con el mismo código recuperado: los dos getters de libpng `png_get_io_ptr` y `png_get_progressive_ptr`. Los denominadores restantes son 109.277 y 111.155 pares de código recuperado distinto.

| Medida | 5.8.8 | 6.0.4 WASI |
| --- | --- | --- |
| Pares evaluados | 109.277 | 111.155 |
| Puntuación ≥ 0,50 | 1.513 | 1.508 |
| Puntuación ≥ 0,75 | 318 | 306 |
| Puntuación ≥ 0,90 | 258 | 252 |
| Colisiones completas | 2 | 2 |
| Pares elevados por compresión textual | 3 | 3 |

Las dos igualdades completas relacionan libpng con VLC, una entre las dos rutinas llamadas `entry.init0` y otra entre las dos llamadas `entry.fini0`. Sus vectores ya coinciden antes de comprimir y la igualdad se mantiene con cuatro y ocho bytes. En las capturas difieren los bytes de 3 de 16 instrucciones y de 5 de 14, respectivamente. Es compatible con código común de inicialización y cierre. No se dispone de una etiqueta que permita decidir si sus efectos coinciden.

La compresión añade tres coincidencias de nombre y eleva 0,01 la puntuación de sus parejas. Ninguna cruza los umbrales 0,50, 0,75, 0,90 o 1,00 por esa causa. En la extracción 5.8.8, la cuantización añade, por componente, 1.844 parejas en complejidad, 51 en llamadas entrantes, 248 en salientes, 780 en variables, 3.806 en bloques, 710 en instrucciones y 1.767 en marco de pila. Esas parejas pueden solaparse; sumarlas no da el número de colisiones completas.

Los pares del mismo binario y los de binarios diferentes se mantienen separados. Con 5.8.8, hay 63.712 pares internos y 45.565 externos. De ellos, 255 internos y tres externos alcanzan 0,90; las dos colisiones completas son externas. Con 6.0.4, hay 64.769 internos y 46.386 externos, con 249 y tres que alcanzan 0,90. Un origen diferente no proporciona por sí solo una etiqueta semántica negativa: los programas pueden compartir código de bibliotecas o rutinas de ejecución.

![Distribución de puntuaciones por origen](figures/corpus_score_tail.png)

Figura 4. Fracción de pares que alcanzan cada umbral en la extracción 5.8.8. Se separan pares internos y externos. El eje vertical es logarítmico y omite los valores cero. La curva describe el corpus; no es una curva ROC ni una estimación de falsos positivos.

### Pérdidas del serializador y análisis de sensibilidad

La auditoría identifica 54 destinos CFG externos en 41 funciones con 5.8.8, y 114 en 44 funciones con 6.0.4. Son destinos que no aparecen entre los bloques recuperados de la función. Se aplica la regla de serialización del código fijado y se conservan las advertencias por función. Su efecto se examina mediante una campaña de sensibilidad separada.

Para medir su efecto se repite el análisis excluyendo todas las funciones afectadas, sin seleccionar por su firma. Quedan 427 funciones y 90.950 pares con 5.8.8, y 428 funciones y 91.377 pares con 6.0.4. Las dos colisiones completas y las tres coincidencias de nombre permanecen. Tampoco se produce un cruce de umbral debido a compresión. Los resultados detallados de esta sensibilidad se guardan separados.

En otro control retrospectivo se excluyen cuatro registros por extracción con direcciones iniciales de operación repetidas y otro de libpng con operaciones fuera de segmentos marcados como ejecutables (234 y 235 ocurrencias). Quedan 463 y 467 registros, con 106.952 y 108.810 pares de código recuperado distinto. Se mantienen los recuentos en los cortes 0,50, 0,75 y 0,90, las dos igualdades completas y las tres coincidencias adicionales de nombre. Los denominadores sí cambian.

El reductor de variables solo acepta las clases `arg` y `var`. Las listas actuales incluyen entradas de clase `reg`, que el código omite. Se observa esa omisión en 353 funciones de la primera extracción y 356 de la segunda, y también en la familia controlada. El adaptador conserva dichas clases para evaluar el algoritmo publicado, en lugar de reclasificarlas según una interpretación nueva. Las conclusiones sobre variables se entienden bajo esta regla efectiva de extracción.

Como comprobación secundaria se analizan los JSON distribuidos por el benchmark. De 649 registros, 177 se filtran, 146 carecen de CFG y 102 de variables; quedan 224 funciones y 24.976 pares. En esos datos vuelven a coincidir las mismas dos parejas dentro de la extracción, aunque el texto del CFG de cada pareja difiere del obtenido en las extracciones propias. No se suman esas observaciones a las nuevas como si fueran muestras independientes.

## 7. Vectores reconstruibles del depósito público

Se estudia el archivo bruto de Zenodo de Bucci y colaboradores [5-7]. En la campaña original se descargaron sus 29.071.158.824 bytes, se cotejó el MD5 publicado y se calculó SHA-256. El inventario comprende 5.489 perfiles de ClamAV, curl, Nmap, OpenSSL, UnRAR, Z3 y zlib. Se incluyen seis variantes de arquitectura, ocho combinaciones de compilador y versión y cinco niveles de optimización. Se recorre el inventario sin seleccionar por puntuación.

El depósito contiene metadatos de radare2 6.0.4, grafos, instrucciones y variables. Se reconstruye el vector de CCBHash a partir de esos datos; las firmas precalculadas de la variante del benchmark no se reutilizan. Los cuatro binarios de control permiten contrastar las conversiones de esquema con extracciones propias. Las comprobaciones incluyen 1.298 conversiones de destinos del CFG y 2.659 entradas de variables. La relación entre una variable y una función se resuelve por dirección: un nombre repetido no autoriza a trasladar las variables de otra función.

Cada función del registro de metadatos se asigna exactamente a una categoría. Los registros generales incluyen funciones cuyo CFG no aparece en los archivos de grafos. Además, algunas entradas de variables no corresponden a la dirección buscada. La tabla conserva esos casos en el recuento y distingue los vectores que pueden reconstruirse con las trece componentes. Se aplica el filtro del código original a los metadatos de cada función, sin añadir un mínimo de bloques nuevo. No se sustituyen datos ausentes por listas vacías.

| Registros del depósito | Funciones |
| --- | --- |
| Funciones registradas en finfo | 26.086.571 |
| Descartadas por el filtro original | 6.664.030 |
| Sin CFG exportado | 11.757.088 |
| Sin variables exportadas para su dirección | 441.379 |
| Vectores completos evaluados | 7.224.074 |

Cada registro se identifica por perfil y dirección. Hay 5.357 perfiles con al menos un vector completo. Los 7.224.074 registros evaluables representan el 27,69 % del inventario y el 37,19 % de los 19.422.541 que superan el filtro. Se desconocen las tasas en los registros sin información suficiente. Se cuentan por agrupación los 26.093.618.966.701 pares posibles, 39.981.119.871 internos y 26.053.637.846.830 entre perfiles. De ellos, 26.093.606.574.499 contienen código recuperado distinto. Las firmas incluyen los seis digests y los siete códigos y se comparan byte a byte.

Se identifican por SHA-256 tanto el vector previo a la compresión como el código recuperado. Este último identificador reúne la disposición relativa de los bloques y los bytes de sus instrucciones. Permite separar las coincidencias que repiten ese código de las que reúnen código recuperado diferente. Esa diferencia es una propiedad de los datos; la divergencia de comportamiento se demuestra en las familias controladas, no se deduce de un hash de bytes.

| Nivel de comparación | Representaciones distintas | Pares iguales | Pares con código diferente |
| --- | --- | --- | --- |
| Vector bruto (SHA-256) | 4.663.106 | 30.538.415 | 24.860.645 |
| Después de cuantizar (SHA-256) | 4.577.923 | 31.202.521 | 25.451.630 |
| Firma con digests de 2 bytes | 4.577.773 | 31.203.109 | 25.452.152 |
| Firma con digests de 4 bytes | 4.577.923 | 31.202.521 | 25.451.630 |
| Firma con digests de 8 bytes | 4.577.923 | 31.202.521 | 25.451.630 |

La última columna permite atribuir las coincidencias por etapas. Antes de cuantizar ya aparecen 24.860.645 pares con código recuperado diferente e identificador de vector bruto igual. La cuantización añade 590.985. La compresión de textos añade 522, 0 y 0 pares para digests de dos, cuatro y ocho bytes, respectivamente. Las etapas se aplican en ese orden; sus incrementos no se suman como causas independientes por función.

Se comprueba que cada clase bruta está contenida en una sola clase cuantizada y que cada clase cuantizada está contenida en una sola clase de cada tamaño de digest. Esto permite restar los recuentos. Para cuatro y ocho bytes se verifica además la igualdad del número de clases respecto a la etapa previa. Así, las particiones coinciden en estos registros. No se presupone que los tres tamaños estén anidados entre sí en general. La igualdad previa se refiere a las claves SHA-256 declaradas.

### Desglose posterior por perfil y procedencia

| Ámbito de los pares | Vector bruto | Añade cuantizar | Añade comprimir | Total |
| --- | --- | --- | --- | --- |
| Mismo perfil | 0 | 0 | 112 | 112 |
| Entre perfiles | 24.860.645 | 590.985 | 410 | 25.452.040 |
| Total | 24.860.645 | 590.985 | 522 | 25.452.152 |

La tabla incluye solo pares con código recuperado distinto. La compresión de 16 bits añade el 0,00205 % de esas igualdades de firma. Dentro de un perfil las 112 igualdades requieren compresión. Ningún nombre recuperado se repite dentro de su perfil entre los registros incluidos, de modo que no puede haber igualdad interna del vector bruto ni del cuantizado. De los 522 pares añadidos, 314 tienen nombres diferentes, incluidos los 112 internos. En 48 de los 522 pares también difiere alguna de las siete cantidades antes de agruparlas. En esos casos intervienen tanto la cuantización como la compresión. La etapa de primera igualdad depende del orden de análisis.

| Unidad de recuento | Cantidad |
| --- | --- |
| Pares con el mismo proyecto y nombre | 24.383.639 |
| Pares internos de ClamAV | 18.956.557 |
| Registros con al menos una pareja de código distinto y firma igual | 3.105.981 |
| Registros con alguna pareja adicional al comprimir | 419 |
| Registros que solo tienen esas parejas al comprimir | 177 |

En las dos primeras filas el denominador es 25.452.152 pares. El 95,80 % comparte proyecto y nombre, una observación compatible con recompilaciones. El nombre interviene en la firma, por lo que su coincidencia no es una etiqueta independiente de origen. ClamAV aporta el 17,11 % de los vectores y el 74,48 % de los pares. Las clases grandes pesan cuadráticamente al contar pares. Las tres últimas filas cuentan una sola vez cada registro afectado entre los 7.224.074. No se mide la posición de los candidatos en una búsqueda ni la consecuencia de aceptar una coincidencia.

![Funciones reconstruidas por proyecto](figures/large_projects.png)

Figura 5. Funciones con las trece componentes reconstruidas, desglosadas por proyecto. Los perfiles sin vectores completos aportan cero a la figura. La tabla de cobertura de la sección 7 detalla las exclusiones.

El cálculo sobre grafos grandes utiliza un serializador en C que conserva el recorrido, la reasignación de identificadores y el orden del algoritmo original. Cuando un nodo se revisita, todas sus aristas ya se emitieron: actualizar su identificador sin volver a explorar esas aristas conserva exactamente la cola y la salida. Esta equivalencia se contrasta con el código original y una implementación Python en 66.476 casos, incluidos todos los grafos dirigidos de cuatro nodos, y en cinco casos adicionales dirigidos. La aceleración permite terminar la campaña manteniendo el modelo evaluado.

El recuento en NumPy reproduce el de SQL para los cinco niveles y sus particiones internas y externas. Se cotejan además los 50.568.518 valores numéricos con los intervalos y las tres firmas. El verificador del paquete reconstruye desde los metadatos guardados 15.528 casos, los tres primeros válidos por perfil o todos si hay menos de tres. Es una selección determinista, sin garantía de representatividad. Las advertencias de serialización afectan a 425.659 registros. Entre las igualdades de firma con código distinto, 373.693 pares tienen al menos un registro con aviso, incluidos cinco de los 522 añadidos por compresión. El verificador contrasta totales por perfil y recalcula los avisos de la muestra.

En la revisión 1.4.1 se repitió por separado la reconstrucción desde el archivo íntegro. Coincidieron los identificadores y las ocho columnas de los 7.224.074 registros, incluidos los avisos de cada fila. Se reprodujeron los recuentos en SQL. Esto acredita la reproducción a partir de los metadatos depositados. La fidelidad de cada desensamblado a su binario de origen queda fuera de esta prueba.

## 8. Grafos y comportamiento del comparador

La reducción del CFG pierde la diferencia entre los destinos etiquetados `fail` y `jump`. Intercambiarlos conserva el texto en el testigo guardado. También depende del orden de los bloques. La traslación de direcciones depende de una particularidad del serializador: ordena cadenas hexadecimales, no números. Trasladar uniformemente las direcciones puede cambiar el orden relativo de esos textos cuando cambia su longitud. El testigo con direcciones 0x10, 0xf0 y 0x100, desplazadas en 0x1000, produce una representación diferente. Por tanto, la invariancia ante traslación no es general.

El callgraph reasigna identificadores al revisitar nodos y depende del orden de las llamadas. Los casos de autorrecursión y recursión mutua terminan; las aristas duplicadas y los nodos no alcanzables tienen resultados caracterizados. La caracterización no es una representación canónica de todos los grafos isomorfos. Los testigos permiten distinguir cambios de estructura de cambios debidos al recorrido.

La comparación de archivos promedia el mejor candidato de cada función del archivo de partida. Es direccional y admite que varias funciones elijan el mismo destino. Un control con una función compartida y otra sin coincidencias da 1,00 en un sentido y 0,50 en el contrario. Para firmas completas y archivos no vacíos, en aritmética exacta la media vale uno si, y solo si, cada función de origen tiene al menos una firma idéntica entre los destinos: todos los pesos son positivos y cada puntuación está acotada por uno. Por tanto, el resultado expresa cobertura desde el origen; las funciones adicionales del destino y las multiplicidades no fuerzan correspondencia uno a uno. Los controles dirigidos y de reutilización comprueban estos casos.

Se comprueban las 8.192 combinaciones posibles de igualdad o desigualdad de las trece componentes, con un cálculo de referencia de pesos enteros. También se cotejan 2.016 parejas reales seleccionadas con una semilla fija y controles de comparación dirigida, empates y reutilización de candidatos. En aritmética de coma flotante la suma puede ser 1,0000000000000002. La igualdad del diccionario decide las colisiones completas. La familia compilada compara centésimas enteras. Para los cuatro binarios se usa una tolerancia de 10⁻¹² que reproduce los cortes decimales exactos. Sin tolerancia, con las claves en el orden de extracción de la API, al corte 0,90 se contarían 257 y 251 pares en vez de 258 y 252.

Los 35 grupos de comprobaciones de la API cubren repetibilidad, Unicode, persistencia, dimensiones de digest y entradas incompletas o vacías. Se exige que las trece componentes estén presentes para contar una colisión completa. Los controles de entradas inválidas guardan por separado las excepciones esperadas; las campañas con entradas válidas deben terminar sin fallos de procesamiento.

## 9. Qué queda demostrado

En las rutinas controladas, la igualdad exacta de firma es compatible con retornos distintos para cualquier entrada común de 32 bits. Eso impide usar la firma como certificado de igualdad de retorno. La misma coincidencia puede ser útil para localizar variantes de una rutina. Determinar un perjuicio requeriría fijar una decisión y medir sus consecuencias.

Los vectores de la familia de 256 rutinas coinciden antes de la compresión. Cambiar la longitud del digest no recupera lo omitido. En los datos reconstruidos, con cuatro y ocho bytes se observan las mismas clases de firma completa que antes de comprimir. En el dominio aislado de nombres hay una coincidencia a cuatro bytes. El efecto observado depende del dominio y del nivel de comparación.

En los registros reconstruibles, 474 pares adicionales requieren compresión textual sin diferencias numéricas y 48 requieren también cuantización. Los incrementos por etapa cuantifican igualdades dentro de este corpus. No descomponen los 24.860.645 pares de vector bruto igual entre inmediatos, orden, multiplicidad, saltos, código compartido y efectos de extracción. Los recuentos no permiten ordenar esos factores por importancia práctica. Tampoco estiman falsos positivos en malware.

El nombre y la arquitectura condicionan las cifras de la familia compilada. Para evaluar recuperación harían falta una tarea especificada, referencias independientes del nombre, variantes con y sin símbolos, medidas por consulta y una separación por proyectos o familias. Aquí se documentan límites de interpretación y resultados de las pruebas realizadas.

## Anexo. Reproducción y cierre de la revisión

### Entradas, entorno y adaptación

El objeto de estudio es el commit `fd40d49973f5129c171dc5849ec6a8bb5fdd88a0` de [CCBHash](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0). El SHA-256 de su archivo `ccbhash.py` es:

`a1d7857c84b262ef50d84e068400e9e2b715e2ec13d1ce6357a12545dd0d1b45`.

Ese valor corresponde a la copia de trabajo de Windows, con finales de línea CRLF. El fichero tal como está en el commit, con finales LF, tiene SHA-256 `5522164c0b595db171c74b298b79db23c7dff6185d0232c9c449deacf2946193`. Ambos contienen el mismo texto, y los scripts aceptan cualquiera de las dos formas.

Los fixtures se fijan al commit `6cfda141e0d8ce76d58f1c5e8fc9969b4ba8d8a3` de BinRankBench. Se conservan fuentes, licencias, SHA-256, opciones de análisis y JSON brutos. Los binarios propios son rutinas aritméticas de prueba. Los cuatro binarios públicos se analizan estáticamente; la emulación se limita a las rutinas controladas.

La campaña original usó Python 3.12.14 en Windows 11 Pro 10.0.26200, AMD Ryzen 7 PRO 4750U. Las 21 dependencias están fijadas en `study/requirements.txt`. La comprobación con Python 3.9.0, indicado por el repositorio, reproduce 4.260 transformaciones de vectores completos, los 243.363 digests textuales y los 70.007 valores numéricos; cinco sondas adicionales reproducen la API con radare2 5.8.8. Los números anteriores identifican exactamente las comprobaciones del intérprete.

La [distribución oficial de radare2 6.0.4](https://github.com/radareorg/radare2/releases/tag/6.0.4) se ejecuta con Wasmtime 49.0.0. El módulo WASI original queda identificado por su SHA-256. `prepare_wasi.py` añade únicamente un export para acceder al puntero mutable de pila existente; comprueba que todas las demás secciones, incluidas las de código y datos, permanecen idénticas. El host aumenta la memoria y sitúa allí una pila de 64 MiB antes de iniciar el módulo. Se montan las bases de datos de tipos de la misma distribución. Es una configuración del entorno de ejecución documentada y reproducible, utilizada en las campañas con radare2 6.0.4.

La compilación utiliza Zig 0.14.1 / Clang 19.1.7. El archivo bruto público conserva la licencia CC BY 4.0 y su atribución; su SHA-256 es `3446d7e1cbf8a8c31e9b66f0509ffa87f218c17c778de06635e686b79a6345e1`. Los miembros utilizados se cotejan con sus CRC y tamaños. Las columnas completas de firmas, sus identidades y sus hashes constan en `study/results/large/portable_data.json`.

La adaptación de esquema está en `study/compat.py`. Sus reglas y las capturas originales permiten examinar cada conversión. El alojamiento WASI y sus hashes se describen en `study/results/runtime_resolution.json`. El código original de CCBHash no se parchea.

### Cobertura y verificaciones

| Campaña | Evidencia de cierre |
| --- | --- |
| Siete cantidades e intervalos | 70.007 valores, todas las fronteras, saturación y 278 testigos |
| Compresión textual | 243.363 registros de texto, deduplicados por dominio; digests de 2/4/8 bytes y 18 testigos completos |
| Primera colisión y equilibrio de bits | 200 búsquedas, 2.000 réplicas Monte Carlo y 80 contrastes con Holm |
| Familia aritmética | 256 PE, 8.192 emulaciones y 1.024 llamadas públicas de API |
| Casos adicionales | Siete rutinas, 224 emulaciones y cinco parejas en dos versiones |
| Familia compilada | 1.280 funciones; cuatro arquitecturas; cinco optimizaciones; 20.480 emulaciones y 818.560 parejas |
| Atributos compartidos | Seis estratos, 120.000 vectores distintos y tres tamaños de digest |
| Binarios públicos de control | Dos extracciones completas, bytes cotejados y todos los pares recalculados |
| Depósito público, casos reconstruibles | 5.489 perfiles; 7.224.074 vectores; todos los pares contados y verificación NumPy independiente |
| Equivalencia del acelerador | 66.476 comparaciones con el original, cinco casos dirigidos y controles de esquema |
| Sensibilidad del CFG | Exclusión completa de funciones con destinos externos en ambas versiones |
| Contratos de API | 35 grupos de aserciones y las 8.192 combinaciones del comparador |
| Intérprete original | Paridad del núcleo con Python 3.9.0 y cinco sondas de API |
| Revisión lógica y matemática | Pesos racionales, retornos simbólicos de los PE y refinamiento de todas las particiones |

Los verificadores cotejan resultados guardados, capturas, curvas, clases de igualdad y tablas. En la revisión 1.4 se añadieron `verify_returns.py` para los objetos aritméticos y `reanalysis.py` para las comparaciones posteriores al protocolo. Las comprobaciones son internas. La automatización de recuentos no garantiza por sí sola la idoneidad de las etiquetas o la validez externa.

`publication_audit.py` añade una revisión de los argumentos: suma racional de pesos, 202 filas de métricas y selección del umbral con aritmética exacta, expresiones simbólicas recuperadas de los PE y clasificación de los pares por etapas. Los recuentos se repiten con enteros Python. Su explicación y salida constan en `study/REVISION_PUBLICACION.md` y `study/results/publication_audit.json`.

La revisión 1.4, con Python 3.12.13 en macOS arm64, emplea los objetos y capturas archivados de la versión 1.3 y repite las emulaciones de las familias propias. Recuenta las columnas portables y verifica la muestra disponible. Se conservan de la campaña original la compilación, las extracciones de radare2 y el procesamiento del archivo bruto de 29 GB. Las comprobaciones históricas de Windows se identifican en la guía de reproducción. La revisión de código, análisis y redacción ha contado con asistencia de IA.

En la revisión 1.4.1 se repitió el cálculo del depósito en macOS y se probaron los intérpretes de Windows con Wine 11.0. Con la API sin adaptar se obtuvieron 256 resultados vacíos en 5.8.8 y 256 errores de clave en 6.0.4 para Windows. Ninguno produjo firma. Las 1.024 llamadas con adaptador reprodujeron las firmas previstas con 5.8.8 y 6.0.4 WASI. El alcance y las diferencias de ejecución se detallan en `study/replica`. Los contrastes retrospectivos figuran en `study/contraste`.

### Cómo repetirlo

En Windows, desde la raíz del paquete y con Python 3.12:

```powershell
./study/setup.ps1 -Python 'python'
./study/run_all.ps1 -Python 'python' -ReextractControlled
```

Las órdenes anteriores describen la campaña original en Windows con los recursos de terceros del paquete completo. No se han probado de extremo a extremo en esta revisión. La regeneración desde cero incluye el archivo bruto de 29 GB. Para verificar los resultados sin regenerarlos puede utilizarse el procedimiento siguiente sobre una copia del paquete 1.4.1.

Primero comprobar el manifiesto con `python study/provenance.py --verify-manifest`. Después ejecutar `python study/review_saved.py` con Python 3.12 y las dependencias de revisión. Se requieren las columnas, los resúmenes por perfil, las muestras y los controles incluidos en el paquete. La guía detalla las dependencias, el alcance y las órdenes por separado. Los verificadores escriben evidencia nueva en la copia de trabajo.

El paquete completo contiene el manuscrito, PDF, figuras PNG/SVG/PDF, CSV, JSON brutos, testigos, scripts, entradas y licencias. Excluye herramientas descargables y los resultados externos de `evaluation/intermediate`, `evaluation/output` y `evaluation/build_output` de BinRankBench, que no son necesarios para estas campañas. SHA-256 detecta cambios de fichero; el manifiesto no se presenta como firma digital ni sello de tiempo independiente.

La versión 1.3 de los datos de partida está archivada en [Zenodo](https://doi.org/10.5281/zenodo.24406637). La [entrega 1.4.1](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v1.4.1) identifica esta revisión por separado.

## Referencias

[1] Pérez Jiménez, P.; Onieva González, J. A.; Fernández, G. (2022). *CCBHash (Compound Code Block Hash) para Análisis de Malware*. XVII RECSI, pp. 168-173. [Texto de los autores](https://www.nics.uma.es/wp-content/papers/2033.pdf).

[2] Onieva, J. A.; Pérez Jiménez, P.; López, J. (2024). *Malware similarity and a new fuzzy hash: Compound Code Block Hash (CCBHash)*. Computers & Security 142, 103856. [DOI](https://doi.org/10.1016/j.cose.2024.103856).

[3] Ross, N.; Olukoya, O.; Martínez del Rincón, J. *On the limitations of fuzzy hashing for malware similarity: an analysis of vulnerable code detection in malware*. TrustCom 2025, pp. 332-343; publicación institucional 2 de febrero de 2026. [DOI](https://doi.org/10.1109/Trustcom66490.2025.00044), [ficha y resumen de QUB](https://pure.qub.ac.uk/en/publications/on-the-limitations-of-fuzzy-hashing-for-malware-similarity-an-ana/).

[4] Ross, N. et al. *fuzzy-vulnerable-malware*. [Repositorio de evaluación](https://github.com/nross12/fuzzy-vulnerable-malware).

[5] Bucci, V.; Olukoya, O.; Martínez del Rincón, J. (2026). *Bridging the compilation gap: a taxonomy and evaluation of fuzzy hashes for binary function similarity analysis*. Computers & Security 171, 105077. [Texto institucional](https://pureadmin.qub.ac.uk/ws/files/706016442/Bridging_the_compilation_gap_2026.pdf), [DOI](https://doi.org/10.1016/j.cose.2026.105077).

[6] Bucci, V. et al. *BinRankBench*, commit `6cfda141e0d8ce76d58f1c5e8fc9969b4ba8d8a3`. [Repositorio](https://github.com/valbucci/binrankbench).

[7] Bucci, V. et al. (2026). *Dataset for Bridging the compilation gap*. [Zenodo, DOI 10.5281/zenodo.20439493](https://zenodo.org/records/20439493).

[8] Breitinger, F. et al. (2014). *Approximate Matching: Definition and Terminology*. NIST SP 800-168. [Documento oficial](https://csrc.nist.gov/pubs/sp/800/168/final).

[9] Martín-Pérez, M.; Rodríguez, R. J.; Breitinger, F. (2021). *Bringing order to approximate matching: Classification and attacks on similarity digest algorithms*. FSI Digital Investigation 36, 301120. [DOI](https://doi.org/10.1016/j.fsidi.2021.301120).

[10] Göbel, T.; Uhlig, F.; Baier, H.; Breitinger, F. (2022). *FRASHER: A framework for automated evaluation of similarity hashing*. FSI Digital Investigation 42, 301407. [DFRWS, artículo y presentación](https://dfrws.org/presentation/frasher-a-framework-for-automated-evaluation-of-similarity-hashing/).

[11] Botacin, M. et al. (2021). *Understanding uses and misuses of similarity hashing functions for malware detection and family clustering in actual scenarios*. FSI Digital Investigation 38, 301220. [DOI](https://doi.org/10.1016/j.fsidi.2021.301220).

[12] Pérez Jiménez, P. *CCBHash*, implementación objeto del estudio. [Commit fijado](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0).
