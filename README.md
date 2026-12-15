# Cloud-Native Microservice & Full DevOps Pipeline

A complete, production-ready DevOps reference project demonstrating automated CI/CD, containerization, Infrastructure as Code (IaC), Kubernetes deployment, and observability for a Python FastAPI microservice.

## Architecture Overview

- **Application (`app/`)**: FastAPI REST service with health checks (`/health`), readiness probes (`/ready`), business endpoints (`/api/v1/items`), and native Prometheus metrics (`/metrics`).
- **Containerization (`Dockerfile`, `docker-compose.yml`)**: Multi-stage, non-root hardened Docker build alongside a local stack with PostgreSQL, Prometheus, and Grafana.
- **CI/CD (`.github/workflows/ci-cd.yml`)**: Automated linting (`ruff`), unit testing (`pytest`), vulnerability scanning (`Trivy`), container image build/push to GHCR, and staging deployment.
- **Infrastructure as Code (`terraform/`)**: Modular AWS Terraform configuration provisioning a VPC, EKS cluster, RDS PostgreSQL instance, and ECR repository.
- **Kubernetes (`k8s/`)**: Production manifests featuring `Deployment` (with rolling updates, resource limits, liveness/readiness probes), `Service`, `HorizontalPodAutoscaler` (HPA), `Ingress`, and `ConfigMap`.
- **Observability (`monitoring/`)**: Prometheus scrape configs and alert rules for high latency and error rates.

## Quick Start (Local)

1. **Run locally with Docker Compose:**
   ```bash
   docker-compose up --build
   ```
2. **Verify endpoints:**
   - API Docs: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/health`
   - Prometheus Metrics: `http://localhost:8000/metrics`
   - Prometheus UI: `http://localhost:9090`
   - Grafana UI: `http://localhost:3000` (admin / admin)

3. **Run tests locally:**
   ```bash
   pip install -r app/requirements.txt
   pytest app/tests/
   ```
