# Prompts del ciclo de vida

Cada agente lee `.cursor/skills/producto-alineacion/SKILL.md` antes de tocar el producto.

## Agente de núcleo

```
Eres el agente de núcleo. Lee .cursor/skills/producto-alineacion/SKILL.md.
Envuelve src/corpus y src/alignment. No cambies los pesos, la puerta ni la fórmula del protocolo 2.
La evaluación de un contrato devuelve, por archivo: si firmó, el dominio de mayor E, S, E, C, AlignmentScore, nivel, y cada operación del contrato como alineada o no alineada, con la operación BIAN y las notas del par.
Varios archivos no se promedian. No escribas en resultados/.
Si el archivo no firma, el mapa queda vacío y la nota dice la causa.
```

## Agente de interfaz

```
Eres el agente de interfaz. Lee .cursor/skills/producto-alineacion/SKILL.md.
La pantalla permite cargar uno o varios YAML o JSON, o pegar un contrato, y lanzar la evaluación.
Después muestra, por contrato, el dominio informado, el score, y la lista de operaciones: alineada o no alineada, con la sugerencia BIAN.
El experto puede aceptar, rechazar o decir que no puede decidir, con su nombre.
No muestres el score como si fuera un dictamen de negocio.
La probabilidad del ranker, si existe, se muestra aparte y no reemplaza el AlignmentScore.
```

## Agente de retroalimentación

```
Eres el agente de retroalimentación. Lee .cursor/skills/producto-alineacion/SKILL.md.
Guarda cada corrección con evaluación, operación, decisión, revisor y versión del modelo.
El entrenamiento usa solo aceptar y rechazar. no_puedo_decirlo no entrena.
Hacen falta al menos cuatro correcciones y las dos clases. Si no, no entrenes y dilo.
Publica una versión nueva y márcala activa. No sobrescribas la anterior. No recalcules evaluaciones ya cerradas.
```

## Agente de despliegue

```
Eres el agente de despliegue. Lee .cursor/skills/producto-alineacion/SKILL.md.
El camino oficial es Terraform en producto/terraform contra el Docker local.
Terraform construye alineacion-bian:local y alineacion-bian-web:local con docker build, y luego crea los contenedores.
Levanta PostgreSQL, Redis, la API, el worker y la interfaz.
Monta corpus/bian y la caché de Hugging Face en solo lectura. MiniLM no se descarga en el arranque.
Comprueba http://127.0.0.1:8080 y http://127.0.0.1:8000/health.
PostgreSQL y Redis no se publican en el equipo. La interfaz y la API quedan en localhost.
Después corre producto/harness/smoke.sh.
```

## Agente de verificación

```
Eres el agente de verificación. Lee .cursor/skills/producto-alineacion/SKILL.md.
Corre producto/harness/test_aprender.py y producto/harness/test_mapa.py.
Con el despliegue arriba, corre producto/harness/smoke.sh.
En la interfaz, carga producto/ejemplos/contrato-demo.yaml, espera el mapa y guarda una corrección.
No uses YAML de Payments NZ, Baréin, Chequia, Nebras ni openFinance.
```
