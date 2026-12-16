# CCBHash · Revisión integrada 1.6 (16 de diciembre de 2026)

[Leer la síntesis en dos páginas](../output/pdf/CCBHash-Sintesis.pdf) · [Nota técnica para los autores](HALLAZGOS_PARA_AUTORES.md) · [Manuscrito base 1.5](../output/pdf/ESTUDIO_CCBHASH.pdf)

Esta revisión reúne la base 1.5 (ensayo aritmético, auditoría del algoritmo y corpus público) con las ampliaciones verificadas del 14 al 16 de diciembre de 2026: reproducción nativa en Windows 11 Enterprise ARM64, extracción directa completa de los binarios públicos ELF de Cisco Talos, contraste estático de programas PE de Windows frente a referencias de malware y atribución escalonada de coincidencias (bibliotecas, instaladores, UPX y contraste estructural C++ en 32 bits).

Todos los recuentos se reproducen sin conexión y sin dependencias externas a partir del paquete adjunto en la entrega (`CCBHash-Revision-integrada.zip`). Los depósitos publicados anteriormente (`v1.4` y `v1.4.1`) permanecen sin cambios.

## 1. Qué está comprobado

### Prueba controlada y corpus público (ELF y metadatos de Bucci y col.)

- **Retornos distintos con firma igual.** 256 rutinas compiladas que calculan `3(x + c) − 1` módulo 2³² (`c = 0..255`) comparten los trece componentes de la firma CCBHash y devuelven 256 valores distintos para cualquier entrada común de 32 bits (diferencia antes de reducir entre 3 y 765, nunca múltiplo de 2³²). Sus rasgos ya coinciden antes de la reducción final. Se empleó un adaptador de formato para radare2 6.0.4 WASI; errores y respuestas vacías sin adaptar quedan aparte.
- **Reproducción en Windows 11 Enterprise ARM64 (compilación 26200).** El [piloto](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530158289) y la [ejecución completa](https://github.com/i12gocaj/ccbhash-collision-study/actions/runs/49530968025) reprodujeron desde los [metadatos originales de Bucci y colaboradores](https://zenodo.org/records/20439493) los **7.224.074 registros** de **5.489 perfiles**. No se repitió el entorno original x64.
- **Extracción directa de binarios públicos ELF ([Cisco Talos](https://github.com/Cisco-Talos/binary_function_similarity/tree/main/Binaries)).** De **19.422.541 registros elegibles**, **5.244** quedaron sin firma vinculada en ambas extracciones (`4.806` con descriptor distinto, `428` con problemas de grafo y `10` sin dirección). En **19.346.702 registros** con firma y código recuperado hay **97.842.214 parejas** con código distinto y firma idéntica:
  - `96.439.228` ya coinciden en los rasgos originales.
  - `1.276.272` coinciden al agrupar las cantidades en intervalos.
  - `126.714` necesitan resumir el texto.
  - En total, **1.402.986 parejas** requieren la reducción final.
- **Estabilidad entre extracciones.** De **7.213.444 registros** enlazados con firma en ambas extracciones, **1.524.869** cambiaron de firma. La descripción depende del entorno de la función y no permite atribuir el cambio a una única causa.
- **Parejas etiquetadas aisladas (Nmap y Z3).** Ninguna de las **449.741 parejas negativas** evaluables compartió los trece componentes; sí los compartieron **4.730 de 426.576 positivas** (etiquetas por nombre). Al comparar programas enteros, basta una coincidencia entre muchas funciones para disparar una alerta.

### Contraste PE en Windows y falsas alertas por archivo

- **Referencias.** De **1.994 muestras PE** etiquetadas en 50 familias hubo **1.683 lecturas completas** y **311 incompletas o fallidas** (`261` grafos incompletos, `18` sin funciones elegibles, `15` límites de tiempo, `14` sin funciones detectadas y `3` errores de lectura). La referencia principal comprende **1.513 archivos** de 44 familias; los **170 archivos** de seis grupos de infectores se evaluaron aparte por el posible código huésped. Cinco grupos (`2, 17, 22, 35, 44`) tienen menos de 25 lecturas completas y se excluyen de inferencias por familia.
- **Regla evaluada.** Igualdad exacta de los trece componentes en al menos una pareja de funciones; cada archivo de control cuenta una sola vez.
- **Tasas brutas frente a la referencia principal (44 familias):**

| Serie de controles | Alertas | Tasa | IC Wilson 95 % | Notas de composición |
| --- | ---: | ---: | ---: | --- |
| Inicial | 30 / 459 | 6,54 % | 4,62–9,18 % | 440 MSYS2 (`18/440`, 4,09 %, bootstrap por paquete 0,00–6,92 %) y 19 externos (`12/19`) |
| Ampliada | 501 / 964 | 51,97 % | 48,82–55,11 % | Selección por cuotas; 284 de 1.248 admitidos sin lectura completa (cota observada 597–785 en 1.248) |

- **Peso de la reducción final.** Al exigir rasgos originales idénticos se mantienen **29 de las 30 alertas iniciales** y **489 de las 501 de la ampliación**. Solo **1 y 12 alertas**, respectivamente, dependen exclusivamente de la reducción final. En la ampliación se releyeron los 12 controles y sus 28 referencias, confirmando 33 parejas (2 por agrupación de cantidades y 31 por resumen de texto, 5 de ellas con bytes idénticos). En las 1.623 parejas iniciales de código distinto y rasgos iguales, un segundo cotejo automático reprodujo 1.602 secuencias normalizadas iguales y 21 distintas.

## 2. Atribución escalonada de coincidencias

Al añadir los infectores, la unión alcanza **31/459** y **510/964** controles marcados, con **210.245 parejas de funciones** (`89.862` funciones en `1.033` archivos). Los niveles de evidencia se mantienen estrictamente separados:

| Etapa acumulada (ambas series y referencias) | Parejas en la etapa | Pendientes | Controles `inicial_principal` (n=459) | Controles `ampliada_principal` (n=964) |
| --- | ---: | ---: | ---: | ---: |
| Regla bruta (13 componentes exactos) | 0 | 210.245 | 30 (6,54 %) | 501 (51,97 %) |
| Criterio estricto: bibliotecas CRT/UCRT (`5.531`) + MFC (`922`) + NSIS (`708`) + Inno (`895`) + UPX (`117`) | 8.173 | 202.072 | 24 (5,23 %) | 453 (46,99 %) |
| + Contraste C++ 32 bits · `tipo_cpp` (`type_info`, 259 archivos) | 16.322 | 185.750 | 24 (5,23 %) | 411 (42,63 %) |
| + Contraste C++ 32 bits · `clase_publica` (vtable pos. 0, 97 clases) | 11.984 | 173.766 | 24 (5,23 %) | 409 (42,43 %) |
| + Contraste C++ 32 bits · `metodo_publico` (vtable pos. ≥ 1, 255 clases, 934 métodos) | 57.642 | 116.124 | 24 (5,23 %) | 404 (41,91 %) |

- **Instaladores y supuesto huésped.** Las 224 parejas de alta afinidad con una referencia de infectores coinciden íntegramente con plantillas públicas de NSIS; ningún huésped quedó confirmado.
- **Certificado exacto de cobertura mínima por patrones.** Las **116.124 parejas pendientes** abarcan `60.684` funciones únicas y `3.348` combinaciones ordenadas de secuencias normalizadas. Para cubrir al menos una pareja en cada uno de los **428 controles residuales** de la referencia principal (`24` iniciales + `404` ampliados) se necesitan **como mínimo 73 combinaciones de patrones**, demostrado mediante 73 controles testigos mutuamente disjuntos (`43` para 270 controles de infectores, `79` para 440 en la unión y `98` para 698 unidades por serie y referencia).
- **Tamaño y sensibilidad del residual.** El `79,5 %` (`92.297` de `116.124`) de las parejas pendientes involucra funciones con al menos 32 bytes y 8 operaciones en ambos extremos (`18/459` y `368/964` controles en principal). Incluso bajo una prueba exploratoria extrema que retira además toda pareja residual con alguna clase o entrada de tabla virtual pública compartida aunque sea ambigua, sin símbolo único o con secuencia normalizada distinta (`24.487` ambiguas en `slots`, etc.), persisten **20/459** (`4,36 %`) y **305/964** (`31,64 %`) controles en principal (`0/459` y `179/964` en infectores).

## 3. Alcance, privacidad y límites

- **Límites de inferencia.** Las tasas de falsas alertas describen únicamente las dos selecciones analizadas y la regla de igualdad exacta en los trece componentes; no se generalizan al conjunto del software de Windows ni al umbral de similitud de `0,58` (que corresponde a otra prueba). La compatibilidad con una biblioteca, un instalador, un empaquetador o una tabla virtual C++ no demuestra procedencia exacta, compilador, versión, equivalencia semántica ni parentesco entre familias.
- **Análisis estático y privacidad.** Ninguna muestra ha sido ejecutada. VirusTotal aportó únicamente metadatos y etiquetas, nunca firmas CCBHash de función. El paquete publicado excluye muestras privadas, identidades y credenciales, verificándose automáticamente la ausencia de todas las huellas privadas antes de cerrar la entrega.

## 4. Cómo verificar la entrega sin conexión

Descargue `CCBHash-Revision-integrada.zip` de la release `v1.6`, compruebe su SHA-256 con `SHA256SUMS.txt` y ejecute con Python 3.12 (sin paquetes externos y sin red):

```sh
unzip CCBHash-Revision-integrada.zip
cd CCBHash-Revision-integrada
python3 -I -B comprobar.py
```

`comprobar.py` verifica las huellas `SHA256.txt` de los 166 archivos del paquete, el ensayo aritmético de 256 rutinas, los totales del corpus público ELF, los verificadores independientes de ambas series PE y toda la cadena de atribución (`verificar.py`, `lotes.py`, `clases.py`, `metodos_publicos.py` y `cobertura_final.py`, incluidos los testigos disjuntos).
