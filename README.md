# Estudio de colisiones de CCBHash

**Javier González Casares · Revisión 1.5 · 13 de diciembre de 2026**

[Manuscrito en PDF](output/pdf/ESTUDIO_CCBHASH.pdf) · [Texto y referencias](output/ESTUDIO_CCBHASH.md) · [Métodos y tablas](output/DETALLE.md) · [Reproducción](docs/REPRODUCCION.md) · [Nota para los autores](docs/HALLAZGOS_PARA_AUTORES.md) · [Protocolo y adenda](study/PROTOCOL.md)

Una firma completa idéntica no garantiza el mismo retorno para una misma entrada. El estudio documenta esa limitación de [CCBHash](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0) y cuantifica en qué etapa aparecen las coincidencias. Su utilidad depende de la tarea de similitud. No se estiman tasas de error en malware.

**English summary.** Equal CCBHash signatures do not guarantee identical return values. This revision checks all 1,280 compiled arithmetic routines using modular affine expressions and revisits the role of function names, architecture, and corpus composition. Equal signatures, matching a search threshold, and operational errors are distinct outcomes. The original data package is version 1.3. The additional analyses are retrospective.

## Tres resultados nuevos

- **Composición.** Entre pares de código recuperado distinto hay 0,975 coincidencias completas por millón. Al retirar ClamAV se obtienen 0,317 y al retirar Z3, 4,391. Se evaluó el 27,69 % del inventario.
- **Búsqueda.** En 640 consultas aritméticas, el primer puesto recupera una fórmula equivalente en el 75 % de los casos. Al retirar de cada búsqueda las variantes con los mismos bytes, el porcentaje baja al 20 %. Los nombres de origen contienen pistas sobre las fórmulas.
- **Retornos en zlib.** En dos parejas que comparten una variante, con código recuperado distinto y firma idéntica, los retornos de Adler-32 coincidieron con la referencia en 329 entradas. De 40 variantes, 33 completaron la prueba, dos se interrumpieron y cinco quedaron excluidas.

[Datos, supuestos y límites de las tres comprobaciones](study/ampliacion/LEEME.md)

## Qué se comprobó

En la familia de 256 rutinas, cada función devuelve `3(x + c) − 1` módulo 2³² para una constante c de 0 a 255. Para dos constantes distintas, la diferencia antes de reducir tiene valor absoluto entre 3 y 765. Los retornos nunca coinciden para una misma entrada. Las 256 rutinas ya tienen el mismo vector antes del digest y generan una clase de 32.640 pares. El estudio también incluye ejemplos de orden, frecuencia y condición de salto, y un caso de retorno conservado.

La segunda familia comprende 64 fórmulas, cuatro arquitecturas y cinco optimizaciones. En la evaluación separada, el umbral 0,58 acepta 3.776 de 6.080 pares equivalentes y 88.288 de 198.400 diferentes. **Ninguno de esos 198.400 pares diferentes comparte los trece componentes.** El nombre codifica información sobre la etiqueta. Ignorar su aportación en las firmas guardadas reduce la sensibilidad del 62,11 % al 41,58 %. Entre arquitecturas, el umbral acepta el 52 % de pares equivalentes y el 26 % de los diferentes. Dentro de cada arquitectura acepta todos los pares.

## Qué se contó en los datos públicos

El depósito [de Bucci y colaboradores](https://doi.org/10.5281/zenodo.20439493) incluye 26.086.571 registros de metadatos. Se reconstruyeron 7.224.074 vectores completos. La tabla cuenta pares con código recuperado distinto y firma igual por la primera etapa en la que coinciden. Las cifras de cuantización y compresión son incrementos. De los 522 pares añadidos en la última etapa, 48 también requieren cuantización.

| Ámbito | Vector bruto | Cuantización | Digest de 16 bits | Total |
| --- | ---: | ---: | ---: | ---: |
| Mismo perfil | 0 | 0 | 112 | 112 |
| Entre perfiles | 24.860.645 | 590.985 | 410 | 25.452.040 |
| Total | 24.860.645 | 590.985 | 522 | 25.452.152 |

El 95,80 % comparte proyecto y nombre. El nombre participa en la firma. Esa coincidencia no demuestra origen común. ClamAV concentra el 74,48 % de los pares. En este depósito los digests de cuatro y ocho bytes no añaden igualdades de firma completa. En el ensayo separado de nombres hay una coincidencia a cuatro bytes que no existía a dos.

En cuatro binarios de control se observaron dos igualdades completas entre libpng y VLC con ambas configuraciones de radare2. Se desconoce si los retornos o efectos de esas parejas difieren.

## Verificar la revisión

La [repetición desde el archivo original](study/replica/LEEME.md) se realizó por separado del recorrido rápido. Se cotejaron las ocho columnas de los 7.224.074 registros, incluido el número de avisos de cada fila, y se repitió el recuento en SQL. La repetición usa los mismos metadatos de radare2 del depósito. Las pruebas adicionales con los ejecutables de Windows se hicieron mediante Wine en macOS.

En el paquete íntegro 1.5, desde la raíz de una copia de trabajo y con Python 3.12 en un entorno virtual limpio:

```bash
python -m pip install -r study/requirements-review.txt
python study/provenance.py --verify-manifest
python study/review_saved.py
```

La primera comprobación de integridad se hace antes de regenerar los resultados. Para una copia Git con submódulos y sin los datos pesados, consultar [la guía](docs/REPRODUCCION.md). La guía distingue el recálculo de la evidencia guardada de la regeneración de las campañas originales en Windows.

- [Cambios y alcance](study/CAMBIOS.md)
- [Método de la revisión](study/REVISION_PUBLICACION.md)
- [Análisis posteriores al protocolo](study/results/reanalysis.json)
- [Expresiones de retorno comprobadas por símbolo](study/results/returns_review.json)
- [Antecedentes](study/LITERATURA.md)

## Procedencia, cita y licencias

Esta copia corresponde a la revisión local 1.5. La [versión 1.4.1](https://zenodo.org/records/25166848) conserva la reconstrucción integral de partida. La [versión 1.4](https://zenodo.org/records/25158153) conserva los resultados anteriores. La [versión 1.3 de Zenodo](https://doi.org/10.5281/zenodo.24406637) conserva las entradas de partida. Los nuevos análisis de sensibilidad no se prerregistraron. La preparación del código, los análisis y la redacción han contado con asistencia de IA. La revisión interna no equivale a arbitraje científico ni réplica externa.

Para citar esta revisión, indicar «González Casares, Javier (2026). Estudio de colisiones de CCBHash. Revisión 1.5, documento de trabajo, 13 de diciembre». El identificador de la versión 1.4.1 corresponde exclusivamente al trabajo anterior. Citar por separado el depósito de Bucci y colaboradores.

Los scripts propios se distribuyen bajo MIT. CCBHash conserva Apache-2.0. El paquete de partida y el conjunto de datos de Bucci y colaboradores se atribuyen bajo CC BY 4.0. Los componentes externos conservan sus licencias. Los [extractos de Adler-32](study/ampliacion/LEEME.md) se atribuyen a las fuentes allí indicadas.
