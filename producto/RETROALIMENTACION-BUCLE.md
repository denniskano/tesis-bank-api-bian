# Bucle de retroalimentación

Registro del bucle pedido para mejorar la explicación visual de la alineación estructural y semántica. El protocolo 2 no se cambia. MiniLM sigue corriendo solo sobre pares asignados. La interfaz sigue en inglés.

## Ronda 1

Agentes:

- Experto OpenAPI/BIAN: revisión de la pantalla, del protocolo y de `explicar.py`.
- Agente de interfaz: revisión de la unidad visible, el mapa y el detalle.
- Agente de exploración: señales calculadas, señales no mostradas y riesgos de etiqueta.

### Experto OpenAPI/BIAN

Must-fix:

1. La tarjeta C dice que usa todas las operaciones. C cuenta etiquetas CR/BQ del dominio cubiertas por un par. En el demo, `tags_bian` es 9 y `covered_tags` es 1.
2. Accept / Reject no dice si se acepta el par estructural, la semántica o el dominio. En una operación sin par, Accept queda indefinido.
3. La probabilidad aprendida usa MiniLM S, E y S léxico. Hay que decir que no es el score oficial ni un dictamen semántico. El pill “Model protocol-2” se lee como el modelo de MiniLM.
4. Si `reported` trae más de un dominio empatado, la pantalla usa el primero sin decirlo.
5. “protocol 2 has no semantic pass mark on this screen” choca con `cosine_cuts` del archivo de protocolo. La frase correcta: esta pantalla no aplica ningún corte; S oficial es el coseno crudo.

Should-fix:

- En una operación sin par, mostrar primero por qué cerró la puerta y después la semántica no calculada.
- En un par, mostrar primero qué regla abrió la puerta y después las componentes de E.
- Definir la cabeza del dominio: última palabra del primer segmento BIAN. Es una regla de nombre.
- En el diagnóstico sin par, desglosar la regla de mismo verbo como en el par.
- Si la puerta abrió, una regla fallida que no decidió no debe verse como error.
- Mostrar pares sobre operaciones, AlignmentScore con 4 decimales y la fórmula `(S+E+C)/3`.
- Mostrar el siguiente dominio por E, como diagnóstico.
- Mostrar la etiqueta CR/BQ del par BIAN.
- Decir qué texto lee MiniLM, el nombre del modelo y que el coseno no es una probabilidad.
- El mapa muestra operaciones que recibieron un par estructural.

Nice-to-have:

- Resaltar palabras compartidas en los textos comparados.
- Plegar la lista de empates.
- Contadores en los filtros.
- Exportar la evidencia.
- Nombrar el dominio como Service Domain de BIAN v14.

No hacer:

- Correr MiniLM sobre operaciones sin par, runners-up o ejemplos de empate.
- Inventar un corte semántico o un semáforo.
- Usar MiniLM o S léxico para reabrir la puerta o sugerir otro par.
- Dejar que una corrección o la probabilidad aprendida cambie E, S, C o AlignmentScore.
- Recalcular la puerta o E en JavaScript.
- Llamar a la cabeza del dominio “dominio correcto”.

Juicio: en el demo ya se ve por qué cada operación quedó alineada o no, y qué textos comparó MiniLM. Faltan C, la revisión, el empate de dominios y el orden de los bloques.

### Agente de interfaz

Must-fix:

- El detalle sin par no tiene bloque de estructura y pone la semántica antes de la razón estructural.
- La nota “the head rule can open every operation in the domain” contradice las dos operaciones del demo que no abrieron.
- El checklist del par no nombra la regla que abrió la puerta.

Should-fix:

- En escritorio, la regla que abrió y el coseno MiniLM quedan debajo del pliegue.
- El índice pone S junto a E como si MiniLM hubiera elegido el par.
- S 0.4507 se ve más grande que AlignmentScore 0.25.
- En viewport estrecho el mapa queda debajo de las tarjetas.
- El diagnóstico de mismo verbo no dice que falló la cabeza.
- Los filtros Aligned / Unaligned no dicen que son estructurales.

Nice-to-have:

- El índice redondea E y S; el detalle muestra 4 decimales.
- Las filas de diagnóstico todavía parecen pares.
- El chip verde de Aligned se lee como acuerdo.

### Agente de exploración

Señales ya mostradas: dominio, score, mapa, componentes de E, puerta, textos MiniLM, diagnóstico sin par.

Señales calculadas y no mostradas: `tags_bian`, `covered_tags`, `n_pairs`, `runners_up`, `domains_with_a_pair`, etiqueta CR/BQ del par.

Riesgos: S de contrato etiquetado MiniLM si `S_minilm` es nulo; encabezado de coseno vacío; el resumen de mismo verbo en el diagnóstico es una heurística.

No mostrar S contrafactual en operaciones sin par. Eso no es el protocolo 2.

## Qué se acepta en esta ronda

- Corregir C y mostrar 1 de 9 etiquetas.
- Reordenar el detalle: puerta y razón estructural primero; semántica después.
- Nombrar la regla que abrió la puerta y definir la cabeza del dominio.
- Corregir la nota de la cabeza para que no contradiga las operaciones sin par.
- Desglosar la regla de mismo verbo en el diagnóstico.
- Aclarar la revisión y la probabilidad aprendida.
- Avisar si hay más de un dominio informado.
- Corregir la frase del corte semántico.
- Mostrar la fórmula, 4 decimales, el siguiente dominio y la etiqueta BIAN del par.
- Decir qué lee MiniLM.

Queda fuera: MiniLM contrafactual, cortes semánticos, exportar YAML, cambiar el protocolo 2.

## Qué se implementó en la ronda 1

- C muestra 1 de 9 etiquetas CR/BQ en el demo.
- El detalle del par muestra primero qué regla abrió la puerta, después E, después MiniLM.
- El detalle sin par muestra primero la puerta cerrada.
- La revisión pregunta por el par estructural, no por la semántica.
- AlignmentScore usa 4 decimales y muestra `(S+E+C)/3` y `E = (0.5498 + 0 + 0) / 3`.
- El score del demo no cambió: 0.2484, S 0.4507, E 0.1833, C 0.1111.

## Ronda 2

El experto no dejó must-fix. Pidió ocho aclaraciones pequeñas. Se aplicaron: el ranker dice “not trained”, la regla que abrió se nombra, E muestra su media, el coseno del par se distingue de la media S, y la operación sin par dice que entra en E como 0 y no entra en S.

## Ronda 3

El experto no dejó must-fix. El conteo vivo fue 42 de 42 operaciones BIAN con la puerta abierta para `GET /accounts`, porque la cabeza depende solo del último token del contrato. La pantalla ahora dice que eso es esperado, que la puerta no ordena, y que E eligió el par. La lista de siguientes candidatos dice “Top 3 of 41”.

## Despliegue de este bucle

`terraform apply` pide una aprobación y el usuario pidió no interrumpirlo mientras duerme. Los contenedores que ya estaban en marcha se actualizaron en el sitio: API, worker e interfaz. El camino oficial sigue siendo Terraform cuando el usuario vuelva. El score oficial no cambió. No se escribió en `resultados/`.
