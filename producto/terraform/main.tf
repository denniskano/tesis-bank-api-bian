locals {
  tesis = var.tesis
}

resource "docker_network" "interna" {
  name = "alineacion-bian"
}

resource "docker_volume" "pg" {
  name = "alineacion-bian-pg"
}

resource "docker_volume" "datos" {
  name = "alineacion-bian-datos"
}

resource "docker_image" "postgres" {
  name         = "pgvector/pgvector:pg16"
  keep_locally = true
}

resource "docker_image" "redis" {
  name         = "redis:7-alpine"
  keep_locally = true
}

# El provider de Docker de Terraform falla al armar el contexto en este equipo.
# La imagen se construye con el mismo Docker, y Terraform solo la referencia.
resource "terraform_data" "app_image" {
  triggers_replace = sha1(join("", [
    filesha1("${local.tesis}/producto/Dockerfile"),
    filesha1("${local.tesis}/producto/requirements.txt"),
    filesha1("${local.tesis}/producto/api/main.py"),
    filesha1("${local.tesis}/producto/worker/main.py"),
    filesha1("${local.tesis}/producto/nucleo/evaluar.py"),
    filesha1("${local.tesis}/producto/nucleo/explicar.py"),
    filesha1("${local.tesis}/producto/nucleo/aprender.py"),
    filesha1("${local.tesis}/producto/harness/test_explicar.py"),
    filesha1("${local.tesis}/producto/web/index.html"),
    filesha1("${local.tesis}/producto/web/styles.css"),
    filesha1("${local.tesis}/producto/web/nginx.conf"),
    filesha1("${local.tesis}/producto/web/app.js"),
    filesha1("${local.tesis}/producto/web/contrato-demo.yaml"),
    filesha1("${local.tesis}/producto/web/Dockerfile"),
    filesha1("${local.tesis}/producto/web/vendor/codemirror/codemirror.min.js"),
    filesha1("${local.tesis}/producto/web/vendor/js-yaml/js-yaml.min.js"),
    filesha1("${local.tesis}/producto/Dockerfile"),
    filesha1("${local.tesis}/producto/harness/test_aprender.py"),
    filesha1("${local.tesis}/producto/harness/test_mapa.py"),
  ]))
  provisioner "local-exec" {
    command = "docker build -f producto/Dockerfile -t alineacion-bian:local . && docker build -f producto/web/Dockerfile -t alineacion-bian-web:local ."
    working_dir = local.tesis
  }
}

resource "docker_container" "postgres" {
  name  = "alineacion-postgres"
  image = docker_image.postgres.image_id
  env = [
    "POSTGRES_USER=alineacion",
    "POSTGRES_PASSWORD=alineacion",
    "POSTGRES_DB=alineacion",
  ]
  networks_advanced {
    name = docker_network.interna.name
  }
  volumes {
    volume_name    = docker_volume.pg.name
    container_path = "/var/lib/postgresql/data"
  }
  volumes {
    host_path      = "${local.tesis}/producto/sql/init.sql"
    container_path = "/docker-entrypoint-initdb.d/init.sql"
    read_only      = true
  }
  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U alineacion -d alineacion"]
    interval = "5s"
    timeout  = "3s"
    retries  = 12
  }
}

resource "docker_container" "redis" {
  name  = "alineacion-redis"
  image = docker_image.redis.image_id
  networks_advanced {
    name = docker_network.interna.name
  }
  healthcheck {
    test     = ["CMD", "redis-cli", "ping"]
    interval = "5s"
    timeout  = "3s"
    retries  = 12
  }
}

resource "docker_container" "api" {
  name  = "alineacion-api"
  image = "alineacion-bian:local"
  env = [
    "DATABASE_URL=postgresql://alineacion:alineacion@${docker_container.postgres.name}:5432/alineacion",
    "REDIS_URL=redis://${docker_container.redis.name}:6379/0",
    "DATA_DIR=/data",
  ]
  networks_advanced {
    name    = docker_network.interna.name
    aliases = ["api"]
  }
  ports {
    internal = 8000
    external = 8000
    ip       = "127.0.0.1"
  }
  volumes {
    volume_name    = docker_volume.datos.name
    container_path = "/data"
  }
  command = ["sh", "-c", "until python -c 'import os,psycopg; psycopg.connect(os.environ[\"DATABASE_URL\"]).close()'; do sleep 1; done; exec uvicorn api.main:app --host 0.0.0.0 --port 8000"]
  depends_on = [docker_container.postgres, docker_container.redis, terraform_data.app_image]
  restart    = "unless-stopped"
  lifecycle {
    replace_triggered_by = [terraform_data.app_image]
  }
}

resource "docker_container" "worker" {
  name    = "alineacion-worker"
  image   = "alineacion-bian:local"
  command = ["sh", "-c", "until python -c 'import os,psycopg; psycopg.connect(os.environ[\"DATABASE_URL\"]).close()'; do sleep 1; done; exec python -m worker.main"]
  env = [
    "DATABASE_URL=postgresql://alineacion:alineacion@${docker_container.postgres.name}:5432/alineacion",
    "REDIS_URL=redis://${docker_container.redis.name}:6379/0",
    "DATA_DIR=/data",
    "HF_HOME=/models",
    "TRANSFORMERS_OFFLINE=1",
    "HF_HUB_OFFLINE=1",
  ]
  networks_advanced {
    name = docker_network.interna.name
  }
  volumes {
    volume_name    = docker_volume.datos.name
    container_path = "/data"
  }
  volumes {
    host_path      = "${local.tesis}/corpus/bian"
    container_path = "/tesis/corpus/bian"
    read_only      = true
  }
  volumes {
    host_path      = var.huggingface
    container_path = "/models"
    read_only      = true
  }
  depends_on = [docker_container.postgres, docker_container.redis, terraform_data.app_image]
  restart    = "unless-stopped"
  lifecycle {
    replace_triggered_by = [terraform_data.app_image]
  }
}

resource "docker_container" "web" {
  name  = "alineacion-web"
  image = "alineacion-bian-web:local"
  networks_advanced {
    name = docker_network.interna.name
  }
  ports {
    internal = 80
    external = 8080
    ip       = "127.0.0.1"
  }
  depends_on = [docker_container.api, terraform_data.app_image]
  restart    = "unless-stopped"
  lifecycle {
    replace_triggered_by = [terraform_data.app_image]
  }
}
