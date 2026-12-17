# CCBHash · Tablas y verificación del estudio (16 de diciembre de 2026)

[Informe principal (7 págs., PDF)](../output/pdf/Estudio-CCBHash.pdf) · [Síntesis en 2 páginas (PDF)](../output/pdf/CCBHash-Sintesis.pdf) · [Nota técnica para los autores](HALLAZGOS_PARA_AUTORES.md)

Este documento reúne las cifras principales del estudio y la forma de comprobarlas: prueba aritmética controlada, reproducción bit a bit en Windows Server 2025 x64 y Windows 11 ARM64, análisis de programas públicos de Linux (Cisco Talos), prueba con malware real de Windows (tanto exigiendo una función idéntica como usando el comparador de archivos completos `compare_files` y el corte `0,58`), descuento de librerías y tablas de C++ en 32 y 64 bits y comparación en ensamblador de las parejas con código distinto.

## 1. Prueba controlada y programas públicos de Linux (más paridad en Windows x64 y ARM64)

- **256 funciones aritméticas:** `3(x + c) − 1` en aritmética de 32 bits (`c = 0..255`). Comparten exactamente los trece datos de CCBHash y devuelven 256 resultados distintos para cualquier número de entrada.
- **Reproducción en Windows x64 y Windows 11 ARM64:** todas las pruebas controladas y el cálculo de los **7.224.074 registros** de **5.489 perfiles** (`36` bloques, `433` segmentos, `576.704` diagnósticos) a partir de los [metadatos originales de Bucci y colaboradores](https://zenodo.org/records/20439493) dieron idéntico resultado bit a bit (`0` diferencias) en **Windows Server 2025 x64** ([ejecuciones `49862088566`](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49862088566) y [`49883648683`](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49883648683)) y en **Windows 11 Enterprise ARM64** ([piloto](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530158289) y [completa](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530968025)). Reproducir el cálculo sobre los mismos metadatos no equivale a repetir la extracción con `radare2` desde los binarios (realizada en macOS ARM64).
- **Lectura directa de programas de Linux ([Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries)):** `19.422.541` funciones elegibles (`5.244` sin firma en dos lecturas), **`97.842.214` parejas** con distinto código e igual firma (`96.439.228` ya coincidían antes de recortar; **`1.402.986`** chocan al agrupar cifras o resumir texto), **`1.524.869`** de `7.213.444` funciones cambian de firma al releer, y `0/449.741` negativas frente a `4.730/426.576` positivas en parejas sueltas de Nmap y Z3.

![Dónde nace la coincidencia en Linux y cambio entre lecturas](../output/figures/estudio/fig1_etapas_elf.png)

## 2. Malware real de Windows: `compare_files` y corte de `0,58`

Se extrajeron los 13 datos exactos de las **3.432.123 funciones** de los **3.106 ejecutables completos de Windows** (`1.513` muestras de malware de 44 familias, `170` infectores de 6 grupos, `459` programas sanos iniciales y `964` programas sanos ampliados; `0` fallos; comprobado en 100 parejas reales frente al `ccbhash.py` original con diferencia máxima `4,89 × 10⁻¹³`).

| Regla (964 sanos ampliados vs. 1.513 muestras de malware) | `sano → mal` (`ab`) | `mal → sano` (`ba`) | Media de ambos | Mínimo de ambos | Malware misma fam. (mín.) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Al menos 1 función llega a `0,58` | 960 (99,59 %) | 960 (99,59 %) | No aplica | No aplica | 1.482 (97,95 %) |
| Al menos 1 función exacta (`= 1,00`) | 501 (51,97 %) | 501 (51,97 %) | No aplica | No aplica | 1.294 (85,53 %) |
| `compare_files ≥ 0,58` | **671 (69,61 %)** | **889 (92,22 %)** | **523 (54,25 %)** | **368 (38,17 %)** | **1.335 (88,24 %)** |
| `compare_files ≥ 0,70` | 335 (34,75 %) | 462 (47,93 %) | 265 (27,49 %) | 219 (22,72 %) | 1.268 (83,81 %) |
| `compare_files ≥ 0,75` | 257 (26,66 %) | 352 (36,51 %) | 223 (23,13 %) | 174 (18,05 %) | 1.243 (82,15 %) |
| `compare_files ≥ 0,90` | 90 (9,34 %) | 171 (17,74 %) | 80 (8,30 %) | **66 (6,85 %)** | **1.129 (74,62 %)** |
| `compare_files = 1,00` | 23 (2,39 %) | 23 (2,39 %) | 23 (2,39 %) | 23 (2,39 %) | 834 (55,12 %) |

- **Lote inicial (`n = 459`, 440 herramientas de MSYS2):** `30/459 (6,54 %)` con 1 función exacta, pero **`221/459 (48,15 %)`** en `ab`, **`177/459 (38,56 %)`** en `ba`, **`124/459 (27,02 %)`** con la media y **`109/459 (23,75 %)`** con el mínimo a corte `0,58`.
- **Identificación de familia dentro del malware (`1.513` muestras, 44 familias):** el archivo más parecido de la base pertenece a la misma familia en el **`88,24 %`** (`ab`), **`89,16 %`** (media) y **`89,29 %`** (mínimo; **`89,70 %`** en familias con al menos 25 muestras). Con el mínimo de ambos sentidos, los cruces con otra familia que superan `0,58` caen del `55,92 %` al `36,02 %` y las muestras con algún pariente de su misma familia por encima de `0,58` pasan del `91,21 %` al `88,24 %`. El área bajo la curva ROC entre misma y otra familia vale **`0,7657`** (media), y frente a sanos ampliados vale **`0,7583`** en `ab` y **`0,6817`** en `ba` (`ba > ab` en `712/964` programas sanos, salto medio `0,105`).
- **Sin el nombre o sin librerías:** quitar el nombre (`12` datos) deja casi idéntica el área ROC (`0,7579`) y las falsas alarmas (`71,4 %` en `ab` y `92,4 %` en `ba`). Borrar las funciones atribuidas a librerías, instaladores, UPX y C++ deja `945` programas sanos con funciones restantes (19 pequeños quedan vacíos), donde las alarmas a `0,58` siguen en `68,89 %` (`651/945`, `ab`), `91,96 %` (`869/945`, `ba`) y `36,40 %` (`344/945`, mínimo).

![Efecto de exigir ambos sentidos y de quitar nombre o librerías](../output/figures/estudio/fig3_asimetria_y_recuperacion.png)

## 3. Descuento de librerías y C++ (32 y 64 bits), controles de muestra y diferencias de código

| Paso acumulado (`210.245` parejas exactas sumando infectores) | Parejas del paso | Quedan | Inicial (459) | Ampliado (964) |
| --- | ---: | ---: | ---: | ---: |
| Sin descontar nada (13 datos idénticos) | 0 | 210.245 | 30 (6,54 %) | 501 (51,97 %) |
| Librerías C/UCRT (`5.531`), MFC (`922`), NSIS (`708`), Inno (`895`) y UPX (`117`) | 8.173 | 202.072 | 24 (5,23 %) | 453 (46,99 %) |
| C++ 32 bits: rutina `type_info` (259 archivos) | 16.322 | 185.750 | 24 (5,23 %) | 411 (42,63 %) |
| C++ 32 bits: cabecera de clase (posición 0, 97 clases) | 11.984 | 173.766 | 24 (5,23 %) | 409 (42,43 %) |
| C++ 32 bits: métodos de clase (posición `≥ 1`, 255 clases, 934 métodos) | 57.642 | 116.124 | 24 (5,23 %) | 404 (41,91 %) |
| C++ 64 bits: tablas virtuales de Microsoft (`103/130` archivos, 9 librerías) | 221 | **115.903** | **24 (5,23 %)** | **404 (41,91 %)** |

- **Mínimo de grupos independientes:** hacen falta como mínimo **`73` combinaciones distintas de funciones** para cubrir al menos un choque en los `428` programas sanos marcados frente a la base principal (`43` en infectores, `79` en la unión y `98` separando lote y base).
- **Agrupación de software parecido, lecturas parciales y familias:** agrupando programas sanos parecidos entre sí en `921` bloques (`50.000` remuestreos), el margen del 95 % en el lote ampliado va de **`48,58 % a 55,37 %`** sin filtrar, **`38,58 % a 45,26 %`** tras C++ y **`28,51 % a 34,83 %`** descartando cualquier tabla dudosa (`305/964`). Contando los `284` programas de lectura incompleta sobre los `1.248` admitidos y conservando las `96` alarmas ya observadas en esos parciales (`501 + 96 = 597` a `501 + 284 = 785`), la tasa inicial está entre **`47,84 % y 62,90 %`** (sería `40,14 % a 62,90 %` descartando también esas `96`, y **`24,44 % a 47,20 %`** sin tablas dudosas). Al retirar una por una cada familia de malware, el `grupo 8` (8 muestras que importan `msys-2.0.dll`, 7 con GNU `coreutils`) explica las 18 alarmas de MSYS2 (`0/440` sin él), pero en el lote ampliado quitar cualquier familia deja al menos **`485/964`** sin filtrar y **`349/964`** tras los descuentos. Quitar las 5 familias con menos de 25 muestras no cambia ni una alarma.
- **Qué cambia en ensamblador (`116.124` parejas tras 32 bits: `22.459` de iguales bytes y `93.665` con distinto código):** de las `93.665` parejas con distinto código máquina, `82.634` (`88,2 %`) solo cambian registros o direcciones, mientras que `11.031` (`11,8 %`) presentan diferencias en ensamblador: **`6.711` (`7,2 %`) sustituyen una instrucción por otra** en la misma posición (`mov↔push`, `cmp↔mov`, `mov↔xor`, `lea↔sub`, `jge↔jns`, `jl↔js`), **`2.184` (`2,3 %`) cambian constantes fijas de cálculo** (`8.895` parejas de igual longitud entre ambas) y **`2.136` (`2,3 %`) tienen distinta cantidad de instrucciones** (`194` programas sanos ampliados y `4` iniciales). Un cambio en ensamblador no demuestra por sí solo distinto comportamiento sin ejecutar las funciones.

![Qué cambia en las 93.665 parejas con distinto código](../output/figures/estudio/fig5_divergencia_pe.png)

## 4. Comprobación local (Python 3.12 estándar, sin internet)

```sh
sha256sum -c SHA256SUMS.txt
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

`comprobar.py` revisa los `178` archivos del paquete, las 256 funciones aritméticas, los totales de Linux, la paridad bit a bit en Windows x64 (`Publico/Windows-x64.json`), ambos lotes de Windows, el descuento en 32 y 64 bits, el mínimo de 73 grupos, `estadistica_avanzada.py` y `comparacion_archivos.py`. Antes de publicar se superaron `57` pruebas con archivos corruptos en memoria para los lectores de C++ (`22` + `19` + `16`), `8` pruebas antifalsificación recalculando `SHA256.txt` y el control de `0` coincidencias con huellas privadas.
