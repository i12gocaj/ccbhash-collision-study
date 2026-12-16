# CCBHash · Revisión integrada 2.0 (16 de diciembre de 2026)

[Informe unificado 2.0 (7 págs., PDF)](../output/pdf/Estudio-CCBHash-2.0.pdf) · [Síntesis en 2 páginas (PDF)](../output/pdf/CCBHash-Sintesis.pdf) · [Nota técnica para los autores](HALLAZGOS_PARA_AUTORES.md)

Esta revisión 2.0 consolida y cierra todos los frentes técnicos del estudio: ensayo controlado aritmético, reproducción nativa en Windows Server 2025 x64 y Windows 11 ARM64, extracción directa de los binarios públicos ELF de Cisco Talos, evaluación en **malware PE real de Windows** tanto con **igualdad exacta de 1 función** como con **`compare_files`** (umbral `0,58` y curva ROC/AUC completa), atribución escalonada en **32 y 64 bits**, auditoría estructural con Capstone de las `93.665` parejas residuales con código distinto y estadística avanzada (bootstrap por clúster, cotas de Manski y *leave-one-family-out*).

## 1. Prueba controlada y corpus público (ELF + Windows x64 / ARM64)

- **Ensayo aritmético (256 rutinas):** `3(x + c) − 1 mod 2³²` (`c = 0..255`). Todas comparten los trece componentes exactos de CCBHash y devuelven 256 valores distintos para cualquier entrada común de 32 bits.
- **Verificación en Windows x64 y Windows 11 ARM64:** todos los contratos, ensayos aritméticos, referencias y los **7.224.074 registros** de **5.489 perfiles** (`36` bloques, `433` segmentos, `576.704` diagnósticos) desde los [metadatos originales de Bucci y colaboradores](https://zenodo.org/records/20439493) se reprodujeron bit a bit (`0` diferencias) tanto en **Windows Server 2025 x64** ([runs `49862088566`](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49862088566) y [`49883648683`](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49883648683)) como en **Windows 11 Enterprise ARM64** ([piloto](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530158289), [completa](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530968025)).
- **Extracción directa ELF ([Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries)):** `19.422.541` registros elegibles (`5.244` sin firma en ambas extracciones), **`97.842.214` parejas** con código distinto y firma igual (`96.439.228` ya coinciden en rasgos originales; **`1.402.986`** requieren cuantización o resumen de texto), **`1.524.869`** de `7.213.444` registros cambian de firma al repetir la extracción, y `0/449.741` negativas frente a `4.730/426.576` positivas en parejas etiquetadas de Nmap y Z3.

![Etapas de colisión en ELF y estabilidad](../output/figures/v20/fig1_etapas_elf.png)

## 2. Evaluación en malware PE real: `compare_files`, umbral `0,58` y ROC/AUC

Se extrajeron los 13 componentes exactos de las **3.432.123 funciones** de los **3.106 ejecutables PE completos** (`1.513` malware principal de 44 familias, `170` infectores de 6 grupos, `459` controles iniciales y `964` controles ampliados; `0` fallos; cotejado en 100 parejas reales contra `ccbhash.py` original con diferencia máxima `4,89 × 10⁻¹³`).

| Regla o umbral `τ` en ampliada (`n = 964`) | `control → mal` (`ab`) | `mal → control` (`ba`) | Media simétrica | Mínimo simétrico |
| --- | ---: | ---: | ---: | ---: |
| 1 función `≥ 0,58` | 960 (99,59 %) | 960 (99,59 %) | — | — |
| 1 función exacta (`= 1,00`) | 501 (51,97 %) | 501 (51,97 %) | — | — |
| `compare_files ≥ 0,58` | **671 (69,61 %)** | **889 (92,22 %)** | **523 (54,25 %)** | **368 (38,17 %)** |
| `compare_files ≥ 0,70` | 335 (34,75 %) | 462 (47,93 %) | 265 (27,49 %) | 219 (22,72 %) |
| `compare_files ≥ 0,75` | 257 (26,66 %) | 352 (36,51 %) | 223 (23,13 %) | 174 (18,05 %) |
| `compare_files ≥ 0,90` | 90 (9,34 %) | 171 (17,74 %) | 80 (8,30 %) | 66 (6,85 %) |
| `compare_files = 1,00` | 23 (2,39 %) | 23 (2,39 %) | 23 (2,39 %) | 23 (2,39 %) |

- **Serie inicial (`n = 459`, 96 % MSYS2):** `30/459 (6,54 %)` con 1 función exacta, pero **`221/459 (48,15 %)`** en `ab`, **`177/459 (38,56 %)`** en `ba`, **`124/459 (27,02 %)`** en media y **`109/459 (23,75 %)`** en mínimo a `τ = 0,58`.
- **Ranking entre familias de malware (`1.513` muestras, 44 familias):** el vecino más cercano acierta la familia en el **`88,24 %`** (`ab`), **`89,16 %`** (`media`) y **`89,29 %`** (`mínimo`; **`89,70 %`** en familias `≥ 25`). AUC `misma vs. otra familia`: **`0,7657`** (media); frente a controles ampliados: **`0,7583`** (`ab`) y **`0,6817`** (`ba`, degradado por asimetría direccional: `ba > ab` en `712/964` controles, diferencia media `0,105`).
- **Robustez:** quitar el componente `name` (`12` rasgos) deja intacto el AUC (`0,7579`) y las alertas (`71,4 %` `ab`, `92,4 %` `ba`). Retirar todas las funciones atribuidas a bibliotecas/instaladores/UPX/C++ mantiene las alertas a `0,58` en `68,89 %` (`651/945`, `ab`) y `91,96 %` (`869/945`, `ba`).

![Simetrización de compare_files y efecto de bibliotecas y nombre](../output/figures/v20/fig3_asimetria_y_recuperacion.png)

## 3. Atribución escalonada (32 y 64 bits), estadística avanzada y divergencia real

| Etapa acumulada (`210.245` parejas en la unión) | Parejas en etapa | Pendientes | `inicial_principal` (n=459) | `ampliada_principal` (n=964) |
| --- | ---: | ---: | ---: | ---: |
| Regla bruta (13 componentes exactos) | 0 | 210.245 | 30 (6,54 %) | 501 (51,97 %) |
| Criterio estricto: CRT/UCRT (`5.531`) + MFC (`922`) + NSIS (`708`) + Inno (`895`) + UPX (`117`) | 8.173 | 202.072 | 24 (5,23 %) | 453 (46,99 %) |
| + C++ 32b · `tipo_cpp` (`type_info`, 259 archivos) | 16.322 | 185.750 | 24 (5,23 %) | 411 (42,63 %) |
| + C++ 32b · `clase_publica` (vtable pos. 0, 97 clases) | 11.984 | 173.766 | 24 (5,23 %) | 409 (42,43 %) |
| + C++ 32b · `metodo_publico` (vtable pos. `≥ 1`, 255 clases, 934 métodos) | 57.642 | 116.124 | 24 (5,23 %) | 404 (41,91 %) |
| + C++ 64b · RTTI/vtables (`103/130` archivos PE64, 9 libs VC64) | 221 | **115.903** | **24 (5,23 %)** | **404 (41,91 %)** |

- **Certificado exacto por testigos disjuntos:** al menos **`73` combinaciones de patrones** son necesarias para cubrir los `428` controles principales residuales (`43` en infectores, `79` en la unión, `98` por serie y referencia).
- **Estadística avanzada:** bootstrap por clúster (`50.000` remuestreos sobre `921` clústeres Jaccard en ampliada): **`48,58–55,37 %`** (bruta), **`38,58–45,26 %`** (tras C++) y **`28,51–34,83 %`** (sin ambigüedades). Cotas exactas de Manski sobre los `1.248` admitidos (`284` incompletos): **`[47,84 %, 62,90 %]`** (bruta) y **`[24,44 %, 47,20 %]`** (sin ambigüedades). En *leave-one-family-out*, el `grupo 8` (8 muestras que importan `msys-2.0.dll`, 7 con GNU `coreutils`) explica el 100 % de las 18 alertas MSYS2 (`0/440` sin él), pero en ampliada retirar cualquier familia deja al menos **`485/964`** en bruta y **`349/964`** en residual. Excluir las 5 familias `< 25` no altera ni una sola alerta.
- **Divergencia estructural real en PE (`93.665` parejas residuales con código distinto):** `82.634` (`88,2 %`) solo difieren en registros o direcciones, **`6.711` (`7,2 %`) cambian la operación/instrucción** en la misma posición (`mov↔push`, `cmp↔mov`, `mov↔xor`, `lea↔sub`, `jge↔jns`, `jl↔js`), **`2.184` (`2,3 %`) cambian constantes inmediatas puras** y **`2.136` (`2,3 %`) difieren en número de instrucciones**, afectando a `194` controles en `ampliada_principal` y `4` en `inicial_principal`.

![Divergencia estructural en 93.665 parejas residuales de código distinto](../output/figures/v20/fig5_divergencia_pe.png)

## 4. Verificación sin conexión (Python 3.12 estándar)

```sh
sha256sum -c SHA256SUMS.txt
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

`comprobar.py` audita los `178` archivos del paquete, el ensayo aritmético, el corpus ELF, la paridad bit a bit en Windows x64 (`Publico/Windows-x64.json`), ambas series PE, la atribución en 32/64 bits, los testigos disjuntos, `estadistica_avanzada.py` y `comparacion_archivos.py`. Antes de publicar se superaron `57` pruebas sintéticas en memoria de los lectores RTTI (`22` + `19` + `16`), `8` pruebas antifalsificación con recálculo de `SHA256.txt` y el cotejo de `0` coincidencias con las huellas privadas.
