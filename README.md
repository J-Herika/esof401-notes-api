# ESOF401 Notes API

A small Notes API built for my ESOF401 Software Deployment and Maintenance project. The main idea was to take a simple Flask application and set it up with Docker, GitHub Actions, monitoring and log collection.

The application itself is kept simple so I could focus on the deployment and observability parts of the project.

## Student Information

- **Name:** Jamal Abdelnasir Hammad Ahmed
- **Student ID:** 20232022057
- **Department:** Software Engineering
- **Course:** ESOF401 – Software Deployment and Maintenance

**GitHub repository:** https://github.com/J-Herika/esof401-notes-api

## Technologies Used

| Technology | What I used it for |
|---|---|
| Python and Flask | Building the Notes API |
| Gunicorn | Running the Flask application |
| Docker | Packaging the application |
| Docker Compose | Running the application and supporting services together |
| GitHub Actions | Running tests and building the Docker image automatically |
| GitHub Container Registry (GHCR) | Storing the built Docker image |
| Prometheus | Collecting application metrics |
| Grafana | Viewing metrics and logs in dashboards and Explore |
| Loki | Storing and searching application logs |
| Promtail | Sending application log files to Loki |

## What the application does

The project is a basic Notes API. It supports creating, viewing and deleting notes. I also added health and error-test endpoints so I could check the application and generate different log messages for the monitoring and logging parts.

The notes are stored in memory, so they are reset when the application restarts. This is a small demonstration project, not a database-backed notes service.

### Available endpoints

The API is available at `http://localhost:8000` after starting the containers.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Shows basic API information and available endpoints |
| GET | `/health` | Checks whether the application is running |
| GET | `/notes` | Returns the current notes |
| POST | `/notes` | Creates a new note |
| DELETE | `/notes/<note_id>` | Deletes a note using its ID |
| GET | `/error-test` | Generates an error response and an error log |
| GET | `/metrics` | Exposes metrics for Prometheus |

Example request to create a note:

```bash
curl -X POST http://localhost:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title":"My first note","content":"Testing the Notes API"}'
```

To view the notes:

```bash
curl http://localhost:8000/notes
```

To test the error endpoint:

```bash
curl http://localhost:8000/error-test
```

The optional `slow=1` query parameter adds a short delay, which is useful when testing the monitoring setup:

```bash
curl "http://localhost:8000/error-test?slow=1"
```

## Project structure

The main files and folders in the repository are:

```text
esof401-notes-api/
├── .github/
│   └── workflows/
│       └── ci.yml
├── grafana/
│   └── provisioning/
├── prometheus/
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── app.py
├── requirements.txt
├── test_app.py
└── README.md
```

The `app.py` file contains the Flask routes and logging setup. The `Dockerfile` defines how the application image is built, while `docker-compose.yml` starts the application and the monitoring and logging services. The Prometheus and Grafana folders contain their related configuration. The GitHub Actions workflow is inside `.github/workflows/`.

The Compose file also refers to Loki/Promtail and Prometheus alert configuration files. Keep those configuration files in the paths referenced by `docker-compose.yml` when updating the repository.

## Running the project locally

You will need Docker Desktop (or Docker Engine with the Docker Compose plugin) installed.

1. Clone the repository:

   ```bash
   git clone https://github.com/J-Herika/esof401-notes-api.git
   cd esof401-notes-api
   ```

2. Start the services:

   ```bash
   docker compose up --build -d
   ```

3. Check that the containers are running:

   ```bash
   docker compose ps
   ```

4. Open the application and tools:

   | Service | Address |
   |---|---|
   | Notes API | http://localhost:8000 |
   | Grafana | http://localhost:3000 |
   | Prometheus | http://localhost:9090 |
   | Loki | http://localhost:3100 |

5. When you are finished, stop the services:

   ```bash
   docker compose down
   ```

Grafana's default local login in the current Compose configuration is `admin` / `admin`. These are development defaults; change them before using the setup outside a local environment. The Compose file allows the Grafana username and password to be supplied through `GF_ADMIN_USER` and `GF_ADMIN_PASSWORD` environment variables.

## Monitoring and logging

I used Prometheus to collect metrics from the Flask application through the `/metrics` endpoint. Its configuration scrapes the application using the Docker Compose service name `notes-api` on port `5000`.

Grafana is used to view the Prometheus metrics. It is also configured with Loki as a data source, so I can search application logs from Grafana Explore.

For logging, the Flask application writes JSON-formatted log messages. Promtail reads the application log file from the shared Docker volume and sends the logs to Loki. This makes it possible to search the logs in Grafana instead of only checking the application container output.

The `/error-test` endpoint is included to generate an error log for testing. The `?slow=1` option can also be used to generate a slower request.

## GitHub Actions workflow

The workflow is stored in `.github/workflows/ci.yml`. It runs when code is pushed to the `main` branch or when a pull request targets `main`.

The workflow does the following:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs the packages from `requirements.txt`.
4. Runs the automated tests with `pytest`.
5. Builds the Docker image.
6. On a push to `main`, logs in to GitHub Container Registry and pushes the image.

The workflow uses the built-in `GITHUB_TOKEN` for registry authentication. Its permissions are set to read repository contents and write packages so it can publish the image to GHCR.

## Problems and lessons learned

One issue I ran into was that Grafana was not showing the application logs because Loki had not initialized correctly. I had to rewrite the Loki configuration, stop the other Docker services and bring the setup up again. After that, I checked the logging flow again to make sure the logs were reaching Loki.

I also had some difficulty getting the GitHub Actions workflow to work with GHCR. The permissions were an important part of the problem, especially allowing the workflow to read the repository and write packages. I updated the workflow permissions and checked that the image could be pushed to the registry.

One thing I learned from this project is that getting each service to start is not the same as having the whole setup work correctly. The application, metrics, logs and pipeline all need to be checked together.

## Screenshots

I will add screenshots here as evidence of the running project.

<!-- Add your screenshots to a folder named screenshots in the repository, then replace the placeholders below. -->
![Docker](screenshots/02_docker_ps)
![Health endpoint](screenshots/02b_health_endpoint)

### 1. Grafana dashboard

<!-- Save the screenshot as screenshots/grafana-dashboard.png -->
![Grafana dashboard](screenshots/05_grafana_dashboard.png)

### 2. Logs in Grafana Explore (Loki)

<!-- Save the screenshot as screenshots/loki-logs.png -->
![Application logs in Grafana Explore](screenshots/06_loki_all_logs.png)
[Application logs in Grafana Explore](screenshots/06b_loki_error_filter)
### 3. Successful GitHub Actions run

<!-- Save the screenshot as screenshots/github-actions.png -->
![GitHub Actions workflow](screenshots/01_github_actions.png)

### 4. Prometheus targets or metrics

<!-- Save the screenshot as screenshots/prometheus.png -->
![Prometheus metrics](screenshots/03_prometheus_targets.png)
![Prometheus metrics](screenshots/04_prometheus_alert)
---

**Project:** ESOF401 – From Code to Production: Package, Deploy and Observe a Small Application  
**Student:** Jamal Abdelnasir Hammad Ahmed  
**Student ID:** 20232022057
