# Corpus de la tesis

Bajado el 2 de diciembre de 2026 desde la lista de `fuentes/apis-bancarias-publicas.md`. Son los contratos que se descargan sin cuenta. El score de un contrato nuevo no se guarda en esta carpeta: va a `resultados/evaluacion/`.

`bian/` guarda solo la referencia de la tesis: 258 YAML de BIAN v14 en `release14.0.0/semantic-apis/oas3 /yamls`, commit `b58bf4c`, Apache-2.0. El pin está en `bian-pin.json`.

Open Finance Brasil no se volvió a bajar. `open-finance-brasil/` es la copia de los 38 YAML del piloto, los mismos de I1 a I6.

Cada carpeta es una fuente. `manifiesto.json` guarda la versión, la URL, el SHA-256 y lo que falló. Para repetir la descarga:

```bash
python3 src/corpus/download.py
```

## Qué quedó fijo

| Carpeta | Versión |
|---------|---------|
| `reino-unido` | tag `v4.0.1`, no `master` |
| `berlin-group-xs2a` | 1.3.16 del 27 nov 2025, más la carpeta extendida fechada |
| `berlin-group-openfinance` | AIS, pagos y confirmación de fondos 2.4.1; un archivo por servicio |
| `francia-stet` | 1.6.3.2, OpenAPI 3 y Swagger 2 |
| `polonia-polishapi` | contrato 3.0 y el diff 3.0.1 |
| `chequia-cobs` | 9.0.0 |
| `australia-cdr` | tag `v1.36.0`, solo banca |
| `nueva-zelanda` | 3.0.3 de cuentas y de pagos |
| `barein` | 1.0.0, YAML resuelto |
| `emiratos-nebras` | línea v2.1 hasta errata3, en carpetas separadas |

India, VÚB, K&H y los cajeros de la CNBV están en el mismo árbol con rol de inventario. No son el estándar de cuentas de un país.

## Qué no entra

FDX y CBI Globe piden cuenta. Los PDF no entran al parser. De Australia no se copian energía ni telecomunicaciones. No se copió el historial de Berlin Group ni el release candidate v2.2 de Nebras.

Payments NZ, Baréin, Chequia, Nebras y openFinance están publicados en internet. Eso alcanza para consultarlos y calcular el score. No autoriza pegar el YAML en la tesis ni volver a publicarlo. Payments NZ no cierra la licencia en su README. El YAML de Baréin dice `TBC-licence`. Chequia no la declara. Nebras es un repositorio comunitario, no el de CBUAE. openFinance se bajó, sin cuenta, de carpetas `licenceRestricted`.

El cálculo está en `src/alignment/`. Los comandos están en `src/corpus/`. La hoja M1 se arma con `src/etiquetado/build_sample.py`. `config/process.yml` dice qué archivos entran y en qué orden se informa el dominio. Los pesos, las puertas y los cortes están en `config/protocol.yml`.

## Evaluar un contrato

Desde la raíz de la tesis, con un Python que tenga PyYAML y, para S MiniLM, `sentence-transformers`. Uno o más YAML o JSON. Cada archivo se firma y se puntúa con el protocolo 2 contra la referencia pinneada. El resultado informa el Service Domain de mayor E y su AlignmentScore. S MiniLM no abre pares. Varios archivos no se promedian. No hay F1 ni kappa.

```bash
python src/corpus/evaluate_contract.py contract.yaml
python src/corpus/evaluate_contract.py accounts.yaml payments.yaml
python src/corpus/evaluate_contract.py contract.yaml --domain SavingsAccount.yaml
```

Si el archivo es Swagger 2, el parser no lo firma y el informe lo dice. Los 16 YAML de BIAN sin operaciones no entran al recorrido.
