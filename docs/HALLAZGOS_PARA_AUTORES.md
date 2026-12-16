# Hallazgos técnicos y propuestas para CCBHash

Este documento resume, para quienes mantienen CCBHash, qué observa el estudio en la implementación pública y qué cambios podrían abordar cada efecto. Las referencias de línea corresponden a `ccbhash-src/ccbhash.py` en el commit `fd40d49973f5129c171dc5849ec6a8bb5fdd88a0`, que el estudio conserva sin modificar.

Se distinguen la igualdad exacta de firma, la divergencia del retorno y el coste de una decisión. Un resultado distinto puede ser compatible con una recuperación útil de código similar. Las propuestas se presentan como hipótesis por evaluar, salvo la simetrización de `compare_files` (hallazgos 10 y 12), cuyo efecto ya queda medido empíricamente sobre malware real de Windows. Este documento conserva los hallazgos 1 a 11 e incorpora en el hallazgo 12 la evaluación de `compare_files`, corte `0,58`, atribución en 32/64 bits y diferencias en ensamblador en ejecutables de Windows.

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
| 12 | Falsas alarmas en ejecutables de Windows (`1` función exacta y `compare_files` a `0,58`) y diferencias de código | Uso operacional y atribución | `Estudio-CCBHash.pdf`, `REVISION_INTEGRADA.md`, `CCBHash-Revision-integrada.zip` |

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

En el depósito de metadatos de 7,22 millones de registros (base 1.5), la compresión añade 522 de los 25.452.152 pares con código recuperado distinto y firma completa igual (en la extracción directa completa sobre los 19,35 millones de funciones ELF añade 126.714 de los 97.842.214 pares). De aquellos 522 del depósito, 112 corresponden al mismo perfil y 410 a perfiles distintos. Las 112 igualdades internas dependen de la compresión del nombre. El peso relativo en el agregado no cuantifica un coste práctico. Tampoco se sabe qué fracción de las igualdades previas se debe a cada una de las observaciones 1 a 3.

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

## 12. Evaluación en malware PE real: `1` función exacta, `compare_files`, atribución y divergencia real

Se evaluaron de forma estática `1.513` referencias completas de 44 familias de malware de Windows y `170` infectores (6 grupos; `311` de `1.994` quedaron incompletas) frente a dos lotes de programas sanos (`459` iniciales y `964` completos de `1.248` admitidos en el ampliado), midiendo tanto la regla de **1 función exacta** como el comparador oficial de archivos **`compare_files`** (`3.432.123` funciones en `3.106` ejecutables completos, cotejado contra `ccbhash.py` hasta `4,89 × 10⁻¹³`).

**Efecto medido.**
- **Igualdad exacta de 1 función:** `30/459 (6,54 %)` y `501/964 (51,97 %)`, con solo `1/30` y `12/501` dependientes en exclusiva del recorte final. De las `210.245` parejas en la unión con infectores, los catálogos por bytes e instaladores explican `8.173` (`6.453` librerías CRT/UCRT y MFC, `1.603` NSIS e Inno Setup incluidas las `224` que parecían un huésped común y `117` UPX), y las tablas de clases C++ añaden `85.948` en 32 bits y `221` en 64 bits (`103` archivos PE64), dejando `115.903` sin origen identificado (al menos `73` grupos independientes de funciones; `305/964` incluso descartando toda tabla dudosa). De las `116.124` parejas tras el paso de 32 bits (`22.459` de iguales bytes y `93.665` con distinto código máquina), `6.711` cambian una instrucción en la misma posición, `2.184` cambian constantes fijas (`8.895` de igual longitud) y `2.136` difieren en número de instrucciones (`194` programas sanos ampliados).
- **`compare_files` y corte `0,58`:** al buscar la familia más parecida entre las `1.513` muestras de malware, el primer candidato acierta la familia en el **`88,24 %`** (`ab`), **`89,16 %`** (media) y **`89,29 %`** (mínimo; `89,70 %` en familias con al menos 25 muestras). En cambio, al cruzar programas sanos contra esas `1.513` muestras con el corte `0,58` se marcan **`221/459 (48,15 %)`** en el lote inicial y **`671/964 (69,61 %)`** (`sano → malware`) o **`889/964 (92,22 %)`** (`malware → sano`) en el ampliado (`ba > ab` en `712/964` programas sanos, diferencia media `0,105`).
- **Mejora comprobada al exigir ambos sentidos:** sustituir `compare_files` dirigido por `min(ab, ba)` rebaja las falsas alarmas a `0,58` desde `69,61 %` (y `92,22 %` en sentido inverso) hasta **`38,17 %`** (`368/964`), sube el acierto de familia más cercana (`88,24 %` a `89,29 %`) y reduce los cruces entre familias distintas por encima de `0,58` del `55,92 %` al `36,02 %` (pasando del `91,21 %` al `88,24 %` en misma familia). Ni quitar el peso del nombre ni retirar las funciones atribuidas evita por sí solo las alarmas a `0,58` (`651/945 = 68,89 %` en `ab` sobre los 945 programas que conservan funciones restantes).

**Propuestas prioritarias.** (1) Simetrizar `compare_files` mediante `min(ab, ba)` o media simétrica; (2) calibrar el umbral según el tamaño de la base de referencia y filtrar funciones comunes/bibliotecas; (3) incorporar constantes y multiconjunto/orden de opcodes junto con los ajustes de CFG/radare2 de los hallazgos 1–11.

## Lo que no se afirma

- Las tasas de falsas alertas medidas en las dos series PE describen únicamente esas selecciones y las reglas evaluadas (`1` función exacta y `compare_files` por umbral); no equivalen a un muestreo aleatorio de todo el software de Windows.
- Una coincidencia de firma, biblioteca, instalador, empaquetador o tabla virtual C++ no prueba equivalencia de comportamiento, compilador, versión, malicia ni parentesco entre familias.
- Las muestras PE no se ejecutaron: la divergencia de retorno exacta se demuestra en las familias aritméticas controladas, y en PE real se acredita divergencia estructural explícita de instrucción y constante pura en `8.895` parejas (`11.031` incluyendo distinta longitud).
- Salvo la simetrización de `compare_files` (evaluada empíricamente sobre los 3.106 ejecutables de Windows), las demás propuestas de rediseño son puntos de partida para que los autores midan su equilibrio precisión/sensibilidad.
