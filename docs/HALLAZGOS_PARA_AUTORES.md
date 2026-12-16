# Hallazgos técnicos y propuestas para CCBHash

Este documento resume, para quienes mantienen CCBHash, qué observa el estudio en la implementación pública y qué cambios podrían abordar cada efecto. Las referencias de línea corresponden a `ccbhash-src/ccbhash.py` en el commit `fd40d49973f5129c171dc5849ec6a8bb5fdd88a0`, que el estudio conserva sin modificar.

Se distinguen la igualdad exacta de firma, la divergencia del retorno y el coste de una decisión. Un resultado distinto puede ser compatible con una recuperación útil de código similar. Las propuestas se presentan como hipótesis por evaluar. Esta revisión 1.6 conserva intactos los hallazgos 1 a 11 y añade el balance del contraste PE en Windows y la atribución de falsas alertas (sección 12).

Cada hallazgo indica su evidencia en `study/results` y la sección del manuscrito (`output/ESTUDIO_CCBHASH.md`) donde se explica.

## Resumen

| # | Hallazgo | Tipo | Evidencia |
| --- | --- | --- | --- |
| 1 | La componente de operaciones omite el valor de los inmediatos | Diseño de la representación | `controlled/`, sección 3 |
| 2 | Las operaciones se reducen a un conjunto: sin orden ni frecuencia | Diseño de la representación | `adversarial/`, sección 3 |
| 3 | El par de condiciones estudiado recibe el mismo tipo | Diseño de la representación | `adversarial/`, sección 3 |
| 4 | Digests textuales de 16 bits | Parámetro | `core/`, sección 4 |
| 5 | La serialización del CFG pierde `fail`/`jump` y ordena direcciones como texto | Serialización | `audit/`, sección 8 |
| 6 | El callgraph no es una forma canónica | Serialización | `audit/`, sección 8 |
| 7 | Las variables de clase `reg` se descartan | Compatibilidad con radare2 actual | `audit/`, sección 6 |
| 8 | El esquema JSON de radare2 ha cambiado | Compatibilidad | `probe.json`, sección 2 |
| 9 | Bucle de reintento sin límite | Robustez | `contracts.json` |
| 10 | La comparación de ficheros es direccional | Semántica del comparador | `contracts.json`, sección 8 |
| 11 | Suma de pesos en coma flotante | Detalle numérico | `contracts.json`, sección 8 |
| 12 | Falsas alertas por coincidencia exacta de una sola función en programas PE | Uso operacional y atribución | `REVISION_INTEGRADA.md`, `CCBHash-Revision-integrada.zip` |

## 1. La componente de operaciones omite el valor de los inmediatos

`_get_opcodes` (líneas 142-174) solo usa el campo `type` de cada instrucción. La componente de operaciones no incluye su valor explícito. En la familia controlada el cambio deja intactos los trece atributos. En otras funciones podría modificar indirectamente el análisis.

**Efecto medido.** 256 rutinas x86-64 que calculan `3(x + c) - 1 mod 2^32`, con `c` de 0 a 255, reciben la misma firma. Ningún par devuelve el mismo valor para ninguna entrada de 32 bits: la diferencia es `3(c - d)`, que nunca es cero módulo `2^32`. La colisión se mantiene con digests de 4 y 8 bytes, porque los textos ya eran iguales antes de comprimir.

**Hipótesis.** Evaluar qué información adicional aportan las constantes, midiendo conjuntamente la recuperación entre compilaciones y los casos con retorno distinto. Agrupar por magnitud tampoco diferencia todos los valores de la misma clase. No se ha comprobado que se conserve la tolerancia a recompilaciones.

## 2. Las operaciones se reducen a un conjunto, sin orden ni frecuencia

En las líneas 168-172 solo se serializan las claves del diccionario de recuentos, así que el número de apariciones de cada tipo se calcula pero se descarta.

**Efecto medido.** Intercambiar multiplicación y resta (`3x-1` frente a `3x-5`), o cambiar una suma por una resta sin alterar el conjunto de tipos (`3x-1` frente a `3x-3`), produce firmas completas iguales.

**Hipótesis.** Comparar la representación actual con resúmenes de frecuencia y orden local, incluyendo el efecto sobre la recuperación de variantes conocidas y el coste de almacenamiento. Este estudio no mide el rendimiento de esas alternativas.

## 3. El par de condiciones estudiado recibe el mismo tipo

radare2 clasifica `je` y `jne` con el mismo `type`, `cjmp`. Además, la línea 160 (`"jmp" in ins_type`) agrupa `cjmp` con `jmp` y con el resto de variantes de salto.

**Efecto medido.** Invertir `je` por `jne` intercambia los retornos 1 y 2 para toda entrada, y la firma completa no cambia.

**Alcance.** En el par ensayado, ambas instrucciones son condicionales y pertenecen a la misma familia de igualdad. Distinguir solo los saltos condicionales de los incondicionales, o solo la familia de condición, no separaría este par. La utilidad de conservar la polaridad debe evaluarse con ejemplos de ramas equivalentes y diferentes.

## 4. Digests textuales de 16 bits

La función de la línea 176 fija dos bytes por defecto y la línea 191 pasa la longitud elegida a BLAKE2b mediante `digest_size=n_digits`.

**Efecto medido.** En los dominios de 65.536 textos hay entre 32.582 y 33.204 pares coincidentes a dos bytes. En 200 búsquedas sobre nombres distintos, la mediana hasta la primera repetición de un digest de 16 bits fue de 314,5 nombres evaluados. Con cuatro bytes aparece un solo par de nombres, diferente a dos bytes. El aumento de longitud reduce el total en estos ensayos, pero puede introducir otras parejas.

En el depósito, la compresión añade 522 de los 25.452.152 pares con código recuperado distinto y firma completa igual. De ellos, 112 corresponden al mismo perfil y 410 a perfiles distintos. Las 112 igualdades internas dependen de la compresión del nombre. El peso relativo en el agregado no cuantifica un coste práctico. Tampoco se sabe qué fracción de las igualdades previas se debe a cada una de las observaciones 1 a 3.

**Hipótesis.** Con cuatro y ocho bytes no se observaron igualdades adicionales de firma completa en este depósito. El tamaño nominal pasaría de 16 a 28 o 52 bytes al ampliar los seis digests, suponiendo empaquetado binario sin relleno. No equivale al tamaño real de un diccionario Python. Priorizar componentes requeriría comparar su incidencia y coste en la tarea de interés.

## 5. La serialización del CFG pierde `fail`/`jump` y ordena direcciones como texto

En la línea 126, los destinos de cada bloque se ordenan como cadenas hexadecimales.

**Efecto medido.**
- Intercambiar los destinos `fail` y `jump` conserva el texto en el ejemplo de grafo. El ensayo comprueba una propiedad del serializador. No ejecuta programas obtenidos por ese intercambio.
- El orden lexicográfico no coincide con el numérico cuando cambia la longitud de la cadena: con `0x10`, `0xf0` y `0x100`, una traslación uniforme de `0x1000` cambia la representación. La invariancia ante traslación, por tanto, no es general.
- La auditoría encuentra 54 destinos fuera de la función en 41 funciones (radare2 5.8.8). En ese caso se imprime un aviso y la arista se pierde (líneas 131-137). El aviso dice "callgraph" aunque se trate del CFG.

**Propuesta.** Etiquetar las aristas (`0:1f,2j;`), ordenar por valor numérico o por identificador relativo, y representar los destinos externos con un marcador explícito en lugar de omitirlos.

## 6. El callgraph no es una forma canónica

`_get_callgraph` (líneas 60-103) reasigna el identificador de un nodo cada vez que sale de la cola (línea 80), y el resultado depende del orden de las llamadas.

**Efecto medido.** Los casos de autorrecursión y recursión mutua terminan, y los nodos no alcanzables y las aristas duplicadas tienen un resultado caracterizado. Pero grafos isomorfos pueden serializarse de forma distinta, y de los 65.536 grafos dirigidos de cuatro vértices salen 32.114 textos distintos. Las 33.422 repeticiones son registros excedentes. Con raíz 0 y destinos por índice, ningún texto junta dos topologías alcanzables distintas hasta isomorfismo con raíz en este dominio.

**Hipótesis.** Evaluar por separado la estabilidad ante cambios de orden y la distinción de estructuras no isomorfas. Una huella de grafos de iteraciones limitadas no constituye por sí misma una forma canónica.

## 7. Las variables de clase `reg` se descartan

`_get_variables` (líneas 36-43) solo acepta las clases `arg` y `var`. Con radare2 actual, los argumentos en registro llegan con clase `reg` y se omiten.

**Efecto medido.** Ocurre en 353 de 468 funciones (5.8.8) y en 356 de 472 (6.0.4) de los binarios de control, y en toda la familia controlada.

**Hipótesis.** Documentar qué versión y esquema se soportan, y contrastar el papel de cada variable con una referencia independiente. La ubicación en registro por sí sola no acredita que toda entrada sea un argumento.

## 8. El esquema JSON de radare2 ha cambiado

El código espera `offset` en `aflj` y en los bloques de `agj`, y `bpvars`/`spvars`/`regpvars` en `afij`. En las capturas del estudio, radare2 5.8.8 conserva `offset`, pero usa `regvars` en lugar de `regpvars`. Con 6.0.4, la dirección pasa a `addr` y `afij` no incluye las variables, que se obtienen con `afvj`. En la sonda sin adaptador con 5.8.8, la implementación se ejecuta, pero descarta la función con `Error to get variables` y devuelve un resultado vacío (`probe.json`).

En una repetición con los ejecutables de Windows bajo Wine 11.0 en macOS, `calculate_ccbhash` sin adaptar devolvió 256 diccionarios vacíos con 5.8.8. Con 6.0.4 para Windows las 256 llamadas terminaron en `KeyError` al solicitar `offset`. Estos casos carecen de firma y se excluyen del recuento de colisiones. La campaña histórica de Windows 11 había registrado un fallo de arranque de 6.0.4. El entorno de ejecución importa.

El estudio usa un adaptador explícito (`study/compat.py`) que solo renombra claves y obtiene las listas reales de `afvj`, sin tocar reductores, intervalos, digests ni pesos.

**Propuesta.** Documentar la versión de radare2 soportada, o incorporar una capa de normalización similar y probarla en integración continua contra una versión fijada.

## 9. Bucle de reintento sin límite

En las líneas 259-262 (y en 318-321 y 497-500) se repite `aaa` y `aflj` mientras la lista de funciones esté vacía. Si un fichero no contiene funciones detectables y la lista sigue vacía, el bucle no termina.

**Propuesta.** Limitar los reintentos y lanzar una excepción descriptiva. Conviene además cerrar la instancia de `r2pipe` en cada reintento, porque ahora se abre una nueva sin cerrar la anterior.

## 10. La comparación de ficheros es direccional

`compare_files` (líneas 359-395) toma, para cada función del primer fichero, su mejor candidata en el segundo, y promedia. Varias funciones pueden elegir la misma candidata.

**Efecto medido.** La comparación dirigida de los controles da 1,00 en un sentido y 0,50 en el contrario. Para firmas completas y ficheros no vacíos, en aritmética exacta, el promedio es uno si y solo si cada firma de origen aparece en el destino. Un destino puede servir para varios orígenes.

**Propuesta.** Documentar que la medida es de cobertura desde el origen, y ofrecer una variante simétrica (media de ambos sentidos) o con asignación uno a uno.

## 11. Suma de pesos en coma flotante

Los pesos suman 1 en decimal, pero la suma en coma flotante puede dar `1.0000000000000002`, de modo que una comparación `score == 1` o `score >= umbral` puede depender del orden de suma.

**Propuesta.** Expresar los pesos en centésimas enteras (25, 16, 15, ...) y dividir solo al presentar el resultado.

## 12. Falsas alertas por coincidencia exacta en programas PE y papel del código compartido

En la ampliación 1.6 se evaluó la regla de igualdad exacta de los trece componentes a nivel de archivo (basta una función coincidente; cada archivo cuenta una vez) frente a 1.513 referencias completas de 44 familias de malware PE y 170 archivos de seis grupos de infectores (aparte; 311 de 1.994 quedaron sin lectura completa).

**Efecto medido.** Se marcaron **30/459 (6,54 %)** controles en la serie inicial (440 MSYS2) y **501/964 (51,97 %)** en la ampliada (284 de 1.248 admitidos sin lectura completa). Solo **1/30** y **12/501** alertas dependen exclusivamente de la reducción final; 29 y 489 se mantienen al exigir rasgos originales idénticos. De las 210.245 parejas examinadas en la unión (31 y 510 controles), el criterio estricto por bytes e instaladores explica 8.173 (6.453 bibliotecas CRT/UCRT y MFC, 1.603 NSIS/Inno —incluidas las 224 de posible huésped— y 117 UPX), y el contraste estructural separado de C++ en 575 archivos de 32 bits añade 85.948 (16.322 `type_info`, 11.984 primera entrada de tabla virtual y 57.642 métodos por posición), quedando **116.124 parejas sin resolver** en 24/459 y 404/964 controles principales (con un mínimo demostrado de 73 combinaciones disjuntas de patrones; 305/964 incluso retirando toda ambigüedad de tabla virtual).

**Hipótesis.** En comparación a nivel de archivo, una regla de coincidencia exacta de una sola función amplifica las coincidencias incidentales por código compartido (bibliotecas, instaladores, metadatos C++) y por generalización de rasgos en funciones cortas o estructuralmente comunes. Separar el filtrado de bibliotecas/instaladores, ponderar por tamaño/unicidad de función y evaluar umbrales sobre conjuntos representativos son líneas naturales que corresponde validar a los autores.

## Lo que no se afirma

- Las tasas de falsas alertas medidas en las dos series PE (`30/459` y `501/964`) describen únicamente esas selecciones y la regla de igualdad exacta en los trece componentes; no se generalizan al software de Windows en conjunto ni al umbral de similitud de `0,58`.
- Una coincidencia de firma, de biblioteca, de instalador, de empaquetador o de tabla virtual C++ no prueba equivalencia de comportamiento, compilador, versión, malicia ni parentesco entre familias.
- La divergencia de comportamiento solo se afirma donde se ha demostrado: en las familias controladas, mediante una fórmula de retorno, emulación y ejecución simbólica.
- Las propuestas no se han evaluado en este estudio. Son puntos de partida para que los autores midan su efecto en la tarea para la que se diseñó CCBHash.
