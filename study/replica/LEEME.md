# Repetición interna de la revisión 1.4.1

Esta comprobación posterior al protocolo distingue la repetición desde el archivo de Bucci y colaboradores, el recuento desde las columnas distribuidas y las pruebas de compatibilidad. Parte de la misma evidencia de origen. No se ha obtenido una replicación externa.

## Del archivo bruto a las filas

Se utilizó el archivo de metadatos de [Zenodo](https://zenodo.org/records/20439493) identificado en [large_deposit.json](../results/large_deposit.json). Se descargó por rangos. Dos intervalos de la comprobación anterior se reutilizaron, los primeros 67.108.864 bytes y el intervalo desde el desplazamiento 28.977.711.110 hasta el final. Se comprobaron los 29.071.158.824 bytes reunidos mediante MD5 y SHA-256. Los valores coincidieron con el MD5 del depósito y el SHA-256 de la campaña original.

Se contrastaron las 42.779 entradas de tamaño positivo del inventario por ruta, tamaño, tamaño comprimido consignado, CRC, bloque y método. Se leyeron los 21.824 miembros necesarios para el cálculo, con comprobación individual de longitud y CRC. Se procesaron los 36 bloques en macOS arm64 con Python 3.12.13 y 7-Zip 26.06. El orden de procesamiento fue el bloque final y después los bloques 0 a 34. Los miembros de un perfil repartidos entre bloques se reunieron antes de procesarlo. Se usaron ficheros temporales comprimidos para los CFG. El programa de la campaña recibió el mismo contenido descomprimido en cada línea. Se compiló el serializador C para arm64 con Apple Clang omitiendo el atributo de exportación de Windows. Se mantuvieron el reductor y el código de CCBHash fijados en el estudio.

Se generaron bases SQLite nuevas y se repitió la agregación de las 5.489 bases. Se compararon el resumen y las parejas de ejemplo tras leer el JSON. Se cotejaron las categorías de inclusión y exclusión por perfil, sus CRC y las muestras guardadas. Se comprobaron todos los índices, perfiles, nombres y direcciones del CSV y las ocho columnas de cada fila incluida. Las claves de código, vector bruto y textos conservan la definición basada en SHA-256. Un cotejo de claves no compara directamente todas las cadenas de origen. No se descargaron y desensamblaron nuevamente los binarios que produjeron esos metadatos. Los registros excluidos se contabilizan por perfil y motivo, sin atribuirles firmas.

| Resultado | Cantidad |
| --- | ---: |
| Registros de metadatos | 26.086.571 |
| Descartados por el filtro inicial | 6.664.030 |
| Sin CFG tras el filtro | 11.757.088 |
| Sin variables tras los pasos anteriores | 441.379 |
| Registros completos cotejados | 7.224.074 |
| Registros con avisos | 425.659 |
| Avisos de serialización | 576.704 |

El [resultado agregado](cotejo.json) identifica la huella de [perfiles.json](perfiles.json). En cada perfil se guarda el intervalo de filas, con inicio incluido y fin excluido, seguido de una huella SHA-256. En orden de fila se concatenan los bytes de las claves de código, vector bruto, firmas de dos, cuatro y ocho bytes por texto y clave previa al digest. Siguen las siete cantidades de 64 bits y el número de avisos de 32 bits, en orden de bytes de menor a mayor peso. La comparación con SQLite se realiza antes de generar la huella. Los identificadores se contrastan con el CSV por separado.

## Cómo contrastarlo

En una copia íntegra de la distribución con el entorno de revisión se puede verificar la concordancia de las huellas con todas las filas guardadas. El recorrido siguiente no descarga el archivo bruto.

```sh
python -B study/replica/verificar.py
```

Para una comprobación contra una nueva extracción, conservar intacta la copia de referencia y regenerar en una carpeta distinta según la [guía de reproducción](../../docs/REPRODUCCION.md). Empezar sin bases SQLite previas. Mantener las bases por perfil y los resultados de la agregación de `run_large.py`. Desde la raíz de la referencia, proporcionar la raíz de la copia regenerada, el archivo original y una ruta de salida aún inexistente.

```sh
python -B study/replica/cotejar.py /ruta/copia_regenerada /ruta/bruto.7z /ruta/cotejo_nuevo
```

Este cotejo presupone que las bases proceden de una regeneración reciente. El programa comprueba sus contenidos y el SHA-256 del archivo suministrado. No da fe de la ejecución que produjo las bases. El verificador ordinario `verify_large.py` sigue reconstruyendo 15.528 casos de la muestra portable. Ambas comprobaciones incluyen esos mismos ejemplos.

## Ejecutables de Windows en macOS

Se emplearon Wine 11.0, [CPython 3.9.0 para Windows](https://www.python.org/ftp/python/3.9.0/python-3.9.0-embed-amd64.zip) y [CPython 3.12.14 de Astral](https://github.com/astral-sh/python-build-standalone/releases/tag/20260901) para Windows x64, con las 21 versiones fijadas para la campaña de Python 3.12. La compilación de 3.12.14 tiene una fecha distinta de la original. Las huellas de los paquetes y el alcance de las pruebas figuran en [wine.json](wine.json).

- Python 3.9.0 reprodujo el informe de 4.260 comprobaciones de vectores, 243.363 digests de texto, 70.007 valores numéricos y cinco llamadas adaptadas a la API. Se ejecutaron los doce verificadores de la propuesta inicial y los siete contrastes. Al usar las dependencias de la carpeta de instalación se corrigió la ruta de importación de los subprocesos de contraste y se repitieron los siete.
- Las cuatro extracciones de control en cada configuración reprodujeron registros, exclusiones y resultados, descontando el tiempo. En las 256 rutinas con adaptador coincidieron las dos entradas de la API con ambas configuraciones. Con radare2 5.8.8 los gráficos de presentación cambiaron cinco tipos de caracteres de borde de Unicode a ASCII. Se compararon los textos normalizando solo esos caracteres. La serialización de la firma permaneció idéntica.
- Sin adaptador, con 5.8.8 se obtuvieron 256 resultados vacíos por el tratamiento de variables. Con el ejecutable de Windows de 6.0.4 bajo Wine se produjo en las 256 llamadas una excepción al solicitar la clave `offset`. En el Windows original se había registrado un fallo de arranque de este último ejecutable. Ninguna ausencia de firma interviene en las parejas de colisión.
- Para 6.0.4 WASI se leyó en memoria la caché compilada localmente, porque Wine rechazó el mapeo de archivo. El módulo y sus secciones de código y datos permanecieron iguales. El ejecutable de Zig para Windows no pudo determinar su propia ruta bajo Wine. La biblioteca para Windows se compiló desde macOS con Zig 0.14.1 y Clang 19.1.7. Su huella binaria difiere de la histórica. Se reprodujeron 66.476 comparaciones de grafos, cinco casos dirigidos, 1.298 conversiones del CFG y 2.659 entradas de variables.
- Se extrajeron y emularon de nuevo los 20 objetos ELF archivados en el entorno de compatibilidad. Coincidieron los 1.280 registros y el CSV de 818.560 pares. La recompilación en macOS, por separado, había reproducido las 20 secciones de instrucciones y cuatro objetos completos. En el ensayo de primera repetición la distancia estadística difirió en menos de 10⁻¹⁵ entre ejecuciones. El recuento Monte Carlo y su interpretación se mantuvieron.

Las pruebas de compatibilidad no acreditan una ejecución integral de los dos scripts de PowerShell sobre Windows 11. La revisión de las columnas y la reconstrucción masiva se realizaron en macOS. El registro de Wine corresponde a la propuesta anterior al cierre editorial. Los datos de la campaña original se conservan aparte.
