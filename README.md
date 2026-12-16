# Estudio de colisiones de CCBHash

**Javier González Casares · Revisión 1.6 · 16 de diciembre de 2026**

[Síntesis en 2 páginas (PDF)](output/pdf/CCBHash-Sintesis.pdf) · [Revisión integrada 1.6 y verificación](docs/REVISION_INTEGRADA.md) · [Nota técnica para los autores](docs/HALLAZGOS_PARA_AUTORES.md) · [Manuscrito base 1.5 (PDF)](output/pdf/ESTUDIO_CCBHASH.pdf) · [Reproducción 1.5](docs/REPRODUCCION.md) · [Protocolo y adenda](study/PROTOCOL.md)

Una firma CCBHash completa idéntica (los trece componentes iguales) no garantiza equivalencia de comportamiento, malicia ni parentesco entre familias. Esta revisión 1.6 integra el estudio sobre la implementación pública de [CCBHash](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0) (ensayo aritmético, reproducción nativa en Windows 11 ARM64 y extracción directa de los binarios públicos ELF de Cisco Talos) con el contraste estático en programas PE de Windows y la atribución escalonada de falsas alertas.

**English summary.** Identical 13-component CCBHash signatures do not establish behavioral equivalence, maliciousness, or kinship across families. Revision 1.6 integrates the controlled arithmetic proof (256 routines with distinct outputs for every 32-bit input), native Windows 11 ARM64 reproduction of all 7,224,074 metadata records, direct extraction across 19,422,541 eligible public ELF records, and a static Windows PE evaluation against 1,513 main-reference malware binaries (44 families) plus 170 infectors (6 groups) across two benign control series (`30/459 = 6.54%` and `501/964 = 51.97%`), showing that only `1/30` and `12/501` alerts depend exclusively on the final lossy reduction and decomposing 210,245 matching pairs across strict byte-level catalogs, installers, UPX, and 32-bit C++ RTTI/vtable structural contrasts (`94,121` pairs with compatibility evidence; `116,124` unresolved across at least 73 proven disjoint pattern cohorts). Private samples, sample hashes, and credentials are excluded from the release; all counts and certificates are offline-verifiable via `python3 -I -B comprobar.py` using only Python 3.12's standard library.

## Resultados principales (Revisión 1.6)

- **Prueba controlada.** 256 rutinas que calculan `3(x + c) − 1` módulo 2³² (`c = 0..255`) comparten los trece componentes de la firma y devuelven 256 valores distintos para toda entrada común de 32 bits. Sus rasgos ya coinciden antes de la reducción final.
- **Reproducción en Windows 11 ARM64 y corpus público ELF.** Las ejecuciones en GitHub Actions ([piloto](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530158289), [completa](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530968025)) reprodujeron los **7.224.074 registros** de **5.489 perfiles** desde los [metadatos de Bucci y colaboradores](https://zenodo.org/records/20439493). En la extracción directa sobre los [binarios públicos de Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries), de **19.422.541 registros elegibles**, `5.244` quedaron sin firma en ambas extracciones y **97.842.214 parejas** con código recuperado distinto comparten firma (`1.402.986` requieren la reducción final). De `7.213.444` registros enlazados entre extracciones, `1.524.869` cambiaron de firma. En parejas aisladas de Nmap y Z3, `0/449.741` negativas y `4.730/426.576` positivas compartieron firma completa.
- **Falsas alertas en programas PE de Windows.** Frente a `1.513` referencias completas de 44 familias (aparte `170` infectores de 6 grupos; `311` de `1.994` quedaron incompletas), exigir una función con firma exacta marcó **30/459 (6,54 %, IC 95 %: 4,62–9,18 %)** en la serie inicial (440 MSYS2) y **501/964 (51,97 %, IC 95 %: 48,82–55,11 %)** en la ampliada (`284` de `1.248` admitidos sin lectura completa). **Solo 1/30 y 12/501 alertas dependen exclusivamente de la reducción final** (`29` y `489` se mantienen exigiendo rasgos originales iguales). Estas tasas describen únicamente estas selecciones y esta regla, no al software de Windows en general.
- **Atribución escalonada (210.245 parejas en 31 y 510 controles de la unión).**
  - **Criterio estricto por bytes e instaladores:** `6.453` compatibles con bibliotecas (CRT/UCRT y MFC), `1.603` con código y contexto de instaladores (`708` NSIS, que explican también las `224` parejas de posible huésped, y `895` Inno Setup), `117` con indicios de UPX y **202.072 sin resolver** (`24/459` y `453/964` controles en principal).
  - **Contraste estructural separado de C++ en 575 archivos de 32 bits:** `16.322` parejas compatibles con `type_info`, `11.984` en primera entrada de tabla virtual pública (`97` clases) y `57.642` en métodos por posición (`255` clases, `934` métodos), sumando **85.948 parejas adicionales**. Permanecen **116.124 parejas sin resolver** en **24/459** y **404/964** controles principales, con una cota inferior demostrada de **73 combinaciones disjuntas de patrones** (`305/964` incluso retirando toda pareja ambigua de tabla virtual, y `368/964` restringiéndose a funciones `≥ 32` bytes y `≥ 8` operaciones en ambos extremos).

## Verificar la entrega 1.6 sin conexión

El paquete autónomo `CCBHash-Revision-integrada.zip` publicado en la [release `v1.6`](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v1.6) reúne las tablas anónimas, los anexos y todos los verificadores. Con Python 3.12 estándar y sin red:

```bash
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

Para la base histórica de la revisión 1.5 (manuscrito `output/ESTUDIO_CCBHASH.md`, 1.280 rutinas ELF, consultas y Adler-32 sobre los metadatos de Bucci y colaboradores), se conservan intactos todos los scripts y verificadores documentados en [docs/REPRODUCCION.md](docs/REPRODUCCION.md) (`python study/review_saved.py`).

- [Revisión integrada 1.6 y tablas completas](docs/REVISION_INTEGRADA.md)
- [Historial de cambios (1.1 a 1.6)](study/CAMBIOS.md)
- [Método de la revisión base](study/REVISION_PUBLICACION.md)
- [Antecedentes](study/LITERATURA.md)

## Procedencia, cita y licencias

Las versiones anteriores permanecen accesibles en [v1.4.1 (Zenodo)](https://doi.org/10.5281/zenodo.25166848), [v1.4 (Zenodo)](https://zenodo.org/records/25158153) y [v1.3 (Zenodo)](https://doi.org/10.5281/zenodo.24406637). El [DOI general](https://doi.org/10.5281/zenodo.24406636) agrupa las versiones depositadas. Los análisis de sensibilidad son retrospectivos. El análisis de binarios ha sido estrictamente estático y aislado; las muestras privadas, identidades y credenciales no forman parte de la publicación. La preparación del código, los análisis y la redacción han contado con asistencia de IA; la revisión interna no equivale a arbitraje científico ni réplica externa.

Para citar esta revisión: «González Casares, Javier (2026). Estudio de colisiones de CCBHash. Revisión 1.6, 16 de diciembre de 2026». Citar por separado CCBHash y el depósito de Bucci y colaboradores.

Los scripts propios se distribuyen bajo licencia MIT. CCBHash conserva Apache-2.0. El paquete de partida y el conjunto de datos de Bucci y colaboradores se atribuyen bajo CC BY 4.0. Los componentes externos conservan sus licencias.
