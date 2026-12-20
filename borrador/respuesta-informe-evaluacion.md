# Respuesta al informe del 27 de noviembre de 2026

Esta nota responde al informe del 27 de noviembre sobre el borrador del 21 de noviembre. El borrador del 5 de diciembre la sustituye. El resultado oficial es la corrida de `src/corpus/evaluate_contract.py`: 67 archivos en las carpetas, 61 firmados, uno en Media, dos en Baja y 58 en Nula. T1 a T14 responden la pregunta con el dominio fijado, y se regeneran con `src/corpus/run_corpus.py`. I1 a I6 no están en la tesis. No adjuntar esta nota como si describiera el PDF actual.

Grupo 10. Alex Mancilla Antay y Dennis Jack Paitan Cano. Asesor: por designar.

El informe califica el Borrador 1 del 21 de noviembre. Nota 14,9/20. Estos párrafos no reescriben esa nota. Cada uno sustituye o añade el tramo que el informe marcó. Las cifras salen de archivos del repositorio. No hay un F1 único.

## Portada

Asesor: por designar. La adjudicación de las 14 filas de la muestra M1 queda pendiente de esa designación.

Sale de la portada del borrador y de `etiquetado/desacuerdos-m1.xlsx`.

## Hipótesis y variables

H1–H4 se quedan. Son proposiciones de diseño: dicen cómo esperamos que se comporte el instrumento. No son hipótesis estadísticas y no las contrastamos con una prueba. El §1.5 y el §1.11 dicen lo mismo cuando se leen así. La matriz del Anexo E las trata como hipótesis de diseño.

Lo que sí contrastamos, el 4 de diciembre de 2026, es otra cosa. Dos especialistas marcaron si una fila de M1 habla del mismo recurso de negocio. Cruzamos esa marca con la asignación del protocolo 2. Son 73 filas. No contrastamos los cortes de nivel. No contrastamos el AlignmentScore de I1–I6.

En el Anexo F las piezas quedan así. Lo que fijamos nosotros: los pesos de E, la puerta, el modelo MiniLM y la regla de C. Lo que sale del piloto del 6 de noviembre: S, E, C, AlignmentScore y nivel, en I1–I6. Lo que sale del etiquetado: el veredicto de cada fila, y de ahí la precisión, el recall y el F1 de cada especialista, más el kappa entre ellos. Alta, Media, Baja y Nula no son una variable validada. Son cortes de diseño.

Sale de `config/protocol.yml` y de `etiquetado/resultado-m1-dos-especialistas.json`.

## Cómo elegimos las siete instancias, y qué no entra

Este apartado describe el borrador del 21 de noviembre. I1 a I6 no están en la tesis del 5 de diciembre.

La población es cualquier par contrato OpenAPI bancario × Service Domain BIAN. Las siete instancias no son una muestra aleatoria y no son siete contratos.

I1 es cuentas de Open Finance Brasil, accounts 2.4.2, contra Savings Account. I4 es pagos, payments 4.0.0, contra Payment Order Initiation. I2 repite el YAML de I1 contra Current Account. I3b repite el YAML de I3a contra Current Account. Los repetimos a propósito: no son otro banco. I3a es opendata-accounts 1.0.1 contra Savings Account. I5 es automatic-payments 2.0.0 contra Payment Order Initiation. I6 es enrollments 2.1.0 contra Payment Order Initiation. Es el control negativo: FIDO no es una orden de pago.

Los YAML salen de OpenBanking-Brasil/openapi y de bian-official/public, release 14.0.0, licencia Apache-2.0. No hay datos de clientes. No hay YAML de un banco emisor. El especialista recibió la hoja en blanco. No recibió scores ni la clave del equipo. openFinance del Berlin Group no entró a M1: la licencia no está leída.

Sale de `borrador/Borrador_Semana10.md`, `corpus/README.md` y `etiquetado/clave-equipo.json`.

## Resultados

No hay desviación, intervalo ni prueba de significancia en ninguna corrida. No los calculamos.

La tabla de abajo es la corrida del 6 de noviembre de 2026. No es la Tabla III.6 del borrador del 5 de diciembre, y no es el resultado oficial. S de esa tabla es MiniLM. E y C son del matching de esa corrida.

| ID | S léxico | S MiniLM | E | C | Score v0 | Score v1 | Nivel | Pares |
|----|----------|----------|---|---|----------|----------|-------|-------|
| I1 | 0,01 | 0,56 | 0,35 | 0,40 | 0,26 | 0,44 | Nula → Baja | 4/6 |
| I2 | 0,01 | 0,53 | 0,47 | 0,50 | 0,33 | 0,50 | Nula → Baja | 5/6 |
| I3a | 0,00 | 0,45 | 0,56 | 0,20 | 0,25 | 0,41 | Nula → Baja | 2/2 |
| I3b | 0,00 | 0,46 | 0,56 | 0,20 | 0,25 | 0,41 | Nula → Baja | 2/2 |
| I4 | 0,00 | 0,52 | 0,29 | 0,25 | 0,18 | 0,35 | Nula → Nula | 3/6 |
| I5 | 0,03 | 0,59 | 0,32 | 0,50 | 0,28 | 0,47 | Nula → Baja | 4/7 |
| I6 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | Nula → Nula | 0/8 |

Esos siete números no se recalcularon con el protocolo 2. Open Finance Brasil está copiado en `corpus/open-finance-brasil/` y no entró en la muestra de `config/proceso.yml`.

### Etiquetado M1

La unidad es la fila. Hay 73. No son una muestra al azar de todos los pares banco × BIAN. El recall se mide dentro de esa lista.

Un acierto es una fila que el protocolo asignó y el especialista marcó `coincide`. Un falso positivo es una fila asignada marcada `no coincide`. Un falso negativo es una fila no asignada marcada `coincide`. El verdadero negativo no entra en el F1. `no puedo decirlo` queda fuera.

| Especialista | Coincide | No coincide | No puedo decirlo | Precisión | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Junior Sanchez Encalada, 04/12/2026 | 19 | 53 | 1 | 0,8750 | 0,7368 | 0,8000 |
| Daniel Olano Burga, 04/12/2026 | 17 | 55 | 1 | 0,8750 | 0,8235 | 0,8485 |

Junior: 14 aciertos, 2 falsos positivos, 5 falsos negativos, 51 verdaderos negativos. M1-034 queda fuera. Daniel: 14 aciertos, 2 falsos positivos, 3 falsos negativos, 53 verdaderos negativos. M1-073 queda fuera. Acuerdan en 59 de 73 filas. Kappa de Cohen 0,51, con las tres categorías. No promediamos 0,8000 y 0,8485. El F1 único no está: 14 filas siguen en `etiquetado/desacuerdos-m1.xlsx`.

Alex Mancilla Antay y Dennis Jack Paitan Cano no etiquetaron esta muestra.

### Protocolo 2 sobre el corpus de la tesis

El 5 de diciembre de 2026, 04:50:49 UTC, corrimos el protocolo 2 sobre la muestra de `config/process.yml`. El informe está en `resultados/INFORME.md`. Los scores, en `resultados/matching_v2/`. La firma de esa corrida es 64 de 70 archivos: 61 de las carpetas del corpus y tres Service Domains que T1 a T14 fijan. PolishAPI, el Swagger 2 de STET, el Swagger 2 de ReBIT y el diccionario de openFinance no firman.

Cada fila es un archivo entero contra un dominio fijado de antemano. No es el dominio que el instrumento elegiría al recorrer BIAN. La operación sin par entra en E como 0. S MiniLM no abre pares. Todas quedan en Nula.

| ID | Contrato | Dominio fijado | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| T1 | Reino Unido, cuentas | SavingsAccount | 3/29 | 0,17 | 0,61 | 0,06 | 0,30 | 0,32 | Nula |
| T2 | Reino Unido, cuentas | CurrentAccount | 3/29 | 0,17 | 0,62 | 0,06 | 0,30 | 0,33 | Nula |
| T3 | Reino Unido, pagos | PaymentOrderInitiation | 0/41 | 0,00 | — | 0,00 | 0,00 | 0,00 | Nula |
| T4 | XS2A | SavingsAccount | 4/45 | 0,10 | 0,43 | 0,05 | 0,40 | 0,29 | Nula |
| T5 | XS2A | PaymentOrderInitiation | 0/45 | 0,00 | — | 0,00 | 0,00 | 0,00 | Nula |
| T9 | STET | SavingsAccount | 1/15 | 0,02 | 0,49 | 0,04 | 0,10 | 0,21 | Nula |
| T10 | STET | PaymentOrderInitiation | 1/15 | 0,02 | 0,43 | 0,02 | 0,25 | 0,23 | Nula |
| T11 | Chequia | SavingsAccount | 1/50 | 0,03 | 0,38 | 0,01 | 0,10 | 0,16 | Nula |
| T12 | Chequia | PaymentOrderInitiation | 0/50 | 0,00 | — | 0,00 | 0,00 | 0,00 | Nula |
| T13 | Australia | SavingsAccount | 2/19 | 0,04 | 0,43 | 0,06 | 0,20 | 0,23 | Nula |
| T14 | Australia | PaymentOrderInitiation | 0/19 | 0,00 | — | 0,00 | 0,00 | 0,00 | Nula |

T6, T7 y T8 se calcularon y están en `resultados/matching_v2/`. Son openFinance del Berlin Group. La licencia no está leída. No entran en esta tabla.

El 0,44 del piloto no desapareció: no está en esta tabla. I1 emparejó 4 de 6 operaciones y E fue 0,35. T1 empareja 3 de 29 y E es 0,06. MiniLM en T1 es 0,61. El score es (0,61 + 0,06 + 0,30) / 3 = 0,32. En T3, T5, T12 y T14 la puerta no abre ningún par contra PaymentOrderInitiation: la ruta del banco termina en `payment`, no en `initiation`. E es 0 y el score es 0.

La corrida del corpus, el 5 de diciembre a las 05:40:34 UTC, recorre los 61 archivos firmados contra los 242 dominios e informa el de mayor E. En cuentas del Reino Unido informa VirtualAccount, score 0,33, Nula. En pagos informa StandingOrder, score 0,56, Baja. Ese 0,56 no sustituye a T3. T3 obliga PaymentOrderInitiation. El informe está en `resultados/evaluacion/corpus/INFORME.md`.

Sale de `borrador/Borrador_Semana10.md`, `resultados/INFORME.md`, `resultados/matching_v2/`, `resultados/evaluacion/account-info-openapi__payment-initiation-openapi/INFORME.md` y `etiquetado/resultado-m1-dos-especialistas.json`.

## Discusión

Los vacíos V1–V5 y la matriz de 20 trabajos del capítulo II siguen siendo el contraste con lo ya citado. No añadimos papers. Esos trabajos no etiquetan el par OpenAPI bancario × Service Domain. Esta tesis tiene ahora dos lecturas externas sobre 73 filas. No tiene un F1 adjudicado.

Un equipo de arquitectura puede leer el nivel como una señal del instrumento. No puede tratar Baja o Nula como un dictamen de negocio. En el piloto, cinco instancias pasan de Nula a Baja cuando S deja de ser léxico y pasa a MiniLM. Eso es un cambio de salida del modelo. No prueba que el par sea el recurso correcto. En el protocolo 2, MiniLM en T1 es 0,61 y el nivel sigue en Nula, porque E y C bajan la media.

Sale del capítulo II del borrador, de la Tabla III.6 y de `resultados/matching_v2/T1/scores.json`.

## Dos conclusiones que se añaden

No reescribimos las seis conclusiones del 21 de noviembre.

El protocolo 2, cruzado con Junior Sanchez Encalada y con Daniel Olano Burga, da dos F1: 0,8000 y 0,8485. El kappa es 0,51. Eso no valida el AlignmentScore de I1–I6 ni el de T1–T14.

Las 14 filas de `etiquetado/desacuerdos-m1.xlsx` quedan abiertas mientras el asesor siga por designar.

## Validación

Junior Sanchez Encalada y Daniel Olano Burga etiquetaron el 4 de diciembre de 2026. Son externos al protocolo. Alex y Dennis no etiquetaron M1.

La hoja tiene 73 filas. El veredicto es `coincide`, `no coincide` o `no puedo decirlo`. Hay confianza y comentario. La instrucción fue decidir si las dos operaciones hablan del mismo recurso de negocio. El verbo HTTP no decide. La hoja del especialista no muestra scores. La clave del equipo no se envió.

La definición de acierto, falso positivo, falso negativo y fila fuera del F1 es la de la tabla de arriba. Kappa 0,51 sobre 59 acuerdos de 73. El asesor adjudica las 14 filas y todavía no está designado. No hay etiqueta única. No hay F1 único. El AlignmentScore no queda validado.

Sale de `etiquetado/muestra-especialista-done.xlsx`, `etiquetado/muestra-especialista-Daniel.xlsx`, `etiquetado/desacuerdos-m1.xlsx` y `etiquetado/resultado-m1-dos-especialistas.json`.

## El score no es la etiqueta

S, E, C y AlignmentScore son salida del instrumento. El veredicto del especialista es otra cosa: juicio sobre el recurso de negocio de una fila de M1. MiniLM no abre ni cierra pares. Un AlignmentScore más alto no significa que el especialista haya marcado `coincide`. La comparación v0/v1 del 6 de noviembre se queda como comparación de salidas. No es prueba de mejor alineación.

Sale de `config/protocol.yml`.

## Cortes de nivel

Alta, Media, Baja y Nula son cortes de diseño: 0,80, 0,60 y 0,40. Los fijamos antes de M1. M1 no se usó para moverlos. La sensibilidad de pesos, (0,50 / 0,30 / 0,20) y (0,20 / 0,50 / 0,30), deja T1 a T14 en Nula. En el dominio informado, cinco archivos cambian de nivel. No proponemos umbrales nuevos a partir del F1.

Sale de `config/protocol.yml`.

## allOf

En la corrida del 6 de noviembre las propiedades se cuentan en `properties` directas. `allOf` no se aplana. La firma 296/296 es de operaciones y esquemas. No contamos cuántos YAML usan `allOf` en esa corrida.

En el protocolo 2, la bolsa de esquema que entra al peso schema de E recorre `$ref`, `allOf` y objetos en línea. Esa bolsa no modifica el conteo OE1. La firma del 5 de diciembre, 64 de 70, sigue pidiendo propiedades directas. Esos 70 son los 67 de las carpetas más los tres dominios que T1 a T14 fijan.

Sale de `src/corpus/run_corpus.py` y de `resultados/INFORME.md`.

## Alcance

El resultado oficial es el del 5 de diciembre de 2026. `src/corpus/evaluate_contract.py` recorrió las 67 carpetas del corpus contra los 242 Service Domains firmados e informó el de mayor E. Firman 61. Uno queda en Media, dos en Baja y 58 en Nula. Ninguno llega a Alta. T1 a T14, en `resultados/matching_v2/`, responden otra pregunta: el dominio ya viene fijado, y las catorce filas quedan en Nula. La firma 64 de 70 de `resultados/INFORME.md` suma esos 61 y los tres dominios que T1 a T14 fijan. I1 a I6 no están en la tesis y no son ese resultado.

Sale de `resultados/evaluacion/corpus/INFORME.md` y de `resultados/INFORME.md`.

## Qué no se concluye

MiniLM cambia S respecto del léxico en los mismos pares congelados del 6 de noviembre. No decimos que mejore la alineación. I6 queda en cero: el instrumento no asigna enrollments a una orden de pago. Eso no es la verdad de terreno de los otros seis. No hay baseline contra etiquetas para I1–I6. M1 evalúa pares de una lista armada por el protocolo 2. No evalúa el AlignmentScore de aquellas siete instancias.

Sale de la Tabla III.6 y de `etiquetado/resultado-m1-dos-especialistas.json`.

## Factibilidad

El piloto se corre en el equipo de los autores, con las versiones del commit `12c1c04`. Los CSV del parser se regeneran y no están en GitHub. MiniLM es `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, sin fine-tuning. El S léxico no usa GPU. No medimos minutos de corrida ni el hardware. No hay despliegue en un banco. No declaramos TRL. No hay plan de mantenimiento con responsables.

Sale de `borrador/Borrador_Semana10.md`, sección 7.

## Costo

El anexo del borrador deja las herramientas libres, el plazo de cinco meses y el costo de licencias en cero soles. No calculamos VAN, TIR, ROI ni costo evitado. El §3.5 ya lo dice. «Reducir retrabajo» no es un ahorro medido.

Sale del §3.5 y del Anexo H del borrador evaluado.

## Integración, seguridad y uso

El pipeline lee OpenAPI 3 y los YAML de BIAN. No está conectado a un core bancario ni a un catálogo en producción.

No hay datos de clientes. El riesgo que sí existe es de licencia y de custodia de los YAML públicos. BIAN v14 en este repositorio es el release 14.0.0, commit `b58bf4c`, Apache-2.0. Nueva Zelanda y Baréin no tienen la licencia cerrada. Chequia no la declara. Nebras es un repositorio comunitario, no el de CBUAE. openFinance del Berlin Group se bajó de carpetas `licenceRestricted` y no se redistribuye hasta leer la licencia. Por eso T6, T7 y T8 no están en la tabla de arriba. FDX y CBI Globe piden cuenta y no entraron.

La salida sirve a quien revisa un contrato antes de mapearlo a un Service Domain. No describimos roles, adopción ni un plan de cambio. T1 a T14 se repiten con `src/corpus/run_corpus.py`. El corpus, con `src/corpus/evaluate_contract.py`. El score de un archivo no se extiende al de otro.

Sale de `corpus/README.md` y de `src/corpus/evaluate_contract.py`.

## Estilo

Este apartado no se reescribe ahora. Cuando los párrafos de arriba estén aceptados, se quitan «a ojo» y «no queda un número» si siguen en el resumen o en la introducción del 21 de noviembre. Se unen las palabras partidas por un guion de fin de línea. El separador decimal de las tablas nuevas es la coma. No se cambian cifras y no se alarga una frase que ya dice el hecho.
