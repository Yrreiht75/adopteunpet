# 🐾 AdopteUnPet
Projet fullstack complet permettant de récupérer, transformer et exploiter des données issues d’un site d’adoption d’animaux afin d’alimenter une application d’adoption géolocalisée inspirée du fonctionnement de Tinder.

Ce projet me sert de terrain d’apprentissage pour consolider mes compétences en scraping, backend, base de données, DevOps, monitoring, data engineering, ainsi que la partie front-end avec la création d’une application d’adoption d’animaux inspirée de Tinder.

---

## 🎯 Objectifs du projet

Créer une application moderne permettant :

- de **scraper automatiquement** les animaux disponibles à l’adoption,
- de **nettoyer et structurer** les données (âge, caractéristiques, refuge, localisation…),
- de **stocker les données dans une base cloud**,
- d’alimenter une **application mobile / web** où l’utilisateur peut :
  - définir ses préférences (espèce, âge, taille, distance…),
  - faire défiler les animaux façon Tinder,
  - liker / ignorer,
  - trouver un animal **près de chez soi**.

Le but final est de proposer une expérience simple, fluide et moderne pour aider à l’adoption responsable.

---

## 🧩 Vision technique

Ce projet est pensé comme une application fullstack complète, intégrant toutes les briques modernes d’un pipeline data → backend → front → cloud.
Il combine :

    Scraping avancé (Python, BeautifulSoup, requests)

    Parsing intelligent (extraction fiable de l’âge, nettoyage des données)

    Stockage cloud scalable (PostgreSQL)

    Pipeline d’ingestion automatisé (import, mise à jour, archivage)

    API backend  pour exposer les données aux clients

    Application front mobile/web inspirée de Tinder

    Monitoring & observabilité (logs, métriques, alertes)

    Dashboard analytique (Metabase / Supabase Studio) pour explorer les données

L’objectif est de construire un écosystème professionnel, maintenable et évolutif, couvrant l’ensemble du cycle de vie des données :
de leur collecte jusqu’à leur exploitation dans une application moderne d’adoption d’animaux.

---