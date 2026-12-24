"""Generate the product Draw.io file. Run from the thesis root."""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent / "producto.drawio"

INK = "#1B2838"
BLUE = "#234E70"
BLUE_FILL = "#D9E6F5"
BLUE_LANE = "#F5F9FD"
PURPLE = "#4A3B5C"
PURPLE_FILL = "#E8E0F2"
PURPLE_LANE = "#FBFAFD"
GREEN = "#1F6B3A"
GREEN_FILL = "#DCEFE1"
GREEN_LANE = "#F6FCF7"
AMBER = "#8A6A12"
AMBER_FILL = "#FFF8E8"
SLATE = "#334155"
MUTED = "#6E675E"
WARN = "#8A5A2A"
WARN_FILL = "#FFF8F3"


def html(text: str) -> str:
    lines = []
    for line in text.split("\n"):
        if line.startswith("**") and line.endswith("**") and line.count("**") == 2:
            lines.append("<b>" + escape(line[2:-2]) + "</b>")
        elif line.startswith("**") and "**" in line[2:]:
            head, rest = line[2:].split("**", 1)
            lines.append("<b>" + escape(head) + "</b>" + escape(rest))
        else:
            lines.append(escape(line))
    return escape("<br>".join(lines))


class Page:
    def __init__(self, ident: str, name: str, width: int, height: int):
        self.ident = ident
        self.name = name
        self.width = width
        self.height = height
        self.cells: list[str] = []
        self.n = 2

    def _id(self) -> str:
        ident = f"c{self.n}"
        self.n += 1
        return ident

    def box(self, x, y, w, h, text, fill="#FFFFFF", stroke=SLATE, parent="1", align="left", bold=False):
        ident = self._id()
        value = html(text)
        style = (
            f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"strokeWidth=1.5;fontSize=14;fontColor={INK};align={align};verticalAlign=middle;"
            f"spacingLeft=10;spacingRight=8;spacingTop=4;spacingBottom=4;"
        )
        if bold:
            style += "fontStyle=1;"
        self.cells.append(
            f'<mxCell id="{ident}" value="{value}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return ident

    def lane(self, x, y, w, h, title, fill, stroke, lane_fill):
        ident = self._id()
        style = (
            f"swimlane;fontStyle=1;align=left;startSize=32;horizontal=1;collapsible=0;rounded=0;"
            f"whiteSpace=wrap;html=1;fontSize=16;fillColor={fill};strokeColor={stroke};"
            f"fontColor={INK};swimlaneFillColor={lane_fill};spacingLeft=10;"
        )
        self.cells.append(
            f'<mxCell id="{ident}" value="{html(title)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return ident

    def cylinder(self, x, y, w, h, text):
        ident = self._id()
        style = (
            f"shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;"
            f"fillColor={AMBER_FILL};strokeColor={AMBER};fontSize=13;fontColor={INK};strokeWidth=1.5;"
        )
        self.cells.append(
            f'<mxCell id="{ident}" value="{html(text)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return ident

    def diamond(self, x, y, w, h, text, parent="1"):
        ident = self._id()
        style = (
            f"rhombus;whiteSpace=wrap;html=1;fillColor={AMBER_FILL};strokeColor={AMBER};"
            f"fontSize=13;fontColor={INK};strokeWidth=1.5;"
        )
        self.cells.append(
            f'<mxCell id="{ident}" value="{html(text)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return ident

    def title(self, text, subtitle=""):
        ident = self._id()
        body = f"**{text}**" + (f"\n{subtitle}" if subtitle else "")
        style = (
            "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
            f"fontSize=18;fontColor={INK};fontStyle=0;"
        )
        self.cells.append(
            f'<mxCell id="{ident}" value="{html(body)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="24" y="12" width="{self.width - 48}" height="52" as="geometry"/></mxCell>'
        )
        return ident

    def edge(self, source, target, label="", color=SLATE, dashed=False, exit=None, entry=None, points=None):
        ident = self._id()
        style = (
            f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;"
            f"strokeColor={color};strokeWidth=1.6;fontSize=12;fontColor={color};"
            f"labelBackgroundColor=#FFFFFF;"
        )
        if dashed:
            style += "dashed=1;dashPattern=8 4;"
        if exit:
            style += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            style += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        value = html(label) if label else ""
        geom = '<mxGeometry relative="1" as="geometry"/>'
        if points:
            pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
            geom = f'<mxGeometry relative="1" as="geometry"><Array as="points">{pts}</Array></mxGeometry>'
        self.cells.append(
            f'<mxCell id="{ident}" value="{value}" style="{style}" edge="1" parent="1" '
            f'source="{source}" target="{target}">{geom}</mxCell>'
        )
        return ident

    def xml(self) -> str:
        body = "\n        ".join(self.cells)
        return f"""  <diagram id="{self.ident}" name="{escape(self.name)}">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="8" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {body}
      </root>
    </mxGraphModel>
  </diagram>"""


def contexto() -> Page:
    p = Page("contexto", "1. Contexto", 1280, 860)
    p.title("Contexto del producto local", "El producto envuelve el protocolo 2. No reescribe el núcleo ni escribe en resultados/.")
    user = p.box(40, 120, 220, 110, "**Experto**\nCarga o pega un contrato.\nLee el mapa.\nCorrige con su nombre.", BLUE_FILL, BLUE, align="center")
    prod = p.lane(320, 100, 620, 420, "Producto local", BLUE_FILL, BLUE, BLUE_LANE)
    ui = p.box(16, 48, 180, 90, "**Interfaz**\n127.0.0.1:8080", "#FFFFFF", BLUE, parent=prod, align="center")
    api = p.box(216, 48, 180, 90, "**API**\n127.0.0.1:8000", "#FFFFFF", BLUE, parent=prod, align="center")
    worker = p.box(416, 48, 180, 90, "**Worker**\nevalúa en cola", "#FFFFFF", BLUE, parent=prod, align="center")
    mapa = p.box(16, 168, 580, 100, "**Salida visible**\nPor archivo: dominio de mayor E, S, E, C, AlignmentScore, nivel y mapa de operaciones.\nVarios archivos no se promedian.", GREEN_FILL, GREEN, parent=prod)
    aviso = p.box(16, 288, 580, 100, "**Límite**\nEl score resume el protocolo 2.\nNo es un dictamen de negocio.\nLa probabilidad aprendida, si existe, se muestra aparte.", WARN_FILL, WARN, parent=prod)
    nucleo = p.lane(980, 100, 260, 250, "Núcleo de la tesis", PURPLE_FILL, PURPLE, PURPLE_LANE)
    p.box(16, 48, 228, 180, "**src/alignment**\nparser, matching,\nsemantic, protocol\n\n**src/corpus**\nevaluate_contract\nrun_corpus\n\n**config/**\nprotocol.yml", "#FFFFFF", PURPLE, parent=nucleo)
    bian = p.cylinder(980, 390, 260, 110, "**BIAN v14**\ncorpus/bian\nsolo lectura")
    mini = p.box(980, 680, 260, 90, "**MiniLM L12-v2**\ncaché local\nsin descarga al arrancar", "#F4F6F8", MUTED, align="center")
    fuera = p.box(40, 560, 880, 120, "**Fuera de este producto**\nNo modifica resultados/, el corpus, las planillas de especialistas ni el piloto.\nNo corre de nuevo el barrido de la tesis.\nEl contrato de demostración es producto/ejemplos/contrato-demo.yaml.", WARN_FILL, WARN)
    p.edge(user, ui, "usa", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(worker, nucleo, "llama", exit=(1, 0.5), entry=(0, 0.35))
    p.edge(nucleo, bian, "lee", exit=(0.5, 1), entry=(0.5, 0))
    p.edge(worker, mini, "lee MiniLM", exit=(1, 1), entry=(1, 0.5), points=[(1260, 250), (1260, 725)])
    p.edge(ui, api, "/api", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(api, worker, "encola", exit=(1, 0.5), entry=(0, 0.5))
    return p


def despliegue() -> Page:
    p = Page("despliegue", "2. Despliegue", 1400, 980)
    p.title("Despliegue local con Terraform y Docker", "Camino oficial: terraform apply en producto/terraform. PostgreSQL y Redis no se publican.")
    tf = p.box(40, 90, 300, 90, "**Terraform**\nproducto/terraform · init y apply", BLUE_FILL, BLUE, align="center")
    build = p.box(400, 90, 420, 90, "**docker build**\nalineacion-bian:local y alineacion-bian-web:local", BLUE_FILL, BLUE, align="center")
    host = p.box(880, 90, 460, 90, "**Puertos del equipo, solo 127.0.0.1**\nInterfaz 8080 · API 8000", GREEN_FILL, GREEN, align="center")
    net = p.lane(40, 220, 1320, 500, "Red Docker alineacion-bian", BLUE_FILL, BLUE, BLUE_LANE)
    web = p.box(24, 56, 300, 130, "**alineacion-web**\nnginx\n8080 → 80\n/api → alineacion-api:8000", "#FFFFFF", BLUE, parent=net, align="center")
    api = p.box(360, 56, 300, 130, "**alineacion-api**\nFastAPI en 8000\nalias de red: api", "#FFFFFF", BLUE, parent=net, align="center")
    worker = p.box(696, 56, 300, 130, "**alineacion-worker**\npython -m worker.main\nsin puerto publicado", "#FFFFFF", BLUE, parent=net, align="center")
    pg = p.box(192, 240, 320, 120, "**alineacion-postgres**\npgvector/pgvector:pg16\nsin puerto publicado", "#FFFFFF", AMBER, parent=net, align="center")
    redis = p.box(560, 240, 320, 120, "**alineacion-redis**\nredis:7-alpine\ncola evaluaciones\nsin puerto publicado", "#FFFFFF", AMBER, parent=net, align="center")
    p.box(24, 390, 1272, 84, "API y worker usan PostgreSQL. El worker también lee Redis. Un cambio de código reconstruye las imágenes y recrea API, worker e interfaz.\nMiniLM no se descarga: HF_HUB_OFFLINE=1 y TRANSFORMERS_OFFLINE=1.", "#FFFFFF", SLATE, parent=net)
    mounts = p.lane(40, 750, 1320, 190, "Volúmenes y montajes", AMBER_FILL, AMBER, "#FFFCF5")
    p.box(16, 48, 300, 120, "**alineacion-bian-pg**\ndatos de PostgreSQL\ninit.sql solo si el volumen está vacío", "#FFFFFF", AMBER, parent=mounts, align="center")
    p.box(340, 48, 300, 120, "**alineacion-bian-datos**\n/data/uploads\nla API escribe, el worker lee", "#FFFFFF", AMBER, parent=mounts, align="center")
    p.box(664, 48, 300, 120, "**corpus/bian**\nsolo lectura en el worker\n/tesis/corpus/bian", "#FFFFFF", AMBER, parent=mounts, align="center")
    p.box(988, 48, 308, 120, "**caché Hugging Face**\nsolo lectura en el worker\n/models", "#FFFFFF", AMBER, parent=mounts, align="center")
    p.edge(tf, build, "construye", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(build, net, "crea contenedores", exit=(0.5, 1), entry=(0.35, 0))
    p.edge(web, api, "/api", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(api, worker, "misma imagen", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(api, pg, "SQL", exit=(0.35, 1), entry=(0.5, 0))
    p.edge(api, redis, "rpush", exit=(0.7, 1), entry=(0.35, 0))
    p.edge(worker, redis, "blpop", exit=(0.5, 1), entry=(0.75, 0))
    p.edge(host, web, "abre", exit=(0.2, 1), entry=(0.5, 0), points=[(972, 200), (214, 200)])
    return p


def componentes() -> Page:
    p = Page("componentes", "3. Componentes", 1400, 980)
    p.title("Componentes del producto", "La evaluación no corre en la petición HTTP. El worker llama al núcleo de la tesis.")
    ui = p.lane(40, 90, 420, 250, "producto/web", BLUE_FILL, BLUE, BLUE_LANE)
    p.box(16, 48, 388, 180, "**index.html · app.js**\nCarga YAML o JSON, o pega un contrato.\nConsulta la evaluación cada 1,5 s.\nMuestra dominio, score, nivel y mapa.\nAceptar, rechazar o no puedo decirlo.\n\n**nginx.conf**\nSirve la pantalla y pasa /api/ a la API.", "#FFFFFF", BLUE, parent=ui)
    api = p.lane(500, 90, 420, 250, "producto/api/main.py", BLUE_FILL, BLUE, BLUE_LANE)
    p.box(16, 48, 388, 180, "**/health /models /evaluations**\nPOST /evaluations guarda archivos y encola.\nPOST correcciones solo si está lista.\nPOST /training publica un ranker o se niega.\nFija la versión activa al crear la evaluación.", "#FFFFFF", BLUE, parent=api)
    worker = p.lane(960, 90, 400, 250, "producto/worker/main.py", BLUE_FILL, BLUE, BLUE_LANE)
    p.box(16, 48, 368, 180, "**BLPOP evaluaciones**\nMarca corriendo.\nLlama a evaluar.\nSi el modelo es ranker, agrega la probabilidad.\nGuarda lista o error.\nEl avance no borra un resultado ya guardado.", "#FFFFFF", BLUE, parent=worker)
    nucleo = p.lane(40, 380, 600, 280, "producto/nucleo", PURPLE_FILL, PURPLE, PURPLE_LANE)
    p.box(16, 48, 280, 210, "**evaluar.py**\nCarga la referencia BIAN una vez.\nFirma con el parser de la tesis.\nPuntúa con evaluate_file.\nArma el mapa: alineada si el par está en el dominio informado.", "#FFFFFF", PURPLE, parent=nucleo)
    p.box(308, 48, 276, 210, "**aprender.py**\nRasgos: s_minilm, e_pair, s_lexical.\nRegresión logística en NumPy.\nExige 4 correcciones y las dos clases.\nLa probabilidad no reemplaza el AlignmentScore.", "#FFFFFF", PURPLE, parent=nucleo)
    tesis = p.lane(760, 380, 600, 280, "Núcleo de la tesis, sin reescritura", PURPLE_FILL, PURPLE, PURPLE_LANE)
    p.box(16, 48, 568, 210, "**src/corpus/evaluate_contract.py** y **run_corpus.py**\n**src/alignment**: parser, matching, semantic, protocol\n**config/protocol.yml** y **config/process.yml**\n\nPuerta, húngaro, S de MiniLM solo en pares cerrados.\nAlignmentScore = (S+E+C)/3. Dominio informado: mayor E.", "#FFFFFF", PURPLE, parent=tesis)
    datos = p.lane(40, 710, 1320, 230, "Persistencia y archivos compartidos", AMBER_FILL, AMBER, "#FFFCF5")
    p.box(16, 48, 300, 160, "**PostgreSQL**\nmodel_versions\nevaluations\nevaluation_files\ncorrections\ntraining_runs", "#FFFFFF", AMBER, parent=datos)
    p.box(336, 48, 300, 160, "**Redis**\nlista evaluaciones\nla API empuja\nel worker saca", "#FFFFFF", AMBER, parent=datos)
    p.box(656, 48, 300, 160, "**Volumen /data**\nuploads/{id}/archivo\nla API escribe\nel worker lee", "#FFFFFF", AMBER, parent=datos)
    p.box(976, 48, 320, 160, "**producto/comun/db.py**\nconexión por DATABASE_URL\nfilas como diccionario", "#FFFFFF", AMBER, parent=datos)
    p.box(40, 668, 1320, 28, "La API y el worker leen y escriben PostgreSQL, Redis y el volumen /data. comun/db.py abre la conexión.", "#FFFFFF", AMBER, align="center")
    p.edge(ui, api, "HTTP", exit=(1, 0.45), entry=(0, 0.45))
    p.edge(api, worker, "cola", exit=(1, 0.45), entry=(0, 0.45))
    p.edge(worker, nucleo, "evalúa", exit=(0.2, 1), entry=(0.85, 0), points=[(1040, 360), (584, 360)])
    p.edge(nucleo, tesis, "usa", exit=(1, 0.85), entry=(0, 0.85))
    return p


def evaluacion() -> Page:
    p = Page("evaluacion", "4. Evaluación", 1280, 1180)
    p.title("Flujo de una evaluación", "La interfaz espera. El worker firma, puntúa y arma el mapa.")
    a = p.box(400, 80, 480, 70, "**1. El experto carga o pega**\nYAML, YML o JSON. Varios archivos no se promedian.", BLUE_FILL, BLUE, align="center")
    b = p.box(400, 180, 480, 70, "**2. La API guarda y encola**\n/data/uploads/{id}. Estado pendiente. Modelo activo fijado.", BLUE_FILL, BLUE, align="center")
    c = p.box(400, 280, 480, 70, "**3. El worker toma la cola**\nEstado corriendo. Carga la referencia BIAN la primera vez.", BLUE_FILL, BLUE, align="center")
    d = p.diamond(470, 380, 340, 110, "¿El archivo firma?")
    e = p.box(40, 400, 340, 90, "**No firmó**\nMapa vacío.\nLa nota dice la causa.\nEse archivo no se puntúa.", WARN_FILL, WARN, align="center")
    f = p.box(400, 530, 480, 80, "**4. Protocolo 2 contra BIAN firmado**\nPuerta, húngaro, E, MiniLM en pares cerrados, C.", PURPLE_FILL, PURPLE, align="center")
    g = p.box(400, 640, 480, 80, "**5. Dominio informado**\nMayor E. Empate: AlignmentScore, n_pairs, nombre BIAN.", PURPLE_FILL, PURPLE, align="center")
    h = p.box(400, 750, 480, 90, "**6. Mapa de operaciones**\nAlineada si el par está en el dominio informado.\nSi no, no alineada, con la razón.", GREEN_FILL, GREEN, align="center")
    i = p.diamond(470, 870, 340, 110, "¿El modelo fijado es ranker?")
    j = p.box(40, 880, 340, 90, "**Sí**\nAgrega probabilidad aprendida.\nNo cambia el AlignmentScore.", AMBER_FILL, AMBER, align="center")
    k = p.box(400, 1020, 480, 80, "**7. Estado lista**\nLa interfaz muestra el mapa y el resumen.\nEl score no es un dictamen de negocio.", GREEN_FILL, GREEN, align="center")
    err = p.box(920, 280, 300, 90, "**Error**\nSi falla la evaluación,\nel estado queda error\ny se guarda la causa.", WARN_FILL, WARN, align="center")
    p.edge(a, b)
    p.edge(b, c)
    p.edge(c, d)
    p.edge(d, e, "no")
    p.edge(d, f, "sí")
    p.edge(f, g)
    p.edge(g, h)
    p.edge(h, i)
    p.edge(i, j, "sí")
    p.edge(i, k, "no")
    p.edge(j, k)
    p.edge(e, k)
    p.edge(c, err, "falla")
    return p


def correccion() -> Page:
    p = Page("correccion", "5. Corrección y entrenamiento", 1360, 980)
    p.title("Corrección del experto y entrenamiento", "Guardar una corrección no reentrena. El ranker no reemplaza el protocolo 2.")
    left = p.lane(40, 90, 620, 820, "Guardar una corrección", BLUE_FILL, BLUE, BLUE_LANE)
    a = p.box(20, 52, 580, 80, "**Evaluación lista**\nSi todavía corre, la API responde 409.", "#FFFFFF", BLUE, parent=left, align="center")
    b = p.box(20, 160, 580, 80, "**El experto elige**\naceptar, rechazar o no_puedo_decirlo.\nHace falta el nombre del revisor.", "#FFFFFF", BLUE, parent=left, align="center")
    c = p.box(20, 268, 580, 100, "**Se guarda**\nevaluación, archivo, método, ruta, decisión,\nrevisor, operación BIAN y versión del modelo.", "#FFFFFF", BLUE, parent=left, align="center")
    d = p.box(20, 396, 580, 90, "**Rasgos del par**\nSi había sugerencia: s_minilm, e_pair, s_lexical.\nSi no había par, features queda vacío.", "#FFFFFF", BLUE, parent=left, align="center")
    e = p.box(20, 514, 580, 90, "**La evaluación cerrada no cambia**\nEl mapa y el AlignmentScore siguen iguales.", GREEN_FILL, GREEN, parent=left, align="center")
    f = p.box(20, 632, 580, 150, "**La pantalla no ofrece reemplazar**\nLa API admite la decisión reemplazar.\nLa interfaz solo muestra aceptar, rechazar\ny no puedo decirlo.", WARN_FILL, WARN, parent=left)
    right = p.lane(700, 90, 620, 820, "Entrenar", PURPLE_FILL, PURPLE, PURPLE_LANE)
    g = p.box(20, 52, 580, 80, "**POST /training**\nLee correcciones aceptar y rechazar.", "#FFFFFF", PURPLE, parent=right, align="center")
    h = p.diamond(140, 150, 340, 110, "¿Hay 4 útiles\ny las dos clases?", parent=right)
    i = p.box(20, 290, 280, 150, "**No**\ntraining_runs omitido.\nLa pantalla dice la causa.\nSigue activo protocolo-2.", WARN_FILL, WARN, parent=right, align="center")
    j = p.box(320, 290, 280, 150, "**Sí**\nPublica ranker-…\ny lo marca activo.\nLa versión anterior no se borra.", GREEN_FILL, GREEN, parent=right, align="center")
    k = p.box(20, 470, 580, 300, "**Evaluaciones viejas**\nSiguen apuntando a la versión con la que corrieron.\nNo se recalculan.\n\nUna evaluación nueva usa el ranker activo\ny muestra la probabilidad aparte.\nEsa probabilidad no reemplaza el AlignmentScore.", "#FFFFFF", PURPLE, parent=right)
    p.edge(a, b, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(b, c, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(c, d, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(d, e, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(g, h, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(h, i, "no", exit=(0, 0.5), entry=(0.5, 0))
    p.edge(h, j, "sí", exit=(1, 0.5), entry=(0.5, 0))
    p.edge(j, k, exit=(0.5, 1), entry=(0.75, 0))
    return p


def datos() -> Page:
    p = Page("datos", "6. Modelo de datos", 1400, 900)
    p.title("Modelo de datos en PostgreSQL", "producto/sql/init.sql. pgvector está en la imagen y todavía no guarda embeddings.")
    mv = p.box(40, 110, 300, 230, "**model_versions**\nid\ncreated_at\nkind: protocolo | ranker\nweights JSONB\nnote\nactive\n\nSiembra: protocolo-2 activo", AMBER_FILL, AMBER)
    ev = p.box(500, 110, 340, 250, "**evaluations**\nid\ncreated_at\nstatus\nprogress\nmodel_version\nerror\nresult JSONB\n\nEstados: pendiente, corriendo,\nlista, error", AMBER_FILL, AMBER)
    ef = p.box(1000, 110, 340, 190, "**evaluation_files**\nevaluation_id\nfilename\npath\n\nUn archivo por nombre\ndentro de la evaluación", AMBER_FILL, AMBER)
    co = p.box(500, 470, 340, 250, "**corrections**\nid\nevaluation_id\nfilename, method, path\ndecision\nbian_operation_id\nreviewer, comment\nmodel_version\nfeatures JSONB", AMBER_FILL, AMBER)
    tr = p.box(40, 470, 300, 200, "**training_runs**\nid\ncreated_at\nmodel_version\nstatus: lista | omitido\ndetail", AMBER_FILL, AMBER)
    files = p.cylinder(1000, 470, 340, 140, "**Volumen /data**\nuploads/{evaluación}/\nno vive en PostgreSQL")
    p.box(40, 760, 1300, 90, "Una evaluación guarda la versión del modelo con la que nació.\nUna corrección copia esa versión.\nUn entrenamiento nuevo no reescribe evaluaciones ni correcciones anteriores.", "#FFFFFF", SLATE)
    p.edge(ev, mv, "model_version", exit=(0, 0.35), entry=(1, 0.35))
    p.edge(ef, ev, "evaluation_id", exit=(0, 0.5), entry=(1, 0.5))
    p.edge(co, ev, "evaluation_id", exit=(0.5, 0), entry=(0.5, 1))
    p.edge(tr, mv, "si entrenó", exit=(0.5, 0), entry=(0.5, 1))
    p.edge(ef, files, "path", exit=(0.5, 1), entry=(0.5, 0))
    return p


def estados() -> Page:
    p = Page("estados", "7. Estados", 1280, 760)
    p.title("Estados de una evaluación", "La corrección solo se acepta cuando el estado es lista.")
    pend = p.box(60, 140, 240, 100, "**pendiente**\nen cola", BLUE_FILL, BLUE, align="center")
    run = p.box(400, 140, 260, 100, "**corriendo**\ncarga BIAN o archivo n/n", BLUE_FILL, BLUE, align="center")
    ok = p.box(760, 80, 230, 100, "**lista**\nmapa y resumen", GREEN_FILL, GREEN, align="center")
    bad = p.box(1020, 140, 220, 100, "**error**\nse guarda la causa", WARN_FILL, WARN, align="center")
    corr = p.box(760, 420, 420, 120, "**Corrección permitida**\nsolo desde lista.\nNo cambia el resultado guardado.", GREEN_FILL, GREEN, align="center")
    p.box(60, 420, 300, 120, "**training_runs: lista**\nse publicó un ranker", GREEN_FILL, GREEN, align="center")
    p.box(400, 420, 320, 120, "**training_runs: omitido**\nfaltan correcciones o una clase", WARN_FILL, WARN, align="center")
    p.box(60, 580, 1140, 90, "El entrenamiento no es un estado de la evaluación. Una evaluación cerrada conserva la versión del modelo con la que corrió.", "#FFFFFF", SLATE)
    p.edge(pend, run, "el worker la toma", exit=(1, 0.5), entry=(0, 0.5))
    p.edge(run, ok, "termina", exit=(1, 0.3), entry=(0, 0.5))
    p.edge(run, bad, "falla", exit=(1, 0.7), entry=(0, 0.5), points=[(700, 210), (700, 190), (1000, 190)])
    p.edge(ok, corr, "el experto corrige", exit=(0.5, 1), entry=(0.3, 0))
    return p


def ciclo() -> Page:
    p = Page("ciclo", "8. Ciclo de vida", 1400, 980)
    p.title("Ciclo de vida, agentes y verificación", "Cada agente lee el skill antes de tocar el producto.")
    p.box(40, 80, 640, 80, "**Skill**\n.cursor/skills/producto-alineacion/SKILL.md", BLUE_FILL, BLUE, align="center")
    p.box(720, 80, 640, 80, "**Prompts**\nproducto/agentes/ciclo-de-vida.md", BLUE_FILL, BLUE, align="center")
    agents = [
        (40, "Núcleo", "Envuelve el protocolo 2.\nDevuelve el mapa.\nNo escribe resultados/."),
        (310, "Interfaz", "Carga, mapa y corrección.\nEl score no es dictamen."),
        (580, "Retroalimentación", "Guarda la corrección.\nEntrena solo con ambas clases."),
        (850, "Despliegue", "Terraform y Docker.\nComprueba 8080 y /health."),
        (1120, "Verificación", "Harness, smoke\ny contrato de demostración."),
    ]
    ids = []
    for x, name, text in agents:
        ids.append(p.box(x, 210, 240, 150, f"**{name}**\n{text}", "#FFFFFF", BLUE, align="center"))
    h1 = p.box(40, 430, 400, 150, "**test_aprender.py**\nUna sola clase no entrena.\nAceptar y rechazar se separan.\nLa nota dice que no reemplaza el score.", GREEN_FILL, GREEN)
    h2 = p.box(500, 430, 400, 150, "**test_mapa.py**\nLa operación con par queda alineada.\nLa operación sin par queda no alineada.", GREEN_FILL, GREEN)
    h3 = p.box(960, 430, 400, 150, "**smoke.sh**\nSalud, interfaz y contrato-demo.yaml.\nExige que firme y que haya operaciones.", GREEN_FILL, GREEN)
    p.box(40, 640, 1320, 160, "**Comprobación de uso**\nAbrir http://127.0.0.1:8080, evaluar producto/ejemplos/contrato-demo.yaml, esperar el mapa y guardar una corrección.\nNo usar YAML de Payments NZ, Baréin, Chequia, Nebras ni openFinance.\nTutorial: producto/TUTORIAL.md.", AMBER_FILL, AMBER)
    p.edge(ids[4], h3, "corre", exit=(0.5, 1), entry=(0.7, 0))
    return p


def main() -> None:
    pages = [contexto(), despliegue(), componentes(), evaluacion(), correccion(), datos(), estados(), ciclo()]
    xml = (
        '<mxfile host="app.diagrams.net" agent="Cursor" version="32.8.0">\n'
        + "\n".join(page.xml() for page in pages)
        + "\n</mxfile>\n"
    )
    OUT.write_text(xml, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
