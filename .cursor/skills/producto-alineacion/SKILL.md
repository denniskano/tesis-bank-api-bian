---
name: producto-alineacion
description: Desarrolla y despliega el producto local de alineación OpenAPI contra BIAN. Úsalo al cambiar la API, el worker, la interfaz, las correcciones, el entrenamiento o Terraform.
---

# Producto de alineación

El núcleo de la tesis no se reescribe. El producto lo envuelve.

## Invariantes

- El score oficial sigue siendo el protocolo 2: `AlignmentScore = (S+E+C)/3`, S oficial es MiniLM solo sobre pares que la puerta ya cerró, y el dominio informado es el de mayor E.
- Un número no se presenta como alineación de negocio validada. La pantalla muestra el mapa de operaciones: alineada, no alineada o corregida.
- Varios contratos no se promedian.
- Una corrección del experto se guarda con revisor, decisión y versión del modelo. No reentrena en el momento.
- El entrenamiento publica una versión nueva. Las evaluaciones viejas siguen apuntando a la versión con la que corrieron.
- No se pegan YAML de Payments NZ, Baréin, Chequia, Nebras ni openFinance en la interfaz de demostración ni en el tutorial.
- No se modifican `resultados/`, el piloto ni el corpus BIAN.
- El despliegue local se hace con Terraform sobre Docker. Terraform construye las imágenes con `docker build` porque el provider de Docker no arma el contexto en este equipo. No se sustituye por un `docker compose up` manual como camino oficial.

## Dónde está cada pieza

- Núcleo: `src/alignment`, `src/corpus`, `config/`
- Producto: `producto/`
- Infraestructura: `producto/terraform`
- Tutorial: `producto/TUTORIAL.md`
- Retroalimentación: `producto/RETROALIMENTACION.md`
- Prompts: `producto/agentes/ciclo-de-vida.md`
- Diagramas: `producto/diagramas/producto.drawio`

## Orden de un cambio

1. Si el cambio toca el score, conservar el protocolo 2 y mostrar el resultado aprendido aparte.
2. Si el cambio toca la interfaz, la operación del contrato es la unidad visible.
3. Si el cambio toca el despliegue, `terraform apply` desde `producto/terraform` y comprobar `http://127.0.0.1:8080`.
4. No registrar el texto del contrato en logs.
