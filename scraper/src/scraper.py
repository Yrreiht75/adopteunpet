import os
import json
import time
import random
import requests
import re
from datetime import datetime
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

load_dotenv()

BASE = "https://www.secondechance.org"
SEARCH_URL = BASE + "/animal/recherche?species={species}&page={page}"

SPECIES = {
    1: "chiens",
    2: "chats",
    3: "chevaux",
    4: "rongeurs",
    5: "furets",
    6: "oiseaux",
    7: "reptiles",
    8: "ferme",
}

MAX_PAGES = 3

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/123.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9",
    "Referer": "https://www.secondechance.org/",
})

# -----------------------------
# R2 CONFIG
# -----------------------------
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
R2_BUCKET = os.getenv("R2_BUCKET")
R2_PUBLIC_BASE_URL = os.getenv("R2_PUBLIC_BASE_URL")

session_r2 = boto3.session.Session()
s3 = session_r2.client(
    service_name="s3",
    endpoint_url=f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
)

def r2_exists(key):
    try:
        s3.head_object(Bucket=R2_BUCKET, Key=key)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "404":
            return False
        raise

def upload_image_to_r2(image_url, species, animal_id):
    if not image_url:
        return None, None

    if image_url.startswith("/"):
        image_url = BASE + image_url

    ext = os.path.splitext(image_url)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        ext = ".jpg"

    r2_key = f"{species}/{animal_id}{ext}"

    if not r2_exists(r2_key):
        img_data = SESSION.get(image_url, timeout=10).content
        s3.put_object(
            Bucket=R2_BUCKET,
            Key=r2_key,
            Body=img_data,
            ContentType="image/jpeg"
        )

    r2_url = f"{R2_PUBLIC_BASE_URL}/{r2_key}"
    return r2_key, r2_url

def upload_json_to_r2(data):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    versioned_key = f"json/animaux_{timestamp}.json"
    latest_key = "json/latest.json"

    json_bytes = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")

    s3.put_object(Bucket=R2_BUCKET, Key=versioned_key, Body=json_bytes, ContentType="application/json")
    s3.put_object(Bucket=R2_BUCKET, Key=latest_key, Body=json_bytes, ContentType="application/json")

    return versioned_key, latest_key

# -----------------------------
# Parsing helpers (race / sexe / âge)
# -----------------------------
def extract_age(text: str):
    if not text:
        return None, None, None

    match = re.search(r"-\s*([0-9]+)\s*(an|ans|mois)", text, re.IGNORECASE)
    if not match:
        return None, None, None

    age_text = match.group(1) + " " + match.group(2)
    number = int(match.group(1))
    unit = match.group(2).lower()

    if "mois" in unit:
        return age_text, number // 12, number
    else:
        return age_text, number, number * 12

def extract_race_and_sex(text: str):
    if not text:
        return None, None

    before_age = text.split("-")[0].strip()
    tokens = before_age.split()
    if len(tokens) < 2:
        return before_age, None

    sex = tokens[-1]
    race = " ".join(tokens[:-1])
    return race, sex

# -----------------------------
# Refuge depuis la description
# -----------------------------
def extract_refuge_from_description(description: str):
    if not description:
        return None

    # "Association LES CHATS DU MERCANTOUR"
    m = re.search(r"Association\s+([A-Z0-9ÉÈÊÀÂÇÙÛÔÏÖÜa-z0-9 '\-]+)", description)
    if m:
        return m.group(1).strip()

    # "Adopt To Save – Association du 23"
    m = re.search(r"([A-Z][A-Za-z\s]+Association[^,\.]*)", description)
    if m:
        return m.group(1).strip()

    # "Association du 23"
    m = re.search(r"(Association\s+du\s+[0-9]+)", description)
    if m:
        return m.group(1).strip()

    # "LES CHATS DU MERCANTOUR" (tout en majuscules)
    m = re.search(r"(LES\s+[A-Z][A-Z\s]+)", description)
    if m:
        return m.group(1).strip()

    return None

# -----------------------------
# Scraping listing
# -----------------------------
def parse_cards(soup):
    cards = soup.select("div.p-6 a[href*='/animal/']")
    results = []

    for card in cards:
        name = card.select_one("h3")
        race_node = card.select_one("p.text-sm")
        img = card.select_one("img")

        href = card["href"]
        if href.startswith("/"):
            href = BASE + href

        race_raw = race_node.get_text(strip=True) if race_node else None
        race, sex = extract_race_and_sex(race_raw)
        age_text, age_years, age_months = extract_age(race_raw)

        results.append({
            "name": name.get_text(strip=True) if name else None,
            "race_raw": race_raw,
            "race": race,
            "sex": sex,
            "age_text": age_text,
            "age_years": age_years,
            "age_months": age_months,
            "image_url": img["src"] if img else None,
            "url": href,
        })

    return results

def scrape_page(species_id, page, page_playwright):
    url = SEARCH_URL.format(species=species_id, page=page)

    time.sleep(0.5 + random.random() * 1.2)

    r = SESSION.get(url, timeout=10)
    soup = BeautifulSoup(r.text, "html.parser")

    cards = parse_cards(soup)
    if cards:
        return cards

    page_playwright.goto(url, wait_until="networkidle")
    html = page_playwright.content()
    soup = BeautifulSoup(html, "html.parser")
    return parse_cards(soup)

# -----------------------------
# Scraping page animal (description + refuge)
# -----------------------------
def scrape_animal_page(url, page_playwright):
    page_playwright.goto(url, wait_until="networkidle")
    html = page_playwright.content()
    soup = BeautifulSoup(html, "html.parser")

    # --- DESCRIPTION ---
    description = None
    h2 = soup.find("h2", string=lambda t: t and "Présentation" in t)
    if h2:
        desc_parts = []
        for sib in h2.find_all_next():
            if sib.name == "h2":
                break
            if sib.name == "p":
                text = sib.get_text(" ", strip=True)
                if len(text) > 20:
                    desc_parts.append(text)
        description = " ".join(desc_parts).strip()

    refuge_nom = extract_refuge_from_description(description)

    return {
        "description": description,
        "refuge_nom": refuge_nom,
        "refuge_adresse": None,
        "refuge_ville": None,
        "refuge_code_postal": None,
        "refuge_telephone": None,
        "refuge_email": None,
    }

# -----------------------------
# Scraping espèce
# -----------------------------
def scrape_species(species_id, species_slug, page_playwright):
    all_animals = []
    page = 1

    while page <= MAX_PAGES:
        animals = scrape_page(species_id, page, page_playwright)
        print(f"[{species_slug}] Page {page} → {len(animals)} animaux")
        all_animals.extend(animals)
        page += 1

    for animal in all_animals:
        animal_id = animal["url"].split("-")[-1]

        r2_key, r2_url = upload_image_to_r2(animal["image_url"], species_slug, animal_id)
        animal["r2_key"] = r2_key
        animal["r2_url"] = r2_url

        details = scrape_animal_page(animal["url"], page_playwright)
        animal.update(details)
        animal["species"] = species_slug

    return all_animals

# -----------------------------
# MAIN
# -----------------------------
def main():
    all_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page_playwright = browser.new_page()

        for species_id, species_slug in SPECIES.items():
            print(f"\n=== Scraping {species_slug} ===")
            animals = scrape_species(species_id, species_slug, page_playwright)
            all_data.extend(animals)

        browser.close()

    versioned, latest = upload_json_to_r2(all_data)

    print("\n=== TERMINÉ ===")
    print(f"Total animaux : {len(all_data)}")
    print(f"JSON uploadé : {versioned}")
    print(f"JSON latest : {latest}")

if __name__ == "__main__":
    main()
