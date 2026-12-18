# Datacenter Supervision Platform on K3s

A containerized datacenter supervision platform built with MQTT, Python, InfluxDB, PostgreSQL, Grafana, Prometheus, Alertmanager, and K3s.

This project demonstrates DevOps practices through Kubernetes orchestration, CI/CD automation, monitoring, containerization, and infrastructure security.

[![CI/CD](https://github.com/shiliamine/datacenter-supervision-k3s/actions/workflows/ci.yml/badge.svg)](https://github.com/shiliamine/datacenter-supervision-k3s/actions/workflows/ci.yml)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-K3s-326CE5?logo=kubernetes&logoColor=white)](https://k3s.io/)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github&logoColor=white)](https://github.com/shiliamine/datacenter-supervision-k3s)

---

## Table of Contents

- [Overview](#overview)
- [Key Results](#Key_Results)
- [Objectives](#objectives)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Data Processing](#data-processing)
- [Monitoring and Visualization](#monitoring-and-visualization)
- [CI/CD Pipeline](#cicd-pipeline)
- [Security](#security)
- [Repository Structure](#repository-structure)
- [Installation and Deployment](#installation-and-deployment)
- [Configuration](#configuration)
- [Screenshots](#screenshots)
- [Project Status](#project-status)
- [Potential Improvements](#potential-improvements)
- [Author](#author)

---

## Overview

The Datacenter Supervision Platform is a Kubernetes-based project designed to collect, process, store, and visualize simulated datacenter monitoring data.

MQTT is used as the messaging protocol, with Mosquitto acting as the broker. Python-based consumers process incoming messages and forward data to two storage systems:

- **InfluxDB** for time-series data.
- **PostgreSQL** for relational data storage.

The platform is deployed using Kubernetes manifests on a K3s cluster.

Grafana provides functional monitoring dashboards. Prometheus and Alertmanager are configured as part of the monitoring and alerting stack.

A GitHub Actions pipeline automates validation, Docker image builds, and publication to GitHub Container Registry (GHCR).

## Key Results

- **68,000+ measurements** ingested from 4 simulated sensors over MQTT with TLS
- **2 Grafana dashboards** and **9 custom alert rules**, with HTML email notifications
- **CI/CD with automatic rollback** (private environment): SHA-tagged images,
  `kubectl set image`, rollout verification, automatic rollback on failure
- **Application-level HTTP health probes** instead of a simple process check,
  validated through deliberate failure tests (invalid DB port)
- **Resilience test**: after a K3s service restart, pods were recreated in
  2 to 32 seconds with no data loss (persistent volumes)
- **Security**: TLS with an internal CA, HTTPS ingress, 6 NetworkPolicies, RBAC,
  Kubernetes Secrets, service account tokens not mounted in consumers

## Objectives

The main objectives of this project are:

- Build a containerized datacenter supervision platform.
- Process simulated monitoring data through MQTT.
- Develop Python consumers for data integration.
- Store telemetry in InfluxDB and PostgreSQL.
- Deploy application components on Kubernetes using K3s.
- Visualize monitoring data using Grafana dashboards.
- Configure Prometheus and Alertmanager.
- Automate CI/CD workflows with GitHub Actions.
- Apply infrastructure security practices using TLS, Kubernetes Secrets, RBAC, and Network Policies.

## Architecture

The following diagram presents the platform's high-level architecture.

```mermaid
flowchart TD
    A["Simulated Datacenter Monitoring Data"]

    B["Mosquitto MQTT Broker"]

    C["Python Consumer<br/>MQTT to InfluxDB"]
    D["Python Consumer<br/>MQTT to PostgreSQL"]

    E[("InfluxDB<br/>Time-Series Storage")]
    F[("PostgreSQL<br/>Relational Storage")]

    G["Grafana<br/>Functional Dashboards"]
    H["Prometheus<br/>Monitoring"]
    I["Alertmanager<br/>Alert Management"]

    J["K3s Kubernetes Cluster"]

    A --> B
    B --> C
    B --> D

    C --> E
    D --> F

    E --> G
    H --> G
    H --> I

    J -. Orchestrates .-> B
    J -. Orchestrates .-> C
    J -. Orchestrates .-> D
    J -. Orchestrates .-> E
    J -. Orchestrates .-> F
    J -. Orchestrates .-> G
    J -. Orchestrates .-> H
    J -. Orchestrates .-> I
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Kubernetes (K3s) | Container orchestration |
| Docker | Application containerization |
| MQTT | Telemetry messaging protocol |
| Mosquitto | MQTT broker |
| Python | Data processing and MQTT consumers |
| InfluxDB | Time-series data storage |
| PostgreSQL | Relational data storage |
| Grafana | Monitoring dashboards and visualization |
| Prometheus | Monitoring and metrics collection |
| Alertmanager | Alert management |
| GitHub Actions | CI/CD automation |
| GitHub Container Registry (GHCR) | Docker image registry |
| TLS | Encrypted communication configuration |
| Kubernetes RBAC | Access control |
| Kubernetes Network Policies | Network traffic control |

## Data Processing

The platform uses two Python-based MQTT consumers.

### MQTT to InfluxDB

Source directory:

```text
consumer/
├── Dockerfile
├── mqtt-to-influx-deployment.yaml
├── mqtt_to_influx.py
└── requirements.txt
```

This consumer receives MQTT messages and processes data for storage in InfluxDB.

### MQTT to PostgreSQL

Source directory:

```text
postgres-consumer/
├── Dockerfile
├── mqtt-to-postgres-deployment.yaml
├── mqtt_to_postgres.py
└── requirements.txt
```

This consumer receives MQTT messages and processes data for storage in PostgreSQL.

Both consumers are containerized and deployed using Kubernetes manifests.

## Monitoring and Visualization

### Grafana

Grafana is deployed with functional dashboards for visualizing monitoring data.

The dashboards provide a visualization layer for the supervision platform.

### Prometheus

Prometheus is configured as part of the monitoring stack.

### Alertmanager

Alertmanager is configured for alert management.

The repository contains alert-related configuration files:

- `alertmanager.yaml`
- `datacenter-alerts.yaml`
- `values-alertmanager.yaml`
- `email.tmpl`

## CI/CD Pipeline

The project uses GitHub Actions to automate validation and Docker image publication.

### Pipeline Workflow

```mermaid
flowchart TD
    A["Git Push"] --> B["GitHub Actions"]

    B --> C["Validation Job"]

    C --> D["Checkout Repository"]
    D --> E["Install Python"]
    E --> F["Install Consumer Dependencies"]
    F --> G["Python Syntax Validation"]
    G --> H["Dockerfile Validation"]
    H --> I["Kubernetes Manifest Validation"]

    I --> J["Build and Publish Job"]

    J --> K["Authenticate to GHCR"]
    K --> L["Generate Docker Metadata"]

    L --> M["Build mqtt-to-influx Image"]
    M --> N["Push Image to GHCR"]

    N --> O["Build mqtt-to-postgres Image"]
    O --> P["Push Image to GHCR"]
```

### Validation Job

The validation job performs:

- Repository checkout.
- Python installation.
- Installation of consumer dependencies.
- Python syntax validation.
- Dockerfile validation.
- Kubernetes manifest validation.

### Build and Publish Job

The build and publication job performs:

- Authentication to GitHub Container Registry.
- Docker image metadata generation.
- Build and publication of the `mqtt-to-influx` image.
- Build and publication of the `mqtt-to-postgres` image.

The images are published to GHCR.

The public CI/CD workflow focuses on validation and image publication. Automated deployment to the K3s cluster is not enabled in this workflow.

## Security

Security-related configurations are included in the project.

### TLS

TLS configuration files are present for MQTT and InfluxDB components.

### Kubernetes Secrets

The repository contains an example InfluxDB Secret manifest:

```text
database/influxdb-secret.example.yaml
```

Sensitive credentials should be configured separately and must not be committed to the public repository.

### RBAC

Kubernetes Role-Based Access Control configuration is organized under:

```text
security/rbac/
```

### Network Policies

Network Policy configurations are organized under:

```text
security/networkpolicy/
```

These resources are intended to control network communication between workloads.

## Repository Structure

```text
datacenter-supervision-k3s/
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── consumer/
│   ├── Dockerfile
│   ├── mqtt-to-influx-deployment.yaml
│   ├── mqtt_to_influx.py
│   └── requirements.txt
│
├── database/
│   ├── influxdb-deployment.yaml
│   ├── influxdb-pvc.yaml
│   ├── influxdb-secret.example.yaml
│   └── postgres-service.yaml
│
├── influxdb/
│   └── tls/
│
├── monitoring/
│   ├── grafana-deployment.yaml
│   └── grafana-network-policy.yaml
│
├── mqtt/
│   ├── mosquitto-config.yaml
│   ├── mosquitto-deployment.yaml
│   └── tls/
│
├── postgres-consumer/
│   ├── Dockerfile
│   ├── mqtt-to-postgres-deployment.yaml
│   ├── mqtt_to_postgres.py
│   └── requirements.txt
│
├── security/
│   ├── networkpolicy/
│   └── rbac/
│
├── tls/
│
├── alertmanager.yaml
├── datacenter-alerts.yaml
├── email.tmpl
├── grafana-ingress.yaml
├── values-alertmanager.yaml
└── values.yaml
```

## Installation and Deployment

The platform is deployed using Kubernetes YAML manifests on a K3s cluster.

### Prerequisites

The following prerequisites are expected:

- A running K3s cluster.
- `kubectl` configured to access the cluster.
- Docker, if building images locally.
- Access to GitHub Container Registry.
- Required Kubernetes Secrets and TLS certificates.
- Appropriate storage resources for persistent workloads.

### 1. Clone the Repository

```bash
git clone https://github.com/shiliamine/datacenter-supervision-k3s.git

cd datacenter-supervision-k3s
```

### 2. Verify Cluster Access

```bash
kubectl get nodes
```

Confirm that the cluster is accessible.

### 3. Review the Configuration

Before deployment, review the Kubernetes manifests and configuration files.

Check the following elements according to your environment:

- Container image references.
- Kubernetes namespaces.
- Persistent storage configuration.
- Secret references.
- TLS certificates.
- Network Policies.
- Service configuration.

### 4. Configure Secrets and TLS

Prepare the required Kubernetes Secrets and certificates.

Do not commit real credentials or private keys to the repository.

### 5. Deploy the Kubernetes Resources

Apply the manifests according to their dependencies and your cluster configuration.

```bash
kubectl apply -f <manifest-file.yaml>
```

The deployment order depends on resource dependencies, namespaces, Secrets, certificates, and storage configuration.

### 6. Verify the Deployment

Check the Kubernetes workloads:

```bash
kubectl get pods -A
```

Check the services:

```bash
kubectl get services -A
```

Review the resource status and application logs if troubleshooting is required.

## Screenshots

This section showcases the monitoring dashboards and CI/CD automation implemented in the project.

### Grafana Dashboards

The Grafana dashboards provide a visual overview of simulated datacenter monitoring data. They help monitor the platform and identify potential anomalies.

![Grafana Dashboard](docs/screenshots/grafana-dashboard.png)

![Grafana Overview](docs/screenshots/grafana-overview.png)

### GitHub Actions CI/CD Pipeline

The GitHub Actions workflow validates the project, checks the Python code and Kubernetes manifests, then builds and publishes Docker images to GitHub Container Registry.

![GitHub Actions Pipeline](docs/screenshots/github-actions-success.png)

## Project Status

| Component | Status |
|---|---|
| MQTT / Mosquitto | Configuration included |
| Python MQTT to InfluxDB consumer | Implemented |
| Python MQTT to PostgreSQL consumer | Implemented |
| InfluxDB | Kubernetes manifests included |
| PostgreSQL | Kubernetes manifests included |
| K3s deployment | Kubernetes manifests included |
| Grafana | Deployed with functional dashboards |
| Prometheus | Configured |
| Alertmanager | Configured |
| TLS configuration | Included |
| RBAC | Configuration included |
| Network Policies | Configuration included |
| CI/CD validation | Implemented |
| Docker image build and publication | Implemented |
| Automated K3s deployment in public CI workflow | Not enabled |
| Grafana screenshots | Included |
| GitHub Actions screenshots | Included |

## Potential Improvements

Potential future improvements include:

- Add detailed Grafana dashboard documentation.
- Document the simulated telemetry data format.
- Add integration tests for MQTT consumers.
- Improve deployment documentation with exact resource dependencies.
- Add a dedicated deployment workflow with appropriate access controls.
- Expand operational troubleshooting documentation.

## Author

**Mohamed Amine Shili**, Cloud Computing engineering student at ESPRIT

[LinkedIn](https://www.linkedin.com/in/mohamedamineshili/)

[GitHub](https://github.com/shiliamine)

DevOps Portfolio Project

Repository: [datacenter-supervision-k3s](https://github.com/shiliamine/datacenter-supervision-k3s)

---

*This project demonstrates practical DevOps skills in containerization, Kubernetes orchestration, monitoring, infrastructure security, and CI/CD automation.*
