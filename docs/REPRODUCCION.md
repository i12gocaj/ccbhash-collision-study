# Cómo verificar la revisión 1.4.1

## 1. Comprobar el paquete distribuido

El ZIP íntegro contiene el código, el manuscrito y los datos portables. Extraerlo en una carpeta nueva con espacio para unos 13 GB más los temporales. Ejecutar desde esa carpeta. Usar Python 3.12 de 64 bits, sin `-O`, sin `PYTHONOPTIMIZE` y sin una instalación antigua en `.tools/python`. Los cotejos completos en NumPy necesitan varios GB de memoria. Evitar ejecutar dos verificaciones simultáneas. La primera verificación no modifica los resultados. Las siguientes escriben en la copia de trabajo.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r study/requirements-review.txt
.venv/bin/python study/provenance.py --verify-manifest
.venv/bin/python study/review_saved.py
```

En Windows usar `.venv/Scripts/python.exe`. No ejecutar la regeneración de campañas antes de la comprobación de integridad. El manifiesto de distribución identifica bytes concretos, incluidos los saltos de línea, y excluye su propio fichero y el ZIP. No es una firma digital.

El programa `review_saved.py` ejecuta en serie las siguientes órdenes y detiene la revisión si falla alguna. Al terminar escribe `study/results/review_saved.json` con las versiones y los hashes de los verificadores. El recorrido de la campaña original y la comprobación de los resultados guardados son procesos diferentes.

```bash
python study/verify_results.py
python study/run_audit.py
python study/run_contracts.py
python study/verify_extensions.py
python study/verify_compiled.py
python study/verify_returns.py
python study/verify_large_reference.py
python study/reanalysis.py --deposito --guardar
python study/publication_audit.py
python study/verify_large.py
python study/close_review.py
python study/check_manuscript.py
```

El recálculo incluye las 28.896 emulaciones de las rutinas aritméticas, las expresiones simbólicas de 263 entradas PE (una repetida) y 1.280 símbolos ELF, todos los pares compilados y las columnas portables del depósito. Las 15.528 reconstrucciones desde metadatos son los primeros casos disponibles por perfil, hasta tres. Se verifican los recuentos de todas las filas desde las columnas. La revisión no vuelve a desensamblar el depósito de origen.

## 2. Si se dispone solo de la copia Git

La copia debe incluir el submódulo `ccbhash-src` fijado en fd40d49973f5129c171dc5849ec6a8bb5fdd88a0. La copia Git excluye las columnas pesadas. Con las cinco dependencias anteriores se pueden ejecutar `verify_results.py`, `run_contracts.py`, `verify_extensions.py`, `verify_compiled.py`, `verify_returns.py`, `verify_large_reference.py` y `reanalysis.py` sin opciones desde la raíz, anteponiendo `python study/` a cada nombre de fichero.

Para completar una copia 1.4.1 con las entradas originales, extraer **solo** estas rutas del [paquete 1.3](https://doi.org/10.5281/zenodo.24406637), respetando su posición. El MD5 registrado del ZIP de origen es `7af713e85df78a0136d6e4f65aace817`. Conservar los scripts, el PDF y los documentos de 1.4.1.

- `references/binrankbench/`
- `study/results/large/signature_columns.npz`
- `study/results/large/record_ids.csv.gz`
- `study/results/large/binary_summaries/`
- `study/results/large/validation_samples/`

Los SHA-256 de las columnas e identificadores se contrastan con `study/results/large/portable_data.json`. La revisión 1.4 fija los ficheros del submódulo tal como están en el commit, con LF. Un checkout que convierta finales de línea puede no coincidir con el manifiesto. La presentación original de Windows usó CRLF. Para una comprobación byte a byte utilizar la distribución íntegra.

## 3. Alcance y regeneración original

No se atribuyen a la revisión 1.4 nuevas ejecuciones de la compilación, del acelerador nativo de Windows, de Python 3.9, de los extractores radare2 ni de la expansión del archivo bruto. Los registros históricos se conservan en `study/results/provenance.json`, `large_model_verification.json`, `runtime_resolution.json` y `interpreter_check.json`. Los recuentos y controles de las capturas se repiten con el código de la revisión.

La campaña de origen empleó Windows 11 y Python 3.12, con las dependencias de `study/requirements.txt`. Los scripts para regenerarla en una copia separada del paquete completo son:

```powershell
./study/setup.ps1 -Python 'python'
./study/run_all.ps1 -Python 'python' -ReextractControlled
```

Esa vía requiere herramientas externas y descarga [el bruto de 29.071.158.824 bytes](https://doi.org/10.5281/zenodo.20439493). No se ha validado de extremo a extremo en esta revisión de macOS. El entorno radare2 6.0.4 WASI y el adaptador se explican en el anexo. Las advertencias de extracción y las funciones sin datos se conservan. Los controles públicos se analizan de forma estática. La emulación se limita a las rutinas aritméticas propias.

## 4. Documento y distribución

`study/build_pdf.py` genera el PDF con Markdown, ReportLab, Pillow y pypdf. Requiere las tipografías de Windows o las alternativas de macOS indicadas en el script. Se debe revisar visualmente cada nueva composición. La evidencia de la revisión visual solo corresponde al SHA-256 del ejemplar distribuido. `study/package.py` empaqueta y valida los ficheros contra un manifiesto actualizado. Conservar licencias y referencias de terceros. La referencia de archivo para esta versión figura en la [entrega 1.4.1](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v1.4.1).

## 5. Comprobaciones adicionales de la revisión 1.4.1

Desde la raíz del paquete íntegro y con las dependencias de revisión, ejecutar `python -B study/contraste/comprobar.py .`. Esta comprobación adicional lee las capturas guardadas. Se detalla en [la guía de contraste](../study/contraste/LEEME.md). Los datos por etapa se comprueban en el recorrido habitual de `review_saved.py`. La revisión 1.4.1 mantiene el alcance del protocolo de partida y añade contrastes retrospectivos, sin modificar el algoritmo.

La verificación de las columnas conserva las huellas SHA-256. Comprueba los totales de avisos y de filas afectadas para cada perfil y recalcula los avisos de cada caso de la muestra. La validación de cada fila y la regeneración integral del archivo original se realizaron por separado. El [informe de repetición](../study/replica/LEEME.md) describe cómo cotejar una nueva reconstrucción y qué partes se ejecutaron con Wine 11.0. Las dos secuencias de PowerShell no se ensayaron de extremo a extremo en Windows 11.
