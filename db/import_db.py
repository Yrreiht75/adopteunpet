import requests
import json
from db.connection import get_connection
from utils.age_parser import extract_birth_date

LATEST_URL = "https://pub-3e6cc3e3d9b448afa24d5dffc1e83aba.r2.dev/json/latest.json"

def import_data():
    print("Téléchargement du JSON depuis R2...")
    r = requests.get(LATEST_URL, timeout=10)
    data = r.json()

    print(f"{len(data)} animaux trouvés.")

    conn = get_connection()
    cur = conn.cursor()

    for animal in data:
        name = animal.get("name")
        species = animal.get("species")
        race = animal.get("race")
        description = animal.get("description")
        image_url = animal.get("r2_url")
        caracteristiques = animal.get("caracteristiques")

        # --- Parsing âge ---
        birth_date, age_years, age_months, age_text = extract_birth_date(caracteristiques)

        cur.execute("""
            INSERT INTO animals (
                name, species, race, description, image_url,
                birth_date, age_years, age_months, age_text
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE SET
                species = EXCLUDED.species,
                race = EXCLUDED.race,
                description = EXCLUDED.description,
                image_url = EXCLUDED.image_url,
                birth_date = EXCLUDED.birth_date,
                age_years = EXCLUDED.age_years,
                age_months = EXCLUDED.age_months,
                age_text = EXCLUDED.age_text;
        """, (
            name, species, race, description, image_url,
            birth_date, age_years, age_months, age_text
        ))

    conn.commit()
    cur.close()
    conn.close()

    print("Import terminé avec succès.")

if __name__ == "__main__":
    import_data()
