# Docker — Practical Revision Notes

A practical reference for Docker fundamentals, image building, container management, networking, volumes, Compose, security and troubleshooting.

## 1. Docker Architecture

Docker packages applications and their dependencies into images and runs them as containers.

### Important components

- **Docker Client:** CLI used to interact with Docker.
- **Docker Daemon (dockerd):** Manages images, containers, networks and volumes.
- **Docker Engine:** Core platform responsible for building and running containers.
- **Docker Registry:** Stores and distributes images (Docker Hub, AWS ECR).
- **Docker Image:** Read-only template used to create containers.
- **Docker Container:** Runtime instance of an image.

### Image vs Container

| Image | Container |
|---|---|
| Read-only template | Runtime instance |
| Contains application and dependencies | Executes the application |
| Built or pulled | Created from an image |
| Shared through registries | Has its own writable layer |

## 2. Dockerfile

A Dockerfile defines instructions for building an image.

### Important instructions

| Instruction | Purpose |
|---|---|
| FROM | Specifies base image |
| WORKDIR | Sets working directory |
| COPY | Copies files into image |
| ADD | Copies files with additional capabilities |
| RUN | Executes commands during image build |
| ENV | Sets image environment variables |
| ARG | Defines build-time variables |
| EXPOSE | Documents intended container port |
| USER | Sets the user for subsequent instructions |
| CMD | Defines default container command |
| ENTRYPOINT | Defines the main executable |
| HEALTHCHECK | Defines an image-level health check |
| LABEL | Adds image metadata |
| VOLUME | Declares a mount point |

### RUN vs CMD vs ENTRYPOINT

- RUN: Executes during image building.
- CMD: Provides the default command or arguments at container startup.
- ENTRYPOINT: Defines the main executable.

Example:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "main.py"]
```

### ARG vs ENV

- ARG: Available during image build; not automatically available at runtime.
- ENV: Stored in image configuration and available in resulting containers.

Avoid placing credentials in either instruction.

### Dockerfile best practices

- Use minimal and trusted base images.
- Use .dockerignore.
- Order instructions to maximize caching.
- Copy dependency manifests before application source code.
- Run applications as non-root users.
- Use multi-stage builds.
- Never copy production .env files into images.
- Pin important dependencies and base image versions.

## 3. Docker Image Layers and Caching

Docker images are constructed from layers.

Example:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
```

If only application source code changes, Docker can reuse the dependency installation layer.

### Build commands

```bash
docker build -t myapp:v1 .
docker build --no-cache -t myapp:v1 .
docker image ls
docker image inspect myapp:v1
docker history myapp:v1
docker tag myapp:v1 username/myapp:v1
docker push username/myapp:v1
docker pull username/myapp:v1
docker rmi myapp:v1
```

### Multi-stage builds

```dockerfile
FROM node:24 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
```

The final image contains only the runtime and compiled frontend assets.

## 4. Container Lifecycle and Commands

### Create and run

```bash
docker run nginx
docker run -d nginx
docker run -d --name web nginx
docker run -d -p 8080:80 nginx
docker run -it ubuntu bash
```

### Lifecycle

```bash
docker create nginx
docker start container_name
docker stop container_name
docker restart container_name
docker pause container_name
docker unpause container_name
docker kill container_name
docker rm container_name
docker rm -f container_name
```

### Inspect and troubleshoot

```bash
docker ps
docker ps -a
docker logs container_name
docker logs -f container_name
docker inspect container_name
docker stats
docker top container_name
docker exec -it container_name sh
docker port container_name
docker diff container_name
```

### Resource constraints

```bash
docker run -d \
  --memory=512m \
  --cpus=1 \
  --restart unless-stopped \
  nginx
```

Restart policies:

- no: No automatic restart.
- always: Always restart.
- unless-stopped: Restart unless explicitly stopped.
- on-failure: Restart after failure.

## 5. Docker Networking

### Common network drivers

| Driver | Purpose |
|---|---|
| bridge | Default networking for standalone containers |
| host | Uses host networking |
| none | Disables normal container networking |
| overlay | Connects containers across Docker hosts |
| macvlan | Gives containers MAC-address-based network identity |

### Network commands

```bash
docker network ls
docker network create app-network
docker network inspect app-network
docker network connect app-network container_name
docker network disconnect app-network container_name
docker network rm app-network
```

### Container-to-container communication

Containers on the same user-defined bridge network can communicate using container names or network aliases.

Example:

```text
Backend container → db:5432
```

Not:

```text
Backend container → localhost:5432
```

Inside a container, localhost refers to that container itself.

### Port mapping

```bash
docker run -d -p 8080:80 nginx
```

Format: HOST_PORT:CONTAINER_PORT

EXPOSE does not publish a port. Port mapping makes a container port accessible through the host.

## 6. Docker Storage and Volumes

Containers are ephemeral. Data written only to the container's writable layer can disappear when the container is removed.

### Named volumes

```bash
docker volume create postgres_data
docker volume ls
docker volume inspect postgres_data
docker volume rm postgres_data
```

Attach a volume:

```bash
docker run -d \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:16
```

### Bind mounts

```bash
docker run -d \
  -v ./app:/app \
  nginx
```

### Comparison

| Named volume | Bind mount |
|---|---|
| Managed by Docker | Managed through host filesystem |
| Good for database persistence | Good for source code and configuration |
| Independent of a specific host directory path | Depends on host path |

Removing a container does not normally remove its named volumes. Explicitly deleting a volume can destroy its data.

## 7. Environment Variables and Configuration

Applications commonly read configuration through environment variables.

Python example:

```python
import os

DB_HOST = os.environ.get("DB_HOST")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
```

### Dockerfile ENV

```dockerfile
ENV APP_ENV=production
```

### Docker CLI

```bash
docker run -e DB_HOST=db myapp
```

### Docker Compose environment

```yaml
services:
  backend:
    environment:
      DB_HOST: db
      DB_PASSWORD: secret
```

### env_file

```yaml
services:
  backend:
    env_file:
      - .env
```

### Compose .env file

```env
DB_HOST=db
DB_PASSWORD=secret
```

Important distinction:

- .env: Supplies values for Compose interpolation.
- environment: Passes variables into the container.
- env_file: Loads variables from a file into the container.
- Docker -e: Passes variables directly into a container.

Do not commit production .env files.

## 8. Docker Compose

Docker Compose defines and manages multi-container applications through YAML configuration.

### Example

```yaml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      DB_HOST: db
      DB_PORT: 5432
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-network

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: devboard
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U admin -d devboard"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - app-network

volumes:
  postgres_data:

networks:
  app-network:
```

### Important Compose attributes

| Attribute | Purpose |
|---|---|
| services | Defines application services |
| image | Specifies an existing image |
| build | Builds an image from a Dockerfile |
| ports | Publishes container ports |
| environment | Sets container environment variables |
| env_file | Loads variables from a file |
| volumes | Defines storage mounts |
| networks | Defines network membership |
| depends_on | Defines service dependencies |
| healthcheck | Checks container health |
| restart | Defines restart behavior |
| command | Overrides image CMD |
| entrypoint | Overrides image ENTRYPOINT |
| profiles | Enables optional services |
| secrets | Makes declared secrets available to services |

### depends_on vs healthcheck

Basic dependency:

```yaml
depends_on:
  - db
```

This does not guarantee that the database is ready.

Readiness dependency:

```yaml
depends_on:
  db:
    condition: service_healthy
```

Applications should still implement connection retries because dependencies can become unavailable after startup.

### Essential Compose commands

```bash
docker compose up
docker compose up -d
docker compose down
docker compose down -v
docker compose ps
docker compose logs
docker compose logs -f backend
docker compose exec backend sh
docker compose restart
docker compose stop
docker compose start
docker compose build
docker compose pull
docker compose config
docker compose images
```

### Important differences

- docker compose build: Builds images.
- docker compose pull: Pulls images from registries.
- docker compose up: Creates and starts services; builds if required by configuration or options.
- docker compose down: Removes Compose containers and networks, normally preserving named volumes.
- docker compose down -v: Also removes declared named volumes.

For deployment with registry images:

```bash
docker compose pull
docker compose up -d
```

## 9. Docker Security

1. Avoid running application processes as root.
2. Use minimal base images.
3. Never hardcode credentials in Dockerfiles.
4. Never include .env in image build context.
5. Use secrets management for sensitive information.
6. Avoid privileged containers.
7. Apply CPU and memory limits.
8. Keep images and dependencies updated.
9. Scan images for vulnerabilities.
10. Use trusted registries and image sources.

### .dockerignore

```text
.git
.env
.venv
node_modules
__pycache__
*.pyc
```

## 10. Docker Troubleshooting

| Problem | Things to check |
|---|---|
| Container exits immediately | CMD, ENTRYPOINT and logs |
| Port unavailable | Host port conflicts |
| Backend cannot connect to DB | Network, hostname and credentials |
| Data disappears | Volume configuration |
| Permission denied | Container user and mounted file ownership |
| Container unhealthy | Healthcheck and application readiness |
| Image builds slowly | Layer ordering and cache |
| Container gets killed | Memory limits and OOMKilled status |
| Image cannot be pulled | Registry credentials and image tag |

Useful commands:

```bash
docker logs container_name
docker inspect container_name
docker stats
docker events
docker system df
docker network inspect network_name
docker volume inspect volume_name
docker compose config
docker compose logs -f
```

## 11. Docker and CI/CD Integration

Typical workflow:

```text
Developer pushes code
        |
        v
GitHub Actions triggered
        |
        v
Checkout repository
        |
        v
Install dependencies
        |
        v
Lint and run tests
        |
        v
Build Docker images
        |
        v
Push images to registry
        |
        v
Deploy to EC2
        |
        v
Pull updated images
        |
        v
Docker Compose up -d
        |
        v
Verify application health
```

### Important CI/CD practices

- Separate CI from CD responsibilities.
- Build images in CI and deploy the same images.
- Use commit SHA or release version tags.
- Avoid relying exclusively on latest.
- Store registry credentials in GitHub Secrets.
- Prefer AWS OIDC authentication over long-lived AWS access keys.
- Keep production secrets on the deployment environment or in a secret manager.
- Verify deployment health.
- Maintain a rollback strategy.
- Avoid exposing production self-hosted runners to untrusted pull requests.

## 12. Final Mental Model

```text
Dockerfile
    |
    v
Docker Image
    |
    v
Docker Container

Docker Compose
    |
    +---- Services
    +---- Networks
    +---- Volumes
    +---- Environment
    +---- Healthchecks

GitHub Actions
    |
    +---- Test
    +---- Build
    +---- Push
    +---- Deploy
    +---- Verify

Registry
    |
    +---- Docker Hub
    +---- AWS ECR

Production
    |
    +---- EC2
    +---- Docker Engine
    +---- Docker Compose
    +---- Application
```

**Core idea:** Docker packages applications, Compose manages multi-container applications, registries distribute images, and CI/CD automates testing, building and deployment.