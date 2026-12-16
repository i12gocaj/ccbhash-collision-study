# Revisión 2.0 · 16 de diciembre de 2026

Entrega unificada y visual (`Estudio-CCBHash-2.0.pdf`, 7 páginas con 5 figuras generadas desde datos verificados, y `CCBHash-Sintesis.pdf`, 2 páginas) que resuelve los flancos abiertos tras la `v1.6`.

- **Evaluación completa de `compare_files` y umbral `0,58` en malware PE real:** extracción verificada de los 13 componentes exactos de `3.432.123` funciones en `3.106` PE completos (`0` fallos; cotejado en 100 parejas contra `ccbhash.py` hasta `4,89 × 10⁻¹³`). Cálculo exacto de `2.394.909` parejas control–malware y `1.143.828` parejas malware–malware (curvas ROC/AUC, vecino más cercano top-1 `88,24–89,29 %`, falsas alertas a `0,58` del `69,61 %` en `ab` y `92,22 %` en `ba`, mejora demostrada al simetrizar con `min(ab, ba)` hasta `38,17 %` de falsas alertas y `89,29 %` top-1, e invariancia frente a quitar el nombre o funciones atribuidas).
- **Extensión a PE de 64 bits (`pe64_rtti.json`):** contraste estructural C++ `PE32+` (`sig=1`, `pSelf`, 16 mutaciones sintéticas rechazadas) sobre los `130` archivos residuales de 64 bits (`103` con RTTI) frente a las 9 bibliotecas VC++ x64 firmadas (`221` parejas adicionales: `3` clase y `218` método → `115.903` pendientes).
- **Auditoría estructural real con Capstone (`divergencia_pe.json`):** clasificación exacta de las `93.665` parejas residuales con código distinto (`82.634` solo registros/direcciones, `6.711` distinta operación, `2.184` distinta constante inmediata pura, `2.136` distinto número de instrucciones; `194` controles ampliados con divergencia explícita).
- **Estadística avanzada (`estadistica_avanzada.py`):** bootstrap por clúster (`50.000` remuestreos sobre `921` clústeres Jaccard y `922` de código), cotas exactas de Manski sobre los `1.248` admitidos, sensibilidad *leave-one-family-out* (identificando `msys-2.0.dll`/GNU `coreutils` en el `grupo 8` como origen del `100 %` de las 18 alertas MSYS2) e invariancia al excluir las 5 familias `< 25`.
- **Verificación completa en Windows Server 2025 x64 (`49862088566` y `49883648683`):** ejecución nativa de los 6 verificadores controlados y reconstrucción completa de los `36` bloques (`433` segmentos, `5.489` perfiles, `7.224.074` filas, `576.704` diagnósticos) con **`0` diferencias bit a bit** respecto a Windows 11 ARM64 (`Publico/Windows-x64.json`).
- **Verificación integral sin conexión:** `comprobar.py` audita `178` archivos (incluyendo `Windows-x64.json`, `estadistica_avanzada.py` y `comparacion_archivos.py`), `57` pruebas sintéticas RTTI (`22` + `19` + `16`), `8` pruebas antifalsificación con recálculo de `SHA256.txt` y `0` huellas privadas.

# Revisión 1.6 · 16 de diciembre de 2026

Integra la revisión local 1.5 (`2ffbb1a`) con las ampliaciones verificadas del 14 al 16 de diciembre y empaqueta la entrega autónoma `CCBHash-Revision-integrada.zip` junto con `CCBHash-Sintesis.pdf` (2 páginas).

- Reproducción nativa en Windows 11 Enterprise ARM64 (compilación 26200) de los 7.224.074 registros y 5.489 perfiles desde los metadatos de Bucci y colaboradores.
- Extracción directa completa de los binarios públicos ELF de Cisco Talos (`19.422.541` elegibles, `5.244` sin firma en ambas extracciones, `97.842.214` parejas con código distinto, `1.402.986` por reducción final, `1.524.869` cambios de firma sobre `7.213.444` registros enlazados y ensayo de parejas etiquetadas Nmap/Z3).
- Contraste estático PE en Windows frente a `1.513` referencias completas de 44 familias y `170` infectores de 6 grupos (`311` de `1.994` fallidas documentadas): `30/459` (`6,54 %`) en la serie inicial y `501/964` (`51,97 %`) en la ampliada, con corrección documentada de `1/30` y `12/501` alertas dependientes exclusivamente de la reducción final.
- Atribución escalonada sobre las `210.245` parejas: criterio estricto por bytes e instaladores (`6.453` CRT/UCRT y MFC, `1.603` NSIS/Inno —incluidas las `224` de supuesto huésped— y `117` UPX → `202.072` pendientes) y contraste estructural separado de C++ en 575 archivos de 32 bits (`16.322` `type_info`, `11.984` `clase_publica` en posición 0 y `57.642` `metodo_publico` en posiciones ≥ 1 → `116.124` pendientes en `24/459` y `404/964` controles principales).
- Certificado exacto de cobertura mínima por testigos disjuntos (`73` combinaciones de patrones en `principal`, `43` en `infectores`, `79` en `union`, `98` por referencia), pruebas de sensibilidad por tamaño y ambigüedad de tabla virtual (`368/964` y `305/964`), verificación íntegra sin conexión (`python3 -I -B comprobar.py`), 7 pruebas negativas con recálculo de huellas y comprobación automática de ausencia de huellas privadas.

# Revisión 1.5 · 13 de diciembre de 2026

Base 1.4.1, commit `7c73c69ad811d55a348d136f8d1d4ddac2593bbd`. Se mantienen la implementación, la selección de los registros, el umbral y los recuentos anteriores.

- Se cuantifica cómo cambian los denominadores y la frecuencia al retirar cada proyecto y al excluir registros con avisos. Dos métodos comprueban la matriz de proyectos.
- Se miden 640 consultas con fórmulas de retorno conocidas. Se consideran empates, nombres, copias exactas y distintas arquitecturas.
- Se contrastan retornos de Adler-32 en datos de zlib. Se documentan selección, casos sin resultado, dependencia entre parejas y límites de emulación.
- Se reorganizan el manuscrito y el suplemento para que las conclusiones ocupen una página. Se corrigen dos notas bibliográficas de acceso a textos completos.
- La revisión de la evidencia guardada incorpora los nuevos controles, la verificación por perfil y los siete contrastes de la versión anterior.

# Revisión 1.4.1 · 13 de diciembre de 2026

Revisión a partir de la etiqueta v1.4. Las entradas, las reglas de puntuación y los recuentos principales se conservan.

- Se precisa la unidad de los desensamblados, el método de redondeo, la interpretación de las coincidencias de nombre y el dominio de grafos.
- Se separan las diferencias numéricas dentro de los 522 pares añadidos por compresión y se identifica qué pares tienen advertencias.
- Se verifican las advertencias por perfil y en cada CFG de la muestra. La salida distingue esos controles del recálculo integral del archivo original.
- Los controles adicionales de la revisión son retrospectivos. Sus programas y salidas se adjuntan en `study/contraste`.

- Se repite por separado la reconstrucción desde el archivo íntegro de Bucci y colaboradores. Se comparan las ocho columnas y los identificadores de cada fila con los datos distribuidos. Se documentan los ensayos bajo Wine, las diferencias de entorno y las salidas sin firma.
- El verificador adicional admite las dependencias de la carpeta de instalación de Windows. Los pasos de configuración de WASI atribuyen las incidencias históricas a la campaña de origen.

# Revisión 1.4 · 12 de diciembre de 2026

Punto de partida Git `561677a0d0efd61fdd4e701eb5c346763ecdb7c3`, con los datos de Zenodo 1.3. El depósito de esta versión se publicó en [Zenodo](https://zenodo.org/records/25158153).

- Se distingue la igualdad de firma de una divergencia demostrada de retorno y del perjuicio en una tarea operacional.
- Se añade comprobación afín de los 1.280 símbolos ELF y se repiten las emulaciones de las familias propias.
- Se separan nombre, arquitectura, pares de bytes idénticos, perfil, proyecto y presencia de alguna coincidencia por registro. Se declara el carácter retrospectivo de estos análisis.
- Se acota la afirmación sobre la ampliación de los digests y se precisa el modelo probabilístico de referencia.
- Se amplía el cotejo del manuscrito a 13 tablas numéricas y cinco CSV. Se incorpora el CSV de colisiones parciales.
- Se fija la copia LF del submódulo para el paquete y el verificador registra el hash real. El archivo de procedencia original identifica la campaña de 1.3. Los controles nuevos se registran por separado.

# Revisión 1.1 · 6 de octubre de 2026

Esta revisión conserva el objeto de estudio y todas las campañas originales. Añade controles y corrige afirmaciones que la primera versión no justificaba por completo.

- Radare2 6.0.4: se completa la evaluación mediante la distribución WASI oficial con un alojamiento de pila documentado. El ejecutable nativo de Windows sigue fallando; no se afirma que haya sido reparado.
- Python 3.9.0: se reproduce el núcleo y se realizan cinco sondas de API. Se elimina la limitación anterior de intérprete sin comprobar.
- API: se prueban ambas entradas públicas en los 256 binarios y las dos versiones de radare2, con adaptador explícito. Se añaden aserciones que impiden declarar éxito con funciones omitidas o workers fallidos.
- CFG: se corrige la afirmación general de invariancia por traslación. El orden lexicográfico de cadenas hexadecimales admite un contraejemplo que queda guardado en los contratos.
- Serialización: se cuantifican los destinos CFG externos y las variables ignoradas por kind. Se añade un análisis de sensibilidad que excluye todas las funciones con esos destinos. Los defectos originales se conservan como hallazgos, sin arreglar silenciosamente el algoritmo.
- Validación: se reconstruyen las características desde JSON bruto, se cotejan 94.285 instrucciones con los PE/ELF y se verifican todas las columnas y umbrales de pares. Los límites numéricos se extraen del AST original.
- Cobertura: se añaden siete rutinas adversarias/positivas, seis estratos de atributos compartidos, 278 testigos numéricos completos, 35 grupos de contratos y todas las 8.192 combinaciones de coincidencias del comparador.
- Estadística: se recalculan independientemente los 80 contrastes y Holm, el modelo discreto de primera colisión y su contraste Monte Carlo. Se verifica la generación por semilla de los 120.000 vectores estratificados.
- Documento: se reescribe la exposición con prosa seguida y una composición tipográfica en blanco y negro. Se mantienen la bibliografía y sus restricciones de acceso.

El cierre automático se refiere al protocolo declarado. No implica que se hayan probado todos los programas, que no pueda existir ningún error desconocido o que haya replicación externa.
