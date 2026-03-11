import requests
from db.connection import get_connection
from utils.age_parser import extract_birth_date

LATEST_URL = "https://pub-3e6cc3e3d9b448afa24d5dffc1e83aba.r2.dev/json/latest.json"

# -------------------------------------------------------------------
# 1) BASE URL R2 POUR LES IMAGES GÉNÉRIQUES
# -------------------------------------------------------------------
BASE_URL = "https://pub-3e6cc3e3d9b448afa24d5dffc1e83aba.r2.dev/default/images/"

GENERIC_IMAGES = {
    "chien": {
        "r2_key": "default/images/dog.avif",
        "r2_url": BASE_URL + "dog.avif"
    },
    "chat": {
        "r2_key": "default/images/cat.jpg",
        "r2_url": BASE_URL + "cat.jpg"
    },
    "cheval": {
        "r2_key": "default/images/cheval.png",
        "r2_url": BASE_URL + "cheval.png"
    },
    "rongeur": {
        "r2_key": "default/images/lapin.png",
        "r2_url": BASE_URL + "lapin.png"
    },
    "reptile": {
        "r2_key": "default/images/serpent.png",
        "r2_url": BASE_URL + "serpent.png"
    },
    "oiseau": {
        "r2_key": "default/images/oiseau.png",
        "r2_url": BASE_URL + "oiseau.png"
    },
    "furet": {
        "r2_key": "default/images/furet.png",
        "r2_url": BASE_URL + "furet.png"
    },
    "ferme": {
        "r2_key": "default/images/ferme.png",
        "r2_url": BASE_URL + "ferme.png"
    },
    "autre": {
        "r2_key": "default/images/default.png",
        "r2_url": BASE_URL + "default.png"
    }
}

# -------------------------------------------------------------------
# 2) DÉTECTION D’IMAGE INCORRECTE
# -------------------------------------------------------------------
def is_image_incorrect(species, image_url):
    if not image_url:
        return True

    species = species.lower()

    if species == "chien" and "cat" in image_url:
        return True
    if species == "chat" and "dog" in image_url:
        return True

    return False


# -------------------------------------------------------------------
# 3) IMPORT PRINCIPAL
# -------------------------------------------------------------------
def import_data():
    print("Téléchargement du JSON depuis R2...")
    r = requests.get(LATEST_URL, timeout=10)
    data = r.json()

    print(f"{len(data)} animaux trouvés.")

    conn = get_connection()
    cur = conn.cursor()

    for animal in data:

        # ---------------------------------------------------------
        # REFUGE
        # ---------------------------------------------------------
        refuge = animal.get("refuge", {})
        refuge_id = refuge.get("id")

        if refuge_id:
            cur.execute("""
                INSERT INTO refuges (
                    id, name, telephone, email, website,
                    address, postal_code, city,
                    latitude, longitude, jsonld
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    telephone = EXCLUDED.telephone,
                    email = EXCLUDED.email,
                    website = EXCLUDED.website,
                    address = EXCLUDED.address,
                    postal_code = EXCLUDED.postal_code,
                    city = EXCLUDED.city,
                    latitude = EXCLUDED.latitude,
                    longitude = EXCLUDED.longitude,
                    jsonld = EXCLUDED.jsonld;
            """, (
                refuge_id,
                refuge.get("name"),
                refuge.get("telephone"),
                refuge.get("email"),
                refuge.get("website"),
                refuge.get("address"),
                refuge.get("postal_code"),
                refuge.get("city"),
                refuge.get("latitude"),
                refuge.get("longitude"),
                refuge
            ))

        # ---------------------------------------------------------
        # ESPÈCE (normalisation)
        # ---------------------------------------------------------
        species_raw = animal.get("species", "").lower()

        species_map = {
            "chiens": "chien",
            "chats": "chat",
            "chevaux": "cheval",
            "rongeurs": "rongeur",
            "furets": "furet",
            "oiseaux": "oiseau",
            "reptiles": "reptile",
            "ferme": "ferme"
        }

        species = species_map.get(species_raw, "autre")

        # ---------------------------------------------------------
        # IMAGE (scraper)
        # ---------------------------------------------------------
        source_url = animal.get("image_url")
        r2_url = animal.get("r2_url")
        r2_key = animal.get("r2_key")

        # ---------------------------------------------------------
        # IMAGE GÉNÉRIQUE SI INCORRECTE
        # ---------------------------------------------------------
        if is_image_incorrect(species, source_url):
            print(f"Image incorrecte détectée pour {animal.get('name')} → image générique utilisée.")
            generic = GENERIC_IMAGES.get(species, GENERIC_IMAGES["autre"])
            r2_key = generic["r2_key"]
            r2_url = generic["r2_url"]
            source_url = None

        # ---------------------------------------------------------
        # IMAGE GÉNÉRIQUE SI ABSENTE
        # ---------------------------------------------------------
        if not r2_key or not r2_url:
            print(f"Aucune image pour {animal.get('name')} → image générique utilisée.")
            generic = GENERIC_IMAGES.get(species, GENERIC_IMAGES["autre"])
            r2_key = generic["r2_key"]
            r2_url = generic["r2_url"]
            source_url = None

        # ---------------------------------------------------------
        # INSERTION DANS TABLE images
        # ---------------------------------------------------------
        cur.execute("""
            INSERT INTO images (r2_key, r2_url, source_url)
            VALUES (%s, %s, %s)
            ON CONFLICT (r2_key) DO UPDATE SET
                r2_url = EXCLUDED.r2_url,
                source_url = EXCLUDED.source_url
            RETURNING id;
        """, (r2_key, r2_url, source_url))

        row = cur.fetchone()
        if not row:
            raise Exception(f"INSERT INTO images n'a rien retourné pour r2_key={r2_key}")

        image_id = row["id"]

        # ---------------------------------------------------------
        # ANIMAL
        # ---------------------------------------------------------
        url = animal.get("url")
        external_id = url.split("-")[-1] if url else None

        name = animal.get("name")
        race = animal.get("race")
        description = animal.get("description")
        caracteristiques = animal.get("caracteristiques")

        birth_date, age_years, age_months, age_text = extract_birth_date(caracteristiques)

        cur.execute("""
            INSERT INTO animals (
                external_id, name, species, race, description,
                birth_date, age_years, age_months, age_text,
                refuge_id, image_id
            )
            VALUES (%s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s)
            ON CONFLICT (external_id) DO UPDATE SET
                name = EXCLUDED.name,
                species = EXCLUDED.species,
                race = EXCLUDED.race,
                description = EXCLUDED.description,
                birth_date = EXCLUDED.birth_date,
                age_years = EXCLUDED.age_years,
                age_months = EXCLUDED.age_months,
                age_text = EXCLUDED.age_text,
                refuge_id = EXCLUDED.refuge_id,
                image_id = EXCLUDED.image_id;
        """, (
            external_id, name, species, race, description,
            birth_date, age_years, age_months, age_text,
            refuge_id, image_id
        ))

    conn.commit()
    cur.close()
    conn.close()

    print("Import terminé avec succès.")


if __name__ == "__main__":
    import_data()
