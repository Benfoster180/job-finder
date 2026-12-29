
import requests
from pathlib import Path

from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable

from config.config import (
    LOCATIONS,
    HOME_LOCATION,
    MAX_DISTANCE,
    SKILLS,
    JOB_TITLES,
    REMOTE_MODE,
    COUNTRY
)


# ----------------------------------
# 1. Validate configuration
# ----------------------------------

if REMOTE_MODE not in ["remote", "onsite", "both"]:
    raise ValueError(
        "REMOTE_MODE must be 'remote', 'onsite' or 'both'"
    )


# ----------------------------------
# 2. Initialise geocoder
# ----------------------------------

geolocator = Nominatim(
    user_agent="job_finder",
    timeout=10
)

print(f"Finding coordinates for {HOME_LOCATION}...")

try:
    home = geolocator.geocode(HOME_LOCATION)

    if home is None:
        raise ValueError(
            f"Could not find home location: {HOME_LOCATION}"
        )

except (GeocoderTimedOut, GeocoderUnavailable) as error:
    raise RuntimeError(
        f"Could not retrieve home coordinates: {error}"
    )

home_coordinates = (home.latitude, home.longitude)


# ----------------------------------
# 3. Get coordinates for search locations
# ----------------------------------

location_coordinates = {}

for location in LOCATIONS:

    try:
        destination = geolocator.geocode(location)

        if destination is None:
            print(f"Could not find location: {location}")
            continue

        coordinates = (
            destination.latitude,
            destination.longitude
        )

        distance = geodesic(
            home_coordinates,
            coordinates
        ).miles

        location_coordinates[location] = coordinates

        print(
            f"{location}: {distance:.2f} miles "
            f"from {HOME_LOCATION}"
        )

    except (GeocoderTimedOut, GeocoderUnavailable) as error:
        print(f"Could not retrieve {location}: {error}")
        continue


# ----------------------------------
# 4. Retrieve jobs from Arbeitnow
# ----------------------------------

API_URL = "https://www.arbeitnow.com/api/job-board-api"

print("\nRetrieving job listings...")

try:
    response = requests.get(API_URL, timeout=20)
    response.raise_for_status()

    jobs = response.json().get("data", [])

except requests.exceptions.RequestException as error:
    raise RuntimeError(
        f"Could not retrieve job listings: {error}"
    )

except ValueError as error:
    raise RuntimeError(
        f"The jobs API returned invalid JSON: {error}"
    )

print(f"Retrieved {len(jobs)} jobs.")
print(f"Country: {COUNTRY}")
print(f"Remote mode: {REMOTE_MODE}")


# ----------------------------------
# 5. Match jobs
# ----------------------------------

matching_jobs = []

for job in jobs:

    job_location = job.get("location") or ""

    # Check whether the job is remote
    is_remote = job.get("remote", False)

    # Apply remote preference
    if REMOTE_MODE == "remote" and not is_remote:
        continue

    if REMOTE_MODE == "onsite" and is_remote:
        continue

    # ----------------------------------
    # Distance filtering
    # ----------------------------------

    if is_remote:

        distance = None

    else:

        matched_location = next(
            (
                location for location in location_coordinates
                if location.lower() in job_location.lower()
            ),
            None
        )

        if matched_location is None:
            continue

        distance = geodesic(
            home_coordinates,
            location_coordinates[matched_location]
        ).miles

        if distance > MAX_DISTANCE:
            continue

    # ----------------------------------
    # Skills and job title matching
    # ----------------------------------

    description = job.get("description") or ""

    job_tags = job.get("tags") or []

    tags = " ".join(
        str(tag) for tag in job_tags
    )

    job_content = f"{description} {tags}".lower()

    matched_skills = [
        skill for skill in SKILLS
        if skill.lower() in job_content
    ]

    job_title = job.get("title") or ""

    matched_titles = [
        title for title in JOB_TITLES
        if title.lower() in job_title.lower()
    ]

    # Require at least one skill or title match
    if not matched_skills and not matched_titles:
        continue

    # ----------------------------------
    # Final country check
    # ----------------------------------

    country_content = (
        f"{job_location} {description} {tags}"
    ).lower()

    if COUNTRY.lower() not in country_content:
        continue

    # ----------------------------------
    # Calculate match score
    # ----------------------------------

    score = (
        len(matched_skills) * 10
        + len(matched_titles) * 20
    )

    salary = job.get("salary") or "Not specified"

    matching_jobs.append({
        "title": job_title,
        "company": job.get("company_name") or "Unknown",
        "location": job_location,
        "salary": salary,
        "distance": distance,
        "remote": is_remote,
        "skills": matched_skills,
        "score": score,
        "url": job.get("url") or ""
    })


# ----------------------------------
# 6. Sort matching jobs
# ----------------------------------

matching_jobs.sort(
    key=lambda job: job["score"],
    reverse=True
)


# ----------------------------------
# 7. Export jobs to numbered TXT file
# ----------------------------------

jobs_directory = Path(__file__).parent / "Jobs"

jobs_directory.mkdir(parents=True, exist_ok=True)

# Find existing numbered job files
existing_numbers = []

for file in jobs_directory.glob("jobs*.txt"):

    number = file.stem[4:]

    if number.isdigit():
        existing_numbers.append(int(number))

# Get the next available number
next_number = max(existing_numbers, default=0) + 1

file_path = jobs_directory / f"jobs{next_number}.txt"

with open(file_path, "w", encoding="utf-8") as file:

    for job in matching_jobs:

        distance_text = (
            "Remote"
            if job["remote"]
            else f"{job['distance']:.2f} miles"
        )

        file.write(
            f"{job['title']} | "
            f"{job['location']} | "
            f"{job['salary']} | "
            f"{distance_text}\n"
        )

        file.write(f"{job['url']}\n\n")

print(f"Created: {file_path}")


# ----------------------------------
# 8. Display results
# ----------------------------------

print("\n" + "=" * 50)
print("JOB SEARCH COMPLETE")
print("=" * 50)

print(f"Total matching jobs: {len(matching_jobs)}")
print(f"Country: {COUNTRY}")
print(f"Remote mode: {REMOTE_MODE}")
print(f"Output file: {file_path}")

print("=" * 50)
