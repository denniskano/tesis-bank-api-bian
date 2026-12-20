# Libreto de la presentación

| | |
|---|---|
| Grupo | 10. Alex Mancilla Antay y Dennis Jack Paitan Cano |
| Láminas | `Presentacion_Resultados_Grupo10.pdf` |
| Corrida | 5 de diciembre de 2026 |
| Cómo leerlo | Lo fijado de antemano es convención. Lo que salió de los archivos es resultado. |

---

## 1. Portada

Somos Alex Mancilla y Dennis Jack Paitan, grupo 10. La tesis mide si el YAML de una API bancaria cuenta el mismo negocio que un Service Domain de BIAN.

Hoy no traemos el plan. Traemos el corpus público ya corrido, el 5 de diciembre de 2026, y el número que salió de cada archivo.

## 2. Lo que ya está corrido

El procedimiento tomó cada archivo que pasó la comprobación y lo cruzó con 242 Service Domains. Informó uno solo por archivo: el de mayor correspondencia estructural, E. No promedia archivos.

De 61 archivos con score:

- 1 queda en Media: la parte II de pagos de Baréin, 0,61.
- 2 quedan en Baja: los pagos del Reino Unido, 0,56, y el XPIS de openFinance, 0,55.
- 58 quedan en Nula.
- Ninguno llega a Alta.

Ese número es el AlignmentScore: la media aritmética de S, E y C, con el mismo peso. Los cortes que convierten el número en Alta, Media, Baja o Nula los fijamos nosotros antes de ver estos resultados. No salen de los datos. Un nivel no es un dictamen de que el banco esté bien o mal modelado.

## 3. La pregunta

La pregunta es anterior al despliegue. El contrato trae rutas, el verbo HTTP, el `operationId` y las referencias a esquemas. El Service Domain trae behaviors y objetos de negocio.

Si el YAML dice `paymentRequest` y el dominio dice `PaymentOrder`, alguien puede sospechar que hablan de lo mismo. Esa sospecha no dejaba un número en el expediente.

El producto, por archivo, es cinco cosas:

1. El dominio que el procedimiento informa.
2. S, el parecido de significado.
3. E, la correspondencia de la estructura REST.
4. C, la cobertura de los conceptos del dominio.
5. El AlignmentScore, la media de esos tres, y el nivel, que es la etiqueta del corte.

## 4. El corpus

El 2 de diciembre bajamos, sin cuenta, los contratos públicos que el parser puede abrir. Son 67 OpenAPI. No es una muestra al azar y no representa el crédito. La tabla cuenta archivos, no bancos.

| Origen | Contrato | OpenAPI |
|---|---|---:|
| Reino Unido | Read/Write v4.0.1 | 6 |
| Berlin Group | XS2A | 5 |
| Berlin Group | openFinance | 18 |
| Francia | STET 1.6.3.2 | 2 |
| Polonia | PolishAPI 3.0 | 3 |
| Chequia | COBS 9.0.0 | 1 |
| Australia | CDR banca 1.36.0 | 1 |
| Nueva Zelanda | Payments NZ | 2 |
| Baréin | CBB Open Banking 1.0.0 | 6 |
| Emiratos | YAML de Nebras | 20 |
| Eslovaquia | VÚB, el XS2A de un banco, no el estándar del país | 1 |
| India | ReBIT 2.1.0, el flujo del agregador | 1 |
| México | CNBV, cajeros | 1 |
| | | 67 |

Nebras y openFinance pesan en la tabla porque son muchos archivos, no porque su score sea más alto. STET son dos archivos del mismo estándar: uno Swagger 2 y uno OpenAPI 3. Chequia, Australia, VÚB, ReBIT y la CNBV entran con un solo archivo.

La referencia es BIAN v14.0.0, commit `b58bf4c`, licencia Apache-2.0.

- 258 YAML en esa referencia.
- 16 no tienen operaciones y no entran al score.
- 242 Service Domains con operaciones son los que recorre el procedimiento.

FDX y el estándar italiano piden cuenta. No entraron. Tampoco entra el YAML de un banco emisor: el corpus es documentación pública, no el contrato desplegado de un banco.

## 5. Quién entra al score

Antes del score hay una comprobación. El parser lee el archivo y anota cuántas operaciones ve, cuántos esquemas ve y si cada referencia apunta a un esquema que existe. Firmar quiere decir que esa anotación coincide con lo que el propio archivo declara.

El ejemplo es el YAML de cuentas del Reino Unido. El archivo declara 29 operaciones y 243 esquemas. El parser cuenta 29 y 243. Firma. Recién ahí hay AlignmentScore.

Si no coincide, el archivo sigue en el informe, con la causa, y no tiene S, ni E, ni C, ni nivel.

De los 67, firman 61. Seis no:

- PolishAPI, el Swagger 2 de STET y ReBIT tienen los modelos en `definitions`. El parser solo lee `components`, no puede comprobar esos esquemas y se detiene.
- El diccionario de openFinance no trae operaciones. Sin operaciones no hay nada que puntuar.

Los cajeros de la CNBV también son Swagger 2. No traen modelos en `definitions`, así que sí firman. Después ningún dominio les abre un par y quedan en Nula, con score 0. Firmar no significa estar alineado. Solo significa que el archivo se puede puntuar.

Hay otra cuenta, 64 de 70. Es la lista de la comprobación cuando también se firman tres dominios de BIAN que T1 a T14 fijan de antemano: SavingsAccount, CurrentAccount y PaymentOrderInitiation. Esos tres firman. 61 más 3 son 64. El procedimiento del corpus no puntúa esos tres dominios como si fueran contratos. Puntúa los 61.

## 6. El procedimiento

Entra un archivo, o una carpeta. Sale un dominio, un score y un nivel.

1. `evaluate_contract.py` lee y firma.
2. Si firmó, `score_against` lo cruza con cada uno de los 242 dominios.
3. Una puerta decide qué operación del banco se puede emparejar con qué operación del dominio.
4. De los 242 resultados se informa el de mayor E. Si otro dominio tiene más AlignmentScore pero menos E, no se informa.

La puerta abre por una de tres condiciones:

- El nombre del recurso se parece, con un Jaccard de al menos 0,40.
- El último tramo de la ruta es igual a la cabeza del nombre del dominio.
- El verbo HTTP es el mismo, el Jaccard del recurso llega al menos a 0,25 y esa cabeza coincide.

El parecido de los esquemas no abre la puerta. Si una operación del contrato no recibe par, no se tira: entra en E como cero.

La fórmula es la media. Esos tres pesos, un tercio cada uno, son convención. Los fijamos nosotros. No salen de una regresión.

```text
AlignmentScore = (S + E + C) / 3
```

**S oficial** es un coseno. El modelo es MiniLM, ya entrenado, `paraphrase-multilingual-MiniLM-L12-v2`, sin ajuste con datos nuestros. Se calcula solo sobre los pares que la puerta ya cerró. MiniLM no abre pares nuevos ni cierra los que hay. Hay otro S, el léxico, hecho de Jaccard y TF-IDF. Lo calculamos y no entra a la fórmula.

**E** es la media, sobre todas las operaciones del contrato, de una nota por par. Esa nota reparte seis pesos que también fijamos nosotros y que suman uno:

| Pieza | Peso |
|---|---:|
| Recurso | 0,25 |
| Acción | 0,10 |
| Ruta | 0,20 |
| Verbo | 0,15 |
| Profundidad | 0,15 |
| Esquema | 0,15 |

La operación sin par aporta cero a esa media. Por eso un archivo con muchos endpoints sueltos tiene un E bajo aunque los pocos pares que abrió estén bien.

**C** es una fracción. De las etiquetas CR y BQ del Service Domain, cuántas recibieron al menos un par. CR es el registro de control del dominio. BQ califica un behavior, como un cargo o un depósito. Si todas las etiquetas del dominio tienen par, C es 1. Si ninguna tiene par, C es 0.

## 7. Arquitectura

Esta lámina es el mismo recorrido de la figura de arquitectura de la tesis, en horizontal para que se lea en la pantalla. El OpenAPI entra por la izquierda. Hay dos líneas de comandos y un solo núcleo.

Señalar el documento. Es un YAML o un JSON. Puede ser un archivo o una carpeta.

Señalar la línea de comandos. Los dos programas están en `src/corpus`. Los dos llaman a `score_against`, que está en `src/corpus/run_corpus.py`. El cálculo de la puerta, el húngaro y MiniLM sigue en `src/alignment`.

- `src/corpus/evaluate_contract.py` es el procedimiento. Recorre los 242 Service Domains e informa el de mayor E.
- `src/corpus/run_corpus.py` no recorre los 242. Usa el dominio que ya está escrito en `process.yml`. Eso es T1 a T14.

Al señalar «informa el de mayor E», decir cómo se elige. `score_against` corre una vez por cada Service Domain firmado. En cada corrida la puerta arma los pares, el húngaro asigna, y E de ese dominio es la media de la nota de cada operación del contrato. La operación sin par entra como cero. S y C se calculan en la misma corrida, y el AlignmentScore es la media de los tres. Esos tres no eligen el dominio.

De las 242 corridas se descartan las que no abrieron ningún par. Entre las que sí abrieron, se ordena por E de mayor a menor. El primero de esa lista es el dominio informado. Si dos dominios empatan en E, gana el de mayor AlignmentScore. Si empatan en E y en AlignmentScore, el informe se queda con los dos. Después, si todavía hay empate, se mira el número de pares y, al final, el nombre.

Un dominio puede tener más AlignmentScore y quedar fuera. En cuentas del Reino Unido, DirectDebit llega a 0,38 y VirtualAccount a 0,33. Se informa VirtualAccount, porque su E es mayor. Si ningún dominio abre un par, no hay a quién informar y el score del archivo es 0. Eso les pasa a 33 de los 61 firmados.

`process.yml` es el cilindro de la derecha. Ahí están las carpetas del corpus y el dominio fijado. `protocol.yml` no está en ese cilindro: lo lee `protocol.py`, abajo a la derecha. Ahí viven la puerta, los pesos de E, la fórmula y los cortes. No están escritos en el código.

## 8. parser.py lee y firma

Señalar la primera caja del núcleo. PyYAML lee el YAML y `json` lee el JSON. `process_file` recorre `paths` y se queda con los verbos del protocolo. Cada operación queda en una fila: ruta, verbo, `operationId`, parámetros y el esquema de `components`. El Service Domain de BIAN no entra por otro lector. Pasa por el mismo parser.

La firma no es el match. `load` compara esa extracción con lo que el propio archivo declara. Tiene que coincidir el número de operaciones, el de esquemas y el de propiedades directas, y no puede quedar un `$ref` sin definición. Tiene que haber operaciones. Si es Swagger 2 y los modelos están en `definitions`, no firma, porque el parser solo lee `components`.

La flecha punteada baja a la caja naranja. El archivo sigue en el informe, con la causa, y no tiene pares ni score.

## 9. Cómo un OpenAPI hace match con BIAN

Esta es la caja `matching.py`. El match es operación contra operación. No es el archivo entero contra el dominio entero.

La puerta mira cada operación del contrato contra cada behavior del dominio. Abre si se cumple una de tres. El parecido es el Jaccard: los tokens en común, divididos entre los tokens de la unión. Esos tokens salen del `operationId` y de la ruta.

- El recurso llega al menos a 0,40.
- El último tramo de la ruta es igual a la cabeza del dominio. Esa cabeza es el último token del primer tramo de la ruta de BIAN: en PaymentRail es rail, y en PaymentOrderInitiation es initiation. Por eso una ruta que termina en `payment` no abre PaymentOrderInitiation.
- El verbo HTTP es el mismo, el Jaccard del recurso llega al menos a 0,25 y esa cabeza también coincide.

El esquema no abre la puerta. Puede parecerse y, si la puerta no abrió, no hay par.

Entre las operaciones que sí pasaron, la asignación es húngara, de peso máximo. Cada operación del contrato queda con a lo sumo un behavior, y cada behavior con a lo sumo una operación del contrato. El peso de ese par es su E. El algoritmo está escrito en `matching.py`. No usa una librería externa. La operación que no recibe par no se tira: entra en E como cero.

## 10. Qué entra en E y en C

E de un par no es un solo parecido. Es una suma de seis piezas. Los pesos están en `protocol.yml`, suman uno y no salen de etiquetas.

| Pieza | Peso |
|---|---:|
| Recurso, Jaccard de tokens | 0,25 |
| Acción, el primer término del `operationId` | 0,10 |
| Ruta | 0,20 |
| Verbo | 0,15 |
| Profundidad de la ruta | 0,15 |
| Esquema | 0,15 |

El verbo vale 1 si es el mismo, 0,5 si los dos son de lectura o los dos de escritura, y 0 si uno lee y el otro escribe. Lectura es GET o HEAD. Escritura es POST, PUT, PATCH o DELETE. La acción vale 1 si el primer término del `operationId` cae en la misma familia del protocolo, y 0 si no. La profundidad compara cuántos tramos tiene cada ruta. El esquema es otro Jaccard, y pesa dentro de E: no sirve para abrir la puerta.

E del archivo es la media de esas notas sobre todas las operaciones del contrato. Las que no tuvieron par aportan cero, y por eso un archivo con muchos endpoints sueltos tiene un E bajo.

En esta misma caja se calculan otras dos cosas. El S léxico es la media de un Jaccard de tokens y de un coseno TF-IDF. Se calcula y no entra al AlignmentScore. C es una fracción: de las etiquetas CR y BQ del dominio, cuántas recibieron al menos un par. CR es el registro de control. BQ califica un behavior.

## 11. semantic.py y protocol.py

La flecha «pares» entra a `semantic.py`. Ahí está el S oficial. El modelo es MiniLM, `paraphrase-multilingual-MiniLM-L12-v2`, ya entrenado, sin ajuste con datos nuestros. Los vectores se normalizan y el coseno es el producto punto. Solo corre sobre los pares que la puerta ya cerró. Si no hay pares, MiniLM no corre. No abre pares nuevos ni cierra los que hay.

La flecha «S» entra a `protocol.py`. Este módulo no calcula un parecido. Lee `protocol.yml`, donde están la puerta, los pesos y los cortes, y cierra el número: S más E más C, dividido entre tres. Esos tres pesos son convención. Los cortes 0,80, 0,60 y 0,40 ponen Alta, Media, Baja o Nula. No están escritos en el código.

La flecha verde baja al informe: dominio, pares, S, E, C, score y nivel. De los 242 dominios se informa el de mayor E. Varios archivos no se promedian.

## 12. Los niveles son convención

El nivel no se aprende.

| Nivel | AlignmentScore |
|---|---|
| Alta | 0,80 o más |
| Media | 0,60 a 0,79 |
| Baja | 0,40 a 0,59 |
| Nula | menor que 0,40 |

Esos tres cortes se escribieron antes de la muestra M1. M1 no se usó para moverlos.

También probamos otros dos repartos de peso entre S, E y C: `(0,50, 0,30, 0,20)` y `(0,20, 0,50, 0,30)`. No reemplazan el tercio oficial. Sirven para ver si el nivel depende del reparto.

- En el dominio que el procedimiento informa, cinco archivos cambian de nivel.
- En T1 a T14, con el dominio fijado, las catorce filas siguen en Nula.

## 13. El corpus, por nivel

Esta lámina es el resultado, no la convención. Cada barra es un origen.

- Verde: Media. Solo Baréin.
- Naranja: Baja. Aparece en Reino Unido y en openFinance.
- Azul: Nula con al menos un par.
- Gris: el archivo firmó y no abrió ningún par. El score es cero porque E es cero y C es cero, y S no tiene pares sobre los cuales calcularse.
- Trama: el archivo no firmó y por eso no tiene score.

Nebras y openFinance tienen las barras más largas porque son muchos archivos, no porque su score sea más alto.

De los 61 firmados:

- 33 no abren ningún par. Esos 33 son Nula.
- 25 abren algún par y aun así quedan bajo 0,40.
- 33 más 25 son las 58 Nula.
- Los tres que faltan son el Media y las dos Baja.

## 14. Los tres que salen de Nula

Estos tres son el resultado que pasa el corte de 0,40. En los tres, C es 1,00: toda etiqueta CR o BQ del dominio informado recibió al menos un par. S es MiniLM.

| Archivo | Pares | Dominio | S | E | C | Suma | Score |
|---|---|---|---:|---:|---:|---:|---:|
| Baréin, pagos, parte II | 10 de 16 | StandingOrder | 0,54 | 0,28 | 1 | 1,82 | 0,61 Media |
| Reino Unido, pagos | 10 de 41 | StandingOrder | 0,58 | 0,11 | 1 | 1,69 | 0,56 Baja |
| openFinance, XPIS | 6 de 21 | PaymentOrderInitiation | 0,51 | 0,15 | 1 | 1,66 | 0,55 Baja |

Baréin. Diez pares de dieciséis dejan seis operaciones en cero, y esas seis bajan la media de E hasta 0,28. Aun así, 0,28 es bastante más que el E de los otros dos, y con C en 1 la media pasa 0,60. 1,82 dividido entre tres es 0,61, Media.

Reino Unido. S es 0,58, más alto que el de Baréin. E es 0,11, porque 31 operaciones entran como cero. 1,69 dividido entre tres es 0,56, Baja. Un parecido de significado de 0,58 no saca el archivo de Baja, porque E pesa un tercio, igual que S.

XPIS. 1,66 dividido entre tres es 0,55, Baja. El YAML de openFinance no se pega en la tesis. El número sí, porque el archivo pasó por el mismo parser.

## 15. De los que abren un par, tres pasan 0,40

Esta lámina deja fuera los 33 ceros, para que se vean los 28 que sí abrieron al menos un par.

- Las líneas punteadas son los cortes de convención: 0,40 y 0,60.
- La barra verde es Baréin.
- Las dos naranjas son Reino Unido y el XPIS.
- El resto, en azul, abre pares y se queda en Nula.

Abrir un par no alcanza para salir de Nula. Hay que subir la media, y E casi siempre la mantiene abajo.

## 16. Se informa el dominio de mayor E

El dominio de la tabla anterior no es el de mayor score. Es el de mayor E.

| Archivo | Se informa | No se informa |
|---|---|---|
| Reino Unido, cuentas | VirtualAccount, 0,33 | DirectDebit, 0,38 |
| Baréin, cuentas | VirtualAccount, 0,31 | StandingOrder, 0,55 |
| openFinance, AIS | SavingsAccount, 0,36 | InvestmentAccount, 0,48 |

En los tres, el dominio que queda fuera tiene más AlignmentScore y menos E. La regla es deliberada. E mide si la estructura abrió y cómo de bien. Un score más alto puede venir de un S o un C altos sobre un E pequeño. El procedimiento no se queda con ese.

## 17. T1 a T14 responden otra pregunta

T1 a T14 no eligen dominio. El dominio ya está escrito en la configuración. Son ocho archivos y catorce filas, porque varios YAML se cruzan dos veces, contra dos dominios distintos. No son catorce bancos.

Se corrieron el mismo 5 de diciembre, a las 04:50:49 UTC. Las catorce quedan en Nula.

T1 es el YAML de cuentas del Reino Unido, el de 29 operaciones, fijado contra SavingsAccount.

- La puerta abre 3 pares de 29.
- S MiniLM, sobre esos tres pares, es 0,61.
- E es 0,06, porque las otras 26 operaciones entran como cero.
- C es 0,30: tres de cada diez etiquetas del dominio recibieron par.
- La suma es 0,97. Dividida entre tres da 0,32, Nula.

MiniLM ve parecido en los tres pares. La media no sale de Nula porque E y C pesan lo mismo que S.

El YAML de pagos del Reino Unido, fijado de antemano contra PaymentOrderInitiation, es la fila T3.

- La ruta termina en `payment`, no en `initiation`.
- La puerta no abre ningún par. E es 0, C es 0, el score es 0.
- Cuando el procedimiento puede elegir, ese mismo archivo informa StandingOrder y queda en 0,56, Baja.

T3 y el 0,56 no se contradicen. Preguntan cosas distintas. Lo mismo les pasa a T5, T8, T12 y T14: el dominio fijado es PaymentOrderInitiation y la puerta no abre.

## 18. La tipología se lee en los pares

La tipología no es un cuarto score y no entra a la fórmula. Es una lectura de los pares que el procedimiento ya dejó, sobre el dominio informado. Un archivo puede caer en más de una barra.

| Tipo | Archivos | Qué se lee |
|---|---:|---|
| Estructural | 61 | La operación no recibió par. Ningún archivo entrega todas sus operaciones. Los 33 sin par son solo estructurales. |
| Semántica | 17 | Hay par, el verbo cae en la misma familia, y el coseno MiniLM de ese par queda bajo 0,45. |
| Modelado | 13 | Hay par y las bolsas de propiedades no comparten ningún token. |
| REST / contrato | 7 | Hay par, pero el verbo del banco y el verbo de BIAN no caen en la misma familia. |

El 0,45 de la fila semántica es otro corte de convención. Sirve para esta lectura. No recorta el S oficial.

Las familias de verbo también están fijadas: consultar es GET o HEAD, abrir es POST, actuar es PUT, PATCH o DELETE.

## 19. M1 no valida el AlignmentScore

El 4 de diciembre, dos personas externas etiquetaron 73 filas: Junior Sanchez Encalada y Daniel Olano Burga. Alex y Dennis no etiquetaron. La hoja no mostraba scores.

La pregunta de la fila no era el AlignmentScore del archivo. Era si las dos operaciones, la del banco y la del dominio, hablan del mismo recurso de negocio.

- Un acierto es una fila que el protocolo emparejó y el especialista marcó coincide.
- Un falso positivo es una fila emparejada marcada no coincide.
- Un falso negativo es una fila no emparejada marcada coincide.
- La precisión es aciertos sobre todo lo que el protocolo emparejó.
- El recall es aciertos sobre todo lo que el especialista marcó coincide.
- El F1 es la media armónica de esas dos.

| Especialista | Aciertos | Falsos positivos | Falsos negativos | Precisión | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Junior Sanchez Encalada | 14 | 2 | 5 | 0,8750 | 0,7368 | 0,8000 |
| Daniel Olano Burga | 14 | 2 | 3 | 0,8750 | 0,8235 | 0,8485 |

No promediamos 0,8000 y 0,8485. Son dos lecturas.

Coinciden en 59 de las 73 filas. El kappa es 0,51. Mide acuerdo por encima del azar, con tres categorías: coincide, no coincide, y no puedo decirlo. No comparten ningún falso positivo ni ningún falso negativo. El error de uno no es el error del otro.

Eso no valida el AlignmentScore. M1 juzga filas de operaciones. El score juzga un archivo entero. El F1 único no existe todavía: en 14 filas los dos no coinciden, y las tiene que resolver el asesor. El asesor sigue por designar.

## 20. Lo que este resultado no dice

- Un 0,56 no se hereda al archivo de al lado. Cada fila es ese YAML contra el dominio que se informó.
- Payments NZ, Baréin, Chequia, Nebras y openFinance están publicados en internet. Con eso alcanza para consultarlos y calcular el score. No alcanza para pegar el YAML en la tesis ni para volver a publicarlo.
- BIAN sí se puede citar: es Apache-2.0. El 0,61 de Baréin está en la tabla. El archivo de Baréin no está copiado en el PDF.
- No hay banco emisor, no hay despliegue y no calculamos VAN ni TIR.
- No hay desviación, intervalo ni prueba de significancia. No los calculamos, y no los vamos a presentar como si existieran.

El corpus de esta tesis ya pasó. Un archivo nuevo entra por el mismo comando:

```bash
python src/corpus/evaluate_contract.py
```

y la ruta del YAML.

## 21. Para la sustentación

1. Hay un procedimiento. Entra un OpenAPI y sale un dominio, un score y un nivel.
2. El corpus público ya pasó por ese procedimiento. De 61 archivos con score, uno es Media, dos son Baja y 58 son Nula.
3. Casi todo queda en Nula porque E pesa un tercio, igual que S. Un MiniLM de 0,61, como en T1, no compensa un E de 0,06.
4. T1 a T14 fijan el dominio antes de correr. Esa pregunta también queda en Nula, y no es la misma que elegir el dominio por E.
5. M1 da dos lecturas externas, con F1 0,8000 y 0,8485 y kappa 0,51. No cierra un F1 único y no valida el AlignmentScore del archivo.
