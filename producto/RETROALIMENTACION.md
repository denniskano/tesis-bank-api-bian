# Retroalimentación de lo implementado

El pedido era armar el ciclo de vida del producto: prompts, agentes con skill, harness, despliegue local con Docker y Terraform, y después un tutorial. Eso quedó hecho y el despliegue está arriba en este equipo.

## Qué quedó implementado

El núcleo de la tesis no se reescribió. El producto lo envuelve.

- `producto/nucleo/evaluar.py` firma el contrato, puntúa con el protocolo 2 y arma el mapa de operaciones.
- `producto/api/main.py` recibe la carga, deja la evaluación en cola y guarda correcciones.
- `producto/worker/main.py` toma la cola, evalúa y guarda el resultado.
- `producto/nucleo/aprender.py` entrena un ranker chico solo cuando hay correcciones suficientes.
- La interfaz en `producto/web` permite cargar o pegar, ver el mapa y corregir.
- PostgreSQL guarda evaluaciones, correcciones y versiones de modelo. Redis es la cola.
- Terraform en `producto/terraform` construye las imágenes y levanta los cinco contenedores.
- El skill está en `.cursor/skills/producto-alineacion/SKILL.md`.
- Los prompts de los cinco agentes están en `producto/agentes/ciclo-de-vida.md`.
- El harness está en `producto/harness`.
- El tutorial está en `producto/TUTORIAL.md`.
- Los diagramas están en `producto/diagramas/producto.drawio`, con una copia en PDF.

## Qué se comprobó

- `terraform apply` dejó la API, el worker, la interfaz, PostgreSQL y Redis en marcha.
- `http://127.0.0.1:8000/health` respondió `{"ok":true}`.
- `http://127.0.0.1:8080` respondió 200, y `/api/health` también.
- `test_aprender.py`, `test_mapa.py` y `test_explicar.py` pasaron.
- `smoke.sh` evaluó `producto/ejemplos/contrato-demo.yaml`: el archivo firmó, tenía 3 operaciones y el dominio informado fue `VirtualAccount.yaml`.
- En la interfaz se pegó el mismo contrato. El mapa mostró `GET /accounts` como alineada con `Retrieve` de Virtual Account, y las otras dos operaciones como no alineadas. El resumen fue AlignmentScore 0.25, nivel Nula, S 0.4507, E 0.1833, C 0.1111.
- Se guardó una corrección `aceptar` de `Revisor de prueba`.
- El entrenamiento se negó, porque había una sola corrección. El modelo activo siguió siendo `protocolo-2`.

Ese 0.25 es el resultado del contrato de demostración en este despliegue. No es un resultado de la tesis y no entra en `resultados/`.

## Qué significa lo que muestra la pantalla

El protocolo 2 sigue siendo el score oficial del producto: `AlignmentScore = (S+E+C)/3`. S oficial es MiniLM solo sobre los pares que la puerta ya cerró. El dominio informado es el de mayor E.

El mapa es la unidad útil. Dice qué operaciones del contrato abrieron un par. El número resume ese cálculo. Ninguno de los dos es una alineación de negocio validada.

El detalle de cada operación separa la estructura y la semántica. Si hubo par, muestra las seis componentes de E, las tres reglas de la puerta, el coseno MiniLM y los dos textos comparados. Si no hubo par, dice que MiniLM no se calculó y muestra por qué la puerta quedó cerrada en el dominio informado. Aligned sigue significando un par estructural. No es un dictamen de acuerdo semántico.

La corrección del experto queda guardada. No cambia el score de la evaluación ya cerrada.

## Límites que siguen abiertos

Esta entrega es el primer envoltorio del protocolo 2. No es el rediseño con recuperador de sinónimos.

- La puerta sigue siendo léxica. `cuenta` y `account` no se acercan por significado.
- No hay un mapa visual de operaciones BIAN que nadie emparejó.
- La API admite la decisión `reemplazar`, pero la pantalla solo ofrece aceptar, rechazar o no poder decirlo.
- pgvector está en la imagen de PostgreSQL y todavía no guarda embeddings.
- El ranker aprendido no reemplaza el protocolo 2. Con pocas correcciones ni siquiera se publica.
- La primera firma de los 258 YAML de BIAN tarda del orden de un minuto y medio y usa un núcleo al máximo. Esa referencia queda en caché. El protocolo 2 sigue comparando el contrato con todos los dominios firmados.
- No hay Kubernetes ni un servicio de inferencia aparte.
- `terraform.tfvars` tiene las rutas de este equipo. En otra máquina hay que editarlas.
- El provider de Docker de Terraform no pudo armar el contexto de build en este equipo. Terraform construye las imágenes con `docker build` y después crea los contenedores.

## Qué no se tocó

No se reescribió `resultados/`, ni las planillas de los especialistas, ni el corpus. No se corrió de nuevo el barrido de la tesis. No se modificó el piloto. No se pegó YAML de Payments NZ, Baréin, Chequia, Nebras ni openFinance.
