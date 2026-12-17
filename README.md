# Colisiones y falsas alarmas en CCBHash

**Javier González Casares · 16 de diciembre de 2026**

[Informe principal (7 págs., PDF)](output/pdf/Estudio-CCBHash.pdf) · [Síntesis en dos páginas (PDF)](output/pdf/CCBHash-Sintesis.pdf) · [Zenodo (DOI)](https://doi.org/10.5281/zenodo.25325554) · [Tablas y método](docs/REVISION_INTEGRADA.md) · [Nota técnica para los autores](docs/HALLAZGOS_PARA_AUTORES.md) · [Manuscrito previo (PDF)](output/pdf/ESTUDIO_CCBHASH.pdf)

CCBHash es una herramienta creada para detectar si dos programas comparten código parecido, empleada sobre todo para relacionar variantes de malware. Este estudio revisa desde cero la implementación pública de [CCBHash](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0) para separar qué demuestra de verdad una coincidencia de firma y qué no se puede deducir de ella: dos programas pueden coincidir en CCBHash aunque hagan cálculos distintos, aunque no sean maliciosos o aunque solo compartan librerías estándar.

**English summary.** This study combines a controlled arithmetic proof (256 routines with identical 13-component CCBHash signatures returning 256 distinct values for every 32-bit input), bit-for-bit verification of all 7,224,074 original records (5,489 profiles) on both Windows Server 2025 x64 and Windows 11 ARM64, direct extraction across 19,422,541 eligible public Linux functions, and a static evaluation on real Windows malware (1,513 main-reference binaries from 44 families plus 170 infectors from 6 groups) against two benign software sets (459 initial; 964 complete out of 1,248 admitted). Testing CCBHash's whole-file comparator (`compare_files`, 3,432,123 functions across 3,106 complete Windows binaries, matching unmodified `ccbhash.py` to `4.89e-13`) shows strong nearest-neighbor family identification among known malware (`88.24%` directed, **`89.29%`** using the symmetric minimum), but high false-alarm rates at the `0.58` cutoff against benign software (**`69.61%`** `benign→malware` and **`92.22%`** `malware→benign` in the expanded set; `48.15%` in the initial set). Requiring `0.58` in both directions (`min(ab, ba)`) lowers false alarms to **`38.17%`** while raising top-1 family identification to `89.29%`. Among 210,245 exact-signature function pairs, Microsoft C/MFC catalogs, NSIS/Inno installers, UPX, and 32/64-bit C++ virtual tables explain `94,342` pairs, leaving `115,903` without an identified shared origin across at least 73 disjoint pattern groups, including `8,895` equal-length pairs (`11,031` total) that change actual machine instructions or fixed constants. Every count, curve, and certificate can be verified offline with `python3 -I -B comprobar.py` using only Python 3.12's standard library.

## Qué hemos comprobado

1. **Misma firma no significa mismo resultado.** 256 funciones que calculan `3(x + c) − 1` en aritmética de 32 bits (`c = 0..255`) reciben exactamente los mismos 13 datos en CCBHash y devuelven 256 valores distintos para cualquier número de entrada.
2. **La coincidencia ocurre casi siempre antes de recortar la firma.** En programas públicos de Linux ([Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries)), **96.439.228 de 97.842.214 parejas** con distinto código (`98,57 %`) ya coincidían en los 13 datos antes de agrupar cifras o acortar textos a 16 bits (solo `1.402.986` chocan por ese recorte). En Windows se mantienen **489 de 501 alarmas** (`97,6 %`) y **29 de 30 iniciales** sin aplicar el recorte final (solo `1/30` y `12/501` dependen de él).
3. **Ordena bien familias de malware, pero falla como detector con corte fijo en `0,58`.** Cuando ya sabemos que un archivo es malware (`1.513` muestras de 44 familias), el candidato más parecido de la base acierta la familia entre el **`88,24 %` y el `89,29 %`** (`89,70 %` en familias con al menos 25 muestras). En cambio, al cruzar programas sanos contra esos `1.513` virus con el corte de `0,58` se marcan **`221/459 (48,15 %)`** en el lote inicial y **`671/964 (69,61 %)`** (`sano → malware`) o **`889/964 (92,22 %)`** (`malware → sano`) en el ampliado.
4. **Exigir coincidencia en los dos sentidos reduce a la mitad las falsas alarmas.** Al comparar un virus pequeño con un programa sano grande, casi cualquier función del virus encuentra alguna parecida dentro del programa grande. Tomar el mínimo de ambos sentidos (`min(ab, ba)`) baja las falsas alarmas a `0,58` sobre los `964` programas completos desde `69,6 %` (y `92,2 %` al revés) hasta **`38,17 %`** (`368/964`, frente a `54,25 %` con la media), sube el acierto del primer candidato (*top-1*) al **`89,29 %`** y rebaja los cruces entre familias distintas por encima de `0,58` del `55,9 %` al `36,0 %` (pasando del `91,2 %` al `88,2 %` el porcentaje de malware con al menos una referencia de su misma familia `≥ 0,58`). Combinando **mínimo simétrico y corte `0,90`**, las falsas alarmas sobre los `964` completos caen al **`6,85 %`** (`66/964`) mientras el **`74,62 %`** (`1.129/1.513`) del malware sigue encontrando al menos una referencia de su familia por encima de `0,90`. Ni quitar el nombre de la función ni borrar las librerías identificadas evita por sí solo el exceso de alarmas a `0,58`.
5. **Cuánto viene de librerías comunes y qué cambia dentro del código.** De las `210.245` parejas con los 13 datos idénticos, las librerías C y MFC de Microsoft (`6.453`), los instaladores NSIS e Inno Setup (`1.603`, incluidas las `224` que parecían un programa huésped común) y el compresor UPX (`117`) explican `8.173` parejas (`202.072` restantes). Las tablas de clases de C++ explican otras `85.948` en 32 bits y `221` en 64 bits, dejando **`115.903` sin origen identificado** (`24/459` y `404/964` programas sanos; al menos **`73` grupos independientes de funciones**). En las `93.665` parejas con distinto código máquina hay `11.031` diferencias en ensamblador (**`6.711` cambian una instrucción por otra**, **`2.184` cambian números fijos de cálculo** y **`2.136` tienen distinta cantidad de instrucciones**; un cambio en ensamblador no demuestra por sí solo distinto comportamiento sin ejecutar las funciones).

![Separación por parejas y falsas alarmas con compare_files en Windows](output/figures/estudio/fig2_compare_files_roc.png)

![Origen de las 210.245 parejas exactas y programas sanos marcados](output/figures/estudio/fig4_cascada_atribucion.png)

## Comprobar todos los resultados en local (sin internet)

Descargue `CCBHash-Revision-integrada.zip` y `SHA256SUMS.txt` desde la [última publicación en GitHub](https://github.com/i12gocaj/ccbhash-collision-study/releases/latest) o desde [Zenodo](https://doi.org/10.5281/zenodo.24406636) y ejecute con Python 3.12 estándar (no requiere red ni librerías externas):

```bash
sha256sum -c SHA256SUMS.txt
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

Los scripts y verificadores originales de la base 1.5 sobre el depósito de metadatos de Linux se conservan sin cambios en [docs/REPRODUCCION.md](docs/REPRODUCCION.md).

- [Informe principal (PDF, 7 páginas)](output/pdf/Estudio-CCBHash.pdf)
- [Síntesis en dos páginas (PDF)](output/pdf/CCBHash-Sintesis.pdf)
- [Tablas, método y límites del estudio](docs/REVISION_INTEGRADA.md)
- [Nota técnica y mejoras propuestas para los autores de CCBHash](docs/HALLAZGOS_PARA_AUTORES.md)
- [Historial de cambios](study/CAMBIOS.md)

## Versiones anteriores, privacidad y licencias

El depósito actual está archivado en Zenodo con el DOI [10.5281/zenodo.25325554](https://doi.org/10.5281/zenodo.25325554) bajo el [DOI general](https://doi.org/10.5281/zenodo.24406636) (donde también se conservan las entregas previas [1.4.1](https://doi.org/10.5281/zenodo.25166848), [1.4](https://zenodo.org/records/25158153) y [1.3](https://doi.org/10.5281/zenodo.24406637), además de [v1.6 en GitHub](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v1.6)). Todos los ejecutables se analizaron de forma estática y aislada; las muestras privadas, sus huellas SHA-256 y credenciales quedan fuera de la publicación (`0` coincidencias verificadas frente a los manifiestos). El código auxiliar, las comprobaciones y la edición contaron con apoyo de herramientas de IA revisadas sobre los datos verificados; este trabajo no equivale a arbitraje científico externo.

Cita recomendada: «González Casares, Javier (2026). Colisiones y falsas alarmas en CCBHash. 16 de diciembre de 2026. DOI: 10.5281/zenodo.25325554 (DOI general: 10.5281/zenodo.24406636)». Scripts propios bajo licencia MIT; CCBHash conserva Apache-2.0; el depósito de Bucci y colaboradores se atribuye bajo CC BY 4.0.
