# ms-hola

Microservicio HTTP en Python (solo librería estándar). Al recibir `/hola` llama a [ms-chao](https://github.com/marcklan1500/ms-chao-marcklan) y responde `hola -> chao`. Es el único servicio expuesto fuera del clúster, mediante una Route de OpenShift.

URL pública: https://ms-hola-marcklan-dev.apps.rm2.thpm.p1.openshiftapps.com/hola

## Endpoints

| Ruta | Respuesta |
|---|---|
| `GET /hola` | `hola -> chao` (200); `502` con el error si ms-chao no responde |
| `GET /live` | `ok` (200), usado por la liveness probe |
| otra ruta | `no encontrado` (404) |

## Variables de entorno

| Variable | Por defecto | Uso |
|---|---|---|
| `PORT` | `8000` | Puerto en el que escucha |
| `CHAO_URL` | `http://localhost:8001` | URL base de ms-chao; en el clúster `http://ms-chao:8000` (ConfigMap) |

## Probar en local

Con ms-chao corriendo en el puerto 8001:

```bash
CHAO_URL=http://localhost:8001 python3 main.py &
curl localhost:8000/hola        # hola -> chao
```

Con Docker:

```bash
docker build -t ms-hola:local .
docker run -d --network host -e CHAO_URL=http://localhost:8001 ms-hola:local
curl localhost:8000/hola
```

## Estructura

```
main.py              servicio HTTP
Dockerfile           imagen python:3.12-slim, usuario 1001
k8s/                 ConfigMap, Deployment, Service, HPA, Route
.github/workflows/   pipeline CI/CD
```

## Pipeline CI/CD

Cada `push` a `main` (o un lanzamiento manual desde Actions) ejecuta `.github/workflows/ci-cd.yml`:

1. **build**: construye la imagen y la publica en Docker Hub como `marcklan/ms-hola:<sha del commit>` y `marcklan/ms-hola:latest`.
2. **deploy**: entra en OpenShift con el token de una ServiceAccount, aplica `k8s/`, fija la imagen del commit con `oc set image` y espera a que el rollout termine (`oc rollout status`).

Secrets y variables del repo:

| Tipo | Nombre | Contenido |
|---|---|---|
| Secret | `DOCKERHUB_PAT` | Token de Docker Hub con Read & Write |
| Secret | `OPENSHIFT_SERVER` | URL de la API del clúster |
| Secret | `OPENSHIFT_TOKEN` | Token de la ServiceAccount `github-deployer` (rol `edit`) |
| Secret | `OPENSHIFT_NAMESPACE` | Proyecto de OpenShift |
| Variable | `DOCKERHUB_USERNAME` | Usuario de Docker Hub |

## Decisiones técnicas

- El Deployment apunta a `:latest` y el pipeline fija después el tag con el SHA del commit.
- El Deployment no define `replicas`: las controla el HPA (1 a 3 réplicas, CPU al 80 %).
- El host de la Route lo genera OpenShift; la Route termina TLS (`edge`).
- Si ms-chao falla, `/hola` responde 502 con el error en texto plano.

## Autor

Marco Landi ([@marcklan1500](https://github.com/marcklan1500)) — Proyecto final del curso, diciembre de 2026.
