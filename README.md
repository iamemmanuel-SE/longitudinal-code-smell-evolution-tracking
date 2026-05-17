# Longitudinal Code Smell Evolution Tracking Artefact

## Overview

This project presents a longitudinal code smell evolution tracking artefact developed as part of an MSc dissertation in Software Engineering. The artefact combines repository mining, release extraction, industrial static analysis, smell instance matching, lifecycle metric computation, and dashboard visualisation to analyse the evolution of code smells across multiple software releases.

Unlike traditional snapshot-based analysis approaches, this system focuses on tracking code smell behaviour over time, including:

- Persistence
- Recurrence
- Lifespan
- Transient behaviour
- Longitudinal smell evolution trends

The artefact uses industrial static analysis tools and repository mining techniques to provide developers with improved prioritisation insight for software maintenance activities.

---

# Features

- Automated Git repository mining
- Release/tag extraction
- SonarQube integration for industrial smell detection
- Longitudinal smell instance tracking
- Lifecycle metric computation
- Persistent storage of smell history
- Dashboard visualisation using Streamlit
- Export functionality for analysis results
- Release-based software evolution analysis

---

# Technologies Used

- Python 3.10+
- Streamlit
- SonarQube Community Edition
- Docker
- GitPython
- SQLite
- Pandas
- Requests
- Plotly / Matplotlib

---

# System Requirements

Before running the artefact, ensure the following software is installed:

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| Docker Desktop | Latest |
| Git | Latest |
| Java | 17+ recommended |
| SonarQube Community Edition | Latest |

---

# Project Structure

```text
project-root/
│
├── app.py
├── requirements.txt
├── database/
├── repositories/
├── releases/
├── reports/
├── exports/
├── sonar_reports/
├── dashboard/
├── matching/
├── metrics/
└── utils/

Installation Guide

1. Clone the Repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY

2. Create a Python Virtual Environment
Windows
python -m venv venv
venv\Scripts\activate

macOS/Linux
python3 -m venv venv
source venv/bin/activate

3. Install Python Dependencies
pip install -r requirements.



# SonarQube Setup Using Docker

1. Pull the SonarQube Docker Image
docker pull sonarqube

2. Run SonarQube Container
docker run -d --name sonarqube -p 9000:9000 sonarqube

3. Access SonarQube

Open the browser and navigate to:

http://localhost:9000

Default credentials:

Username: admin
Password: admin

You will be prompted to change the password during first login.



# Environment Variables

Create a `.env` file in the project root using the values provided in `.env.example`.

Example:

```env
SONARQUBE_URL=http://localhost:9000
SONARQUBE_TOKEN=your_generated_token
DATABASE_PATH=database/smells.db




# Generate SonarQube Token

Login to SonarQube
Navigate to:

My Account

Security

Generate a user token

Copy and save the token

The token will be required for API communication between the artefact and SonarQube.



# Running the Application

Launch the Streamlit dashboard:

streamlit run app.py

The dashboard will open automatically in the browser.



# Repository Mining Workflow
The system performs the following workflow:

Clone the selected repository
Extract release tags
Checkout releases sequentially
Execute SonarQube scans
Retrieve code smell results using SonarQube APIs
Match smell instances across releases
Compute lifecycle metrics
Store results in the database
Visualise results within the dashboard



# Lifecycle Metrics
The artefact computes several longitudinal lifecycle metrics:

#Metric	        #Description
Persistence	    Number of releases a smell survives
Recurrence	    Number of times a smell reappears
Lifespan	    Total duration of smell existence
Transient       Behaviour	Short-lived smell appearances



# Exported Results
The artefact supports exporting analysis outputs in multiple formats:

CSV
JSON
PDF




#Industrial Repositories Used
The following repositories were used during evaluation:

Node-RED
Express
Lodash
Axios
ESLint




# Known Limitations
Large repositories may require significant processing time
SonarQube scanning performance depends on repository size
Repository mining requires internet connectivity
Some refactoring operations may affect smell instance continuity
Release-based analysis may not capture short-lived commit-level smells




# Security Considerations
Do not expose SonarQube tokens publicly
Do not commit sensitive credentials to the repository
Use environment variables for authentication tokens where possible




# Dissertation Reference
This repository accompanies the MSc Software Engineering dissertation:

“Longitudinal Code Smell Evolution Tracking Using Industrial Static Analysis Tools”

Staffordshire University




License

This project was developed for academic and research purposes.

