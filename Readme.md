# Job Finder

Job Finder is a Python application designed to help you discover relevant job opportunities across multiple locations. It retrieves job listings from a public jobs API and filters them based on your preferred locations, skills, job titles and country.

## Features

- Retrieve job listings using the Arbeitnow public job API.
- Search across multiple configurable locations.
- Include remote jobs, onsite jobs or both.
- Restrict opportunities to a configured country.
- Match job descriptions against a list of preferred skills.
- Match job titles against preferred job roles.
- Calculate geographical distances from a configured home location.
- Filter opportunities based on a maximum distance.
- Rank job opportunities using a matching score.
- Export matching jobs into automatically numbered TXT files.

## Configuration

You can customise your search settings using:

`config/config.py`

### Search Locations

Update the `LOCATIONS` list with your preferred locations:

```python
LOCATIONS = [
    "Reading",
    "London",
    "Bristol",
    "Manchester"
]
```

### Country Restriction

Set the country you want your job search to be restricted to:

```python
COUNTRY = "United Kingdom"
```

The country is used as a final check before a job is added to the results. Jobs that cannot be matched to the configured country are excluded.

### Remote Job Preference

Choose which types of jobs you want to include:

```python
REMOTE_MODE = "both"
```

Available options:

- `"remote"` – Only include remote jobs.
- `"onsite"` – Only include non-remote jobs.
- `"both"` – Include remote and non-remote jobs.

Remote jobs bypass geographical distance filtering, while non-remote jobs must match a configured search location and fall within the maximum distance.

### Home Location and Distance

Set your home location and maximum search distance:

```python
Home_Location = "Reading"
MAX_DISTANCE = 50
```

The application calculates the straight-line geographical distance between your home location and each configured search location.

### Skills

Configure the skills you want the application to look for in job descriptions:

```python
SKILLS = [
    "Python",
    "SQL",
    "AWS",
    "PySpark",
    "Terraform",
    "Power BI",
    "Databricks"
]
```

### Job Titles

Configure your preferred job titles:

```python
JOB_TITLES = [
    "Data Engineer",
    "Cloud Engineer",
    "Analytics Engineer",
    "DevOps Engineer"
]
```

## Job Matching

The application checks job descriptions and tags for matching skills, alongside job titles.

Each matching skill contributes 10 points to the job's matching score, while each matching job title contributes 20 points.

Jobs are then sorted by their matching score, with the highest-scoring opportunities appearing first.

Before a job is added to the results, it must also pass the configured country restriction.

## Output

Matching jobs are exported into the `Jobs/` directory.

Each run creates a new numbered text file rather than overwriting previous results.

For example:

```text
Jobs/
├── jobs1.txt
├── jobs2.txt
└── jobs3.txt
```

Each job is exported with the following information:

```text
Job Title | Location | Salary | Distance
Job URL
```

Remote jobs display `Remote` instead of a geographical distance.

Salary information is included when available through the API.

## Usage

Run the application using:

```bash
python main.py
```

The application will retrieve job listings, apply your configured filters, calculate matching scores and export the results.

## Requirements

- Python 3
- Requests
- GeoPy

Install the required packages using:

```bash
python -m pip install requests geopy
```

## Project Status

Job Finder is currently under development. Additional features and improvements will be introduced as the project progresses.
