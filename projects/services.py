import requests


def fetch_artwork(external_id: int):
    url = f"https://api.artic.edu/api/v1/artworks/{external_id}"
    response = requests.get(url)

    if response.status_code != 200:
        return None

    return response.json()

def validate_place_exists(external_id: int):
    data = fetch_artwork(external_id)

    if not data or "data" not in data:
        raise ValueError("Artwork does not exist in Art Institute API")

    return data["data"]

def check_places_limit(project):
    if project.places.count() >= 10:
        raise ValueError("Max 10 places per project")

def update_project_status(project):
    places = project.places.all()
    if places.exists() and all(p.visited for p in places):
        project.is_completed = True
    else:
        project.is_completed = False
    project.save()

def validate_project_deletion(project):
    if project.places.filter(visited=True).exists():
        raise ValueError("Cannot delete project with visited places")