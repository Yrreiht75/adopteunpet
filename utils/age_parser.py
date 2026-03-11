import re
import json
from datetime import datetime
from dateutil.relativedelta import relativedelta


def extract_birth_date(caracteristiques: dict | None):
    """
    Extrait la date de naissance, l'âge en années, l'âge en mois et le texte brut
    depuis les caractéristiques d'un animal.

    Retourne :
        birth_date (date)
        age_years (int)
        age_months (int)
        age_text (str)
    """

    if not caracteristiques:
        return None, None, None, None

    # Convertir en texte brut pour faciliter les regex
    text = json.dumps(caracteristiques, ensure_ascii=False).lower()
    now = datetime.now()

    # --- 1) Format "12/05/2020" ou "12-05-2020"
    m = re.search(r"(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})", text)
    if m:
        d, mth, y = map(int, m.groups())
        try:
            birth = datetime(y, mth, d)
            delta = relativedelta(now, birth)
            return birth.date(), delta.years, delta.months, f"{d}/{mth}/{y}"
        except ValueError:
            pass

    # --- 2) Format "né en 2021"
    m = re.search(r"né[e]?\s+en\s+(\d{4})", text)
    if m:
        y = int(m.group(1))
        birth = datetime(y, 1, 1)
        delta = relativedelta(now, birth)
        return birth.date(), delta.years, delta.months, f"né en {y}"

    # --- 3) Format "2 ans et 6 mois"
    m = re.search(r"(\d+)\s+ans?\s+et\s+(\d+)\s+mois", text)
    if m:
        years = int(m.group(1))
        months = int(m.group(2))
        birth = now - relativedelta(years=years, months=months)
        return birth.date(), years, months, f"{years} ans et {months} mois"

    # --- 4) Format "2 ans et demi"
    m = re.search(r"(\d+)\s+ans?\s+et\s+demi", text)
    if m:
        years = int(m.group(1))
        months = 6
        birth = now - relativedelta(years=years, months=months)
        return birth.date(), years, months, f"{years} ans et demi"

    # --- 5) Format "3 ans"
    m = re.search(r"(\d+)\s+ans?", text)
    if m:
        years = int(m.group(1))
        birth = now - relativedelta(years=years)
        return birth.date(), years, 0, f"{years} ans"

    # --- 6) Format "6 mois"
    m = re.search(r"(\d+)\s+mois", text)
    if m:
        months = int(m.group(1))
        birth = now - relativedelta(months=months)
        delta = relativedelta(now, birth)
        return birth.date(), delta.years, delta.months, f"{months} mois"

    # Aucun format reconnu
    return None, None, None, None


