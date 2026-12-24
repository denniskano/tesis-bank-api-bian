# Tutorial: desplegar y usar la alineación local

Este producto envuelve el protocolo 2 de la tesis. Carga un contrato OpenAPI, lo compara con BIAN v14 y muestra el mapa de operaciones. El `AlignmentScore` es un resumen del protocolo. No es un dictamen de negocio.

El camino oficial de despliegue es Terraform sobre Docker. No uses `docker compose up` como camino oficial.

## Diagramas

Los diagramas del producto están en `producto/diagramas/producto.drawio`. El mismo contenido, para leerlo sin Draw.io, está en `producto/diagramas/producto.pdf`.

1. Contexto
2. Despliegue
3. Componentes
4. Evaluación
5. Corrección y entrenamiento
6. Modelo de datos
7. Estados
8. Ciclo de vida

## Qué queda en marcha

| Pieza | Dónde |
|---|---|
| Interfaz | http://127.0.0.1:8080 |
| API | http://127.0.0.1:8000 |
| Salud | http://127.0.0.1:8000/health |
| PostgreSQL y Redis | red interna de Docker, sin puerto publicado |

La interfaz habla con la API por `/api/`.

## Requisitos

- Docker en marcha
- Terraform 1.5 o superior
- El repositorio de la tesis, con `corpus/bian` ya descargado
- La caché de Hugging Face con `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

En este equipo la caché está en `~/.cache/huggingface`. El worker la monta en solo lectura y arranca sin red. Si MiniLM no está en esa caché, la primera evaluación falla.

## 1. Ajustar las rutas

Edita `producto/terraform/terraform.tfvars`:

```hcl
tesis       = "/ruta/absoluta/a/tesis-bank-api-bian"
huggingface = "/ruta/absoluta/a/.cache/huggingface"
```

Las dos rutas tienen que ser absolutas. En otra máquina no dejes las rutas de este equipo.

## 2. Desplegar

Desde la raíz de la tesis:

```sh
cd producto/terraform
terraform init
terraform apply -input=false -auto-approve
```

`terraform apply` construye `alineacion-bian:local` y `alineacion-bian-web:local`, y levanta PostgreSQL, Redis, la API, el worker y la interfaz.

Comprueba:

```sh
curl -fsS http://127.0.0.1:8000/health
curl -fsS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/
```

La salud debe responder `{"ok":true}` y la interfaz, `200`.

Si cambias código de la API, del worker o de la interfaz, vuelve a correr `terraform apply`. Terraform reconstruye las imágenes y recrea esos contenedores.

## 3. Usar la interfaz

1. Abre http://127.0.0.1:8080
2. Carga uno o varios YAML o JSON, pega un contrato en el editor, o usa **File → Load Example** o el botón **Example**. El ancho del editor se arrastra con la barra entre el editor y el índice.
3. Pulsa **Evaluate**.
4. Espera. Al arrancar, el worker firma la referencia BIAN y carga MiniLM. Esa preparación se guarda en el volumen de datos. Las evaluaciones siguientes reutilizan esa referencia. El score del protocolo 2 no cambia.
5. Lee, por archivo, el dominio informado, el `AlignmentScore` y el nivel. El índice del centro lista las operaciones. El detalle muestra el par BIAN de la operación elegida, las seis componentes de E, las tres reglas de la puerta y, si hubo par, el coseno MiniLM con los dos textos que se compararon. Si no hubo par, la semántica dice que no se calculó. La interfaz está en inglés.

El contrato de demostración es `producto/ejemplos/contrato-demo.yaml`. Es un OpenAPI original. No pegues YAML de Payments NZ, Baréin, Chequia, Nebras ni openFinance.

En el mapa:

- **Aligned**: la puerta del protocolo 2 cerró un par con una operación del dominio informado. El detalle muestra por qué abrió la puerta y el valor de MiniLM sobre ese par.
- **Unaligned**: ninguna operación de ese dominio quedó asignada. El detalle distingue si la puerta no abrió, si otro contrato se quedó con el candidato, o si E fue 0. MiniLM no corre sobre una operación sin par.
- **Corrected**: un revisor ya guardó una decisión sobre esa operación. El score de la evaluación no cambia. El resultado estructural sigue visible.

Varios archivos no se promedian. Cada contrato tiene su propio mapa.

## 4. Corregir

1. Escribe el nombre del revisor.
2. En cada operación, pulsa **Accept**, **Reject** o **Cannot say**.

La corrección se guarda con la evaluación, la operación, la decisión, el revisor y la versión del modelo. No reentrena en el momento.

## 5. Entrenar

Pulsa **Train from corrections**.

El entrenamiento usa solo `aceptar` y `rechazar`. Hacen falta al menos cuatro correcciones y las dos clases. Si no, la pantalla dice que no entrena y el modelo activo sigue siendo `protocolo-2`.

Si entrena, publica una versión `ranker-...` y la marca activa. Las evaluaciones ya cerradas no se recalculan. En una evaluación nueva, la probabilidad aprendida aparece junto a la sugerencia y no reemplaza el `AlignmentScore`.

## 6. Probar

Desde la raíz de la tesis, con el despliegue arriba:

```sh
python3 producto/harness/test_aprender.py
python3 producto/harness/test_mapa.py
sh producto/harness/smoke.sh
```

Las dos primeras pruebas no necesitan Docker. `test_aprender.py` necesita NumPy. `test_mapa.py` importa el núcleo y necesita las mismas dependencias del evaluador. Si el Python del equipo no las tiene, córrelas dentro del contenedor de la API:

```sh
docker exec alineacion-api python /app/producto/harness/test_aprender.py
docker exec alineacion-api python /app/producto/harness/test_mapa.py
docker exec alineacion-api python /app/producto/harness/test_explicar.py
```

No modifiques el repositorio del piloto.

`smoke.sh` llama a la salud, abre la interfaz, evalúa `producto/ejemplos/contrato-demo.yaml` y exige que el archivo firme y tenga operaciones.

## 7. Apagar o borrar

Para detener sin borrar datos:

```sh
docker stop alineacion-web alineacion-api alineacion-worker alineacion-redis alineacion-postgres
```

Para volver a levantar lo mismo:

```sh
cd producto/terraform
terraform apply -input=false -auto-approve
```

Para borrar contenedores, red y volúmenes:

```sh
cd producto/terraform
terraform destroy -input=false -auto-approve
```

`destroy` borra las evaluaciones y las correcciones guardadas en el volumen de PostgreSQL.

## Qué no hace este despliegue

- No reescribe `resultados/` ni el corpus de la tesis.
- No descarga MiniLM al arrancar.
- No publica PostgreSQL ni Redis en el equipo.
- No sustituye el protocolo 2 por el ranker aprendido.
