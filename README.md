# Vélib' Cloud Data Platform

An end-to-end cloud data engineering project designed to collect,
store, transform and analyze real-time bike-sharing data from
Vélib' Métropole in the Greater Paris area.

The platform aims to provide an interactive station availability
map and historical analytics to support bike redistribution decisions.

> Project status: In development — Initial project setup.

## 1. Business Objectives

- Monitor bike availability across Vélib' stations.
- Identify stations experiencing recurring bike shortages.
- Analyze hourly and daily availability patterns.
- Measure data quality and collection coverage.
- Provide data-driven redistribution recommendations.

## 2. Target Architecture

```mermaid
flowchart TD
    A["Vélib' GBFS API"] --> B["Azure Functions"]
    B --> C[("Azure Data Lake Storage Gen2")]

    subgraph VM["Azure Virtual Machine - Docker"]
        D["Operational ELT"]
        E[("Relational Database")]
        F["FastAPI"]
        G["Interactive Map - Leaflet"]

        D --> E
        E --> F
        F --> G
    end

    subgraph Analytics["Analytics Platform"]
        H["Batch ELT"]
        I[("Data Warehouse")]
        J["Power BI"]

        H --> I
        I --> J
    end

    C --> D
    C --> H
```

## 3. Technology Stack

| Layer | Technology | Status |
|-------|------------|--------|
| Programming | Python 3.12 | Configured |
| Dependency Management | uv | Configured |
| Version Control | Git, GitHub | Configured |
| Data Exploration | Jupyter, pandas | Environment ready |
| Data Ingestion | Azure Functions | Planned |
| Data Lake | Azure Data Lake Storage Gen2 | Planned |
| Operational Database | To be determined | Under evaluation |
| Backend | FastAPI | Planned |
| Frontend | Leaflet | Planned |
| Containerization | Docker, Docker Compose | Planned |
| Cloud Computing | Azure Linux VM | Planned |
| Data Warehouse | Microsoft Fabric Warehouse | Under evaluation |
| Business Intelligence | Power BI | Planned |
| CI/CD | GitHub Actions | Planned |

## 4. Data Sources

The project uses public GBFS data provided by Vélib' Métropole.

| Dataset | Description | Frequency |
|---------|-------------|-----------|
| station_information | Station metadata and coordinates | Periodic |
| station_status | Real-time bike availability | Every minute |

[Official Vélib' Open Data Documentation](https://www.velib-metropole.fr/fr/donnees-open-data-gbfs-du-service-velib-metropole)

## 5. Repository Structure

| Directory | Purpose |
|-----------|---------|
| notebooks/ | Data exploration and profiling |
| collector/ | Automated data ingestion |
| pipeline/ | Operational ELT pipeline |
| database/ | Database schemas and SQL transformations |
| backend/ | REST API |
| frontend/ | Interactive web application |
| analytics/ | Analytical ELT, warehouse and dashboards |
| infra/ | Cloud infrastructure configuration |
| data/samples/ | Sample datasets for local execution |
| tests/ | Automated tests |
| docs/ | Technical documentation |
| .github/workflows/ | CI/CD workflows |

## 6. Local Development

### Prerequisites

- Git
- uv

### Clone the repository

```bash
git clone https://github.com/romayssaBoukrif/velib-cloud-data-platform.git
cd velib-cloud-data-platform
```

### Install dependencies

```bash
uv sync
```

### Verify the environment

```bash
uv run python --version
```

### Environment configuration

Create a local `.env` file from `.env.example`.

Never commit credentials or sensitive configuration files.

Docker-based execution instructions will be added once
the application is implemented.

## 7. Key Performance Indicators

The platform will compute three hourly indicators per station.

- Empty station rate
- Average number of available bikes
- Data coverage rate

Only valid observations will be included in the calculations.

## 8. Project Roadmap

- [x] Project initialization
- [x] Python environment configuration
- [x] Repository structure
- [x] Environment configuration template
- [ ] Data exploration and profiling
- [ ] Azure Data Lake configuration
- [ ] Automated data ingestion
- [ ] Operational ELT pipeline
- [ ] Backend development
- [ ] Interactive map
- [ ] Docker containerization
- [ ] Cloud deployment
- [ ] Data warehouse implementation
- [ ] Power BI dashboards
- [ ] CI/CD implementation

## 9. Author

**Romayssa Boukrif**

Master's student in Computer Science —
Data Science and Engineering

Aix-Marseille Université, France

[GitHub Profile](https://github.com/romayssaBoukrif)