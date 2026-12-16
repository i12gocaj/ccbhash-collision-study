# Estudio de colisiones y falsas alertas de CCBHash

**Javier González Casares · Versión 2.0 · 16 de diciembre de 2026**

[Informe completo 2.0 (7 págs., PDF)](output/pdf/Estudio-CCBHash-2.0.pdf) · [Síntesis ejecutiva (2 págs., PDF)](output/pdf/CCBHash-Sintesis.pdf) · [Detalle técnico y verificación 2.0](docs/REVISION_INTEGRADA.md) · [Nota técnica para los autores](docs/HALLAZGOS_PARA_AUTORES.md) · [Manuscrito histórico 1.5 (PDF)](output/pdf/ESTUDIO_CCBHASH.pdf)

Una firma CCBHash completa idéntica (los trece componentes iguales) no garantiza equivalencia de comportamiento, malicia ni parentesco entre familias. La **versión 2.0** unifica todo el estudio sobre la implementación pública de [CCBHash](https://github.com/pblprz/ccbhash/tree/fd40d49973f5129c171dc5849ec6a8bb5fdd88a0): ensayo aritmético controlado, extracción directa de los binarios públicos ELF de Cisco Talos, verificación nativa en Windows x64 y Windows 11 ARM64, evaluación estática en **malware real de Windows** (tanto con **igualdad exacta de 1 función** como con el comparador real de archivos **`compare_files`** y el umbral `0,58`), atribución escalonada en 32 y 64 bits y auditoría estructural del código residual.

**English summary.** Version 2.0 unifies the controlled arithmetic proof (256 routines with identical 13-component CCBHash signatures returning 256 distinct values for every 32-bit input), native Windows x64 and Windows 11 ARM64 verifications, direct extraction over 19,422,541 eligible public ELF records, and a full static evaluation on real Windows PE malware (1,513 main-reference binaries from 44 families + 170 infectors from 6 groups) vs. two benign control series (459 initial; 964 complete / 1,248 admitted expanded). Evaluating CCBHash's actual whole-binary comparator (`compare_files`, 3,432,123 functions across 3,106 complete PE binaries, verified against unmodified `ccbhash.py` to `4.89e-13`) shows strong nearest-neighbor family ranking among malware (`88.24%` directed, **`89.29%`** symmetric min), yet severe false-positive rates at threshold `0.58` against benign programs (**`69.61%`** `control→malware` and **`92.22%`** `malware→control` in expanded; `48.15%` in initial). Symmetrizing `compare_files` with `min(ab, ba)` cuts false alerts from `92.22%` to **`38.17%`** while simultaneously improving top-1 family accuracy to `89.29%`. Across 210,245 exact-signature pairs, strict byte catalogs, installers, UPX, and 32/64-bit C++ RTTI/vtable contrasts explain `94,342` pairs, leaving `115,903` unresolved across at least 73 proven disjoint pattern cohorts, with `8,895` real PE pairs exhibiting explicit instruction or pure-constant divergence. All counts, ROC curves, cluster bootstraps, Manski bounds, and certificates are offline-verifiable via `python3 -I -B comprobar.py` using only Python 3.12's standard library.

## Cinco resultados verificados

1. **Misma firma no implica el mismo retorno.** 256 rutinas que calculan `3(x + c) − 1` módulo 2³² (`c = 0..255`) comparten los 13 componentes de CCBHash y devuelven 256 valores distintos para toda entrada de 32 bits.
2. **Casi ninguna colisión nace en el resumen final.** En la extracción directa de binarios ELF públicos ([Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries)), **96.439.228 de 97.842.214 parejas** con código distinto (`98,57 %`) ya coinciden antes de agrupar cifras o comprimir texto (solo `1.402.986` requieren la reducción final). En Windows PE, **489 de 501 alertas** (`97,6 %`) y **29 de 30 iniciales** se mantienen exigiendo rasgos originales idénticos (solo `1/30` y `12/501` dependen de la reducción).
3. **`compare_files` en malware PE real: bueno ordenando familias, problemático a umbral `0,58`.** Sobre `1.513` muestras de malware (44 familias), el vecino más cercano acierta la familia en el **`88,24–89,29 %`** (`89,70 %` en familias `≥ 25`). Pero al comparar programas legítimos contra esas `1.513` muestras con umbral `0,58` se marcan **`221/459 (48,15 %)`** en la serie inicial y **`671/964 (69,61 %)`** (`control → malware`) hasta **`889/964 (92,22 %)`** (`malware → control`) en la ampliada.
4. **Simetrizar `compare_files` mejora a la vez falsas alertas y precisión.** Sustituir la medida dirigida por `min(ab, ba)` reduce las falsas alertas a `0,58` del **`92,22 %` al `38,17 %`** y eleva el acierto top-1 entre familias de malware del **`88,24 %` al `89,29 %`**. Ni quitar el peso del nombre (`AUC 0,7583 → 0,7579`) ni retirar todas las funciones atribuidas a bibliotecas/instaladores/C++ (`68,9 %` `ab`, `92,0 %` `ba`) corrigen el exceso al umbral `0,58`.
5. **Atribución y divergencia real en las 210.245 coincidencias exactas.** El criterio estricto (CRT/UCRT + MFC + NSIS/Inno —que explican las `224` parejas de falso huésped— + UPX) explica `8.173` parejas (`202.072` pendientes). El contraste estructural separado de C++ añade `85.948` en 32 bits (`16.322` `type_info`, `11.984` pos. 0, `57.642` métodos `≥ 1`) y `221` en 64 bits (`103` archivos con RTTI `PE32+`), dejando **`115.903` pendientes** (`24/459` y `404/964` controles principales; mínimo exacto de **`73` combinaciones disjuntas de patrones**; bootstrap por clúster Jaccard `38,6–45,3 %`; cotas Manski `[47,8 %, 62,9 %]` en bruta y `[24,4 %, 47,2 %]` sin ambigüedades). En las `93.665` parejas residuales de código distinto, **`6.711` cambian la instrucción** en la misma posición, **`2.184` cambian constantes inmediatas puras** y **`2.136` difieren en número de instrucciones**.

![Curvas ROC y falsas alertas de compare_files en PE real](output/figures/v20/fig2_compare_files_roc.png)

![Desglose de las 210.245 coincidencias exactas y persistencia de alertas](output/figures/v20/fig4_cascada_atribucion.png)

## Verificar toda la versión 2.0 sin conexión

Descargue `CCBHash-Revision-integrada.zip` y `SHA256SUMS.txt` de la [release `v2.0`](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v2.0) y ejecute con Python 3.12 estándar (sin red ni paquetes externos):

```bash
sha256sum -c SHA256SUMS.txt
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

Para la base histórica 1.5 sobre el depósito de metadatos ELF (`output/ESTUDIO_CCBHASH.md`), todos los scripts y verificadores originales permanecen intactos en [docs/REPRODUCCION.md](docs/REPRODUCCION.md).

- [Informe unificado 2.0 (PDF, 7 páginas)](output/pdf/Estudio-CCBHash-2.0.pdf)
- [Síntesis ejecutiva (PDF, 2 páginas)](output/pdf/CCBHash-Sintesis.pdf)
- [Detalle técnico, tablas y límites de la revisión 2.0](docs/REVISION_INTEGRADA.md)
- [Nota técnica y mejoras propuestas para los autores de CCBHash](docs/HALLAZGOS_PARA_AUTORES.md)
- [Historial de cambios (1.1 a 2.0)](study/CAMBIOS.md)

## Procedencia, privacidad y licencias

Las versiones anteriores permanecen accesibles en [v1.6 (GitHub)](https://github.com/i12gocaj/ccbhash-collision-study/releases/tag/v1.6), [v1.4.1 (Zenodo)](https://doi.org/10.5281/zenodo.25166848), [v1.4 (Zenodo)](https://zenodo.org/records/25158153) y [v1.3 (Zenodo)](https://doi.org/10.5281/zenodo.24406637) bajo el [DOI general](https://doi.org/10.5281/zenodo.24406636). El análisis de ejecutables ha sido estrictamente estático y aislado; las muestras privadas, huellas privadas y credenciales no forman parte de la publicación (verificado automáticamente con 0 coincidencias frente a ambos manifiestos). La preparación del código, las verificaciones y la redacción contaron con asistencia de IA; la revisión interna no equivale a arbitraje científico externo.

Cita recomendada: «González Casares, Javier (2026). Estudio de colisiones y falsas alertas de CCBHash. Versión 2.0, 16 de diciembre de 2026». Scripts propios bajo licencia MIT; CCBHash conserva Apache-2.0; el depósito de Bucci y colaboradores se atribuye bajo CC BY 4.0.
