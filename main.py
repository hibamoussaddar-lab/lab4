import json
import time
import os
from datetime import datetime
 
from google_play_scraper import search, app, reviews, Sort
from google_play_scraper.exceptions import NotFoundError
 
# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
SEARCH_QUERIES = [
    "mental health AI",
    "mental wellness AI",
    "anxiety therapy AI",
    "depression support AI",
    "mindfulness AI",
]
 
COUNTRY        = "us"        # Code pays pour le store
LANGUAGE       = "en"        # Langue des résultats
NB_RESULTS     = 30          # Résultats par requête de recherche
NB_REVIEWS     = 100         # Avis à extraire par application
DELAY          = 1.5         # Pause entre requêtes (respecter le rate limit)
 
OUTPUT_APPS    = "playstore_apps.json"
OUTPUT_REVIEWS = "playstore_reviews.json"
 
# ─────────────────────────────────────────────
# Fonction : rechercher des apps
# ─────────────────────────────────────────────
def search_apps(query: str, n_results: int = NB_RESULTS) -> list[str]:
    """
    Recherche des apps sur le Play Store et retourne une liste d'app IDs (packageName).
    Ex: 'com.calm.android'
    """
    print(f"\n[RECHERCHE] '{query}'")
    try:
        results = search(
            query,
            n_hits=n_results,
            country=COUNTRY,
            lang=LANGUAGE,
        )
        app_ids = [r["appId"] for r in results]
        print(f"  → {len(app_ids)} apps trouvées")
        return app_ids
 
    except Exception as e:
        print(f"  [ERREUR] Recherche échouée : {e}")
        return []
 
 
# ─────────────────────────────────────────────
# Fonction : extraire les détails d'une app
# ─────────────────────────────────────────────
def get_app_details(app_id: str) -> dict | None:
    """
    Récupère toutes les métadonnées disponibles pour une application.
    Champs extraits : nom, développeur, description, note, nombre d'avis,
                      nombre d'installations, prix, catégorie, dernière MAJ, etc.
    """
    try:
        data = app(
            app_id,
            country=COUNTRY,
            lang=LANGUAGE,
        )
 
        # Sélection et renommage des champs les plus utiles
        details = {
            "app_id":            data.get("appId"),
            "name":              data.get("title"),
            "developer":         data.get("developer"),
            "developer_id":      data.get("developerId"),
            "category":          data.get("genre"),
            "category_id":       data.get("genreId"),
            "description":       data.get("description"),
            "summary":           data.get("summary"),
            "rating":            data.get("score"),
            "rating_count":      data.get("ratings"),
            "review_count":      data.get("reviews"),
            "installs":          data.get("installs"),
            "installs_min":      data.get("minInstalls"),
            "price":             data.get("price"),
            "free":              data.get("free"),
            "in_app_purchases":  data.get("inAppProductPrice"),
            "contains_ads":      data.get("containsAds"),
            "version":           data.get("version"),
            "android_version":   data.get("androidVersion"),
            "content_rating":    data.get("contentRating"),
            "last_updated":      data.get("updated"),
            "released":          data.get("released"),
            "url":               data.get("url"),
            "icon_url":          data.get("icon"),
            "screenshots":       data.get("screenshots", [])[:3],  # 3 premiers screenshots
            "histogram":         data.get("histogram"),             # Distribution des notes (1→5 étoiles)
            "scraped_at":        datetime.utcnow().isoformat(),
        }
 
        return details
 
    except NotFoundError:
        print(f"    [AVERT] App non trouvée : {app_id}")
        return None
    except Exception as e:
        print(f"    [ERREUR] Détails de {app_id} : {e}")
        return None
 
 
# ─────────────────────────────────────────────
# Fonction : extraire les avis d'une app
# ─────────────────────────────────────────────
def get_app_reviews(app_id: str, app_name: str, count: int = NB_REVIEWS) -> list[dict]:
    """
    Récupère les avis utilisateurs d'une application.
    On extrait les avis les plus récents ET les plus pertinents.
    """
    all_reviews = []
 
    for sort_order, label in [(Sort.NEWEST, "récents"), (Sort.MOST_RELEVANT, "pertinents")]:
        try:
            result, _ = reviews(
                app_id,
                lang=LANGUAGE,
                country=COUNTRY,
                sort=sort_order,
                count=count // 2,   # Moitié récents, moitié pertinents
            )
 
            for r in result:
                review = {
                    "app_id":       app_id,
                    "app_name":     app_name,
                    "review_id":    r.get("reviewId"),
                    "username":     r.get("userName"),
                    "rating":       r.get("score"),
                    "content":      r.get("content"),
                    "thumbs_up":    r.get("thumbsUpCount"),
                    "reply":        r.get("replyContent"),     # Réponse du développeur
                    "replied_at":   str(r.get("repliedAt")) if r.get("repliedAt") else None,
                    "date":         str(r.get("at")),
                    "sort_type":    label,
                    "scraped_at":   datetime.utcnow().isoformat(),
                }
                all_reviews.append(review)
 
            print(f"    → {len(result)} avis {label} récupérés")
            time.sleep(DELAY)
 
        except Exception as e:
            print(f"    [ERREUR] Avis {label} de {app_id} : {e}")
 
    return all_reviews
 
 
# ─────────────────────────────────────────────
# Sauvegarde JSON
# ─────────────────────────────────────────────
def save_json(data: list, filepath: str):
    """Sauvegarde une liste de dictionnaires dans un fichier JSON."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"[SAUVEGARDE] '{filepath}' — {len(data)} entrées")
 
 
def load_json(filepath: str) -> list:
    """Charge un fichier JSON existant (retourne [] si absent)."""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []
 
 
# ─────────────────────────────────────────────
# Programme principal
# ─────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Lab 1 — Partie 2 : Google Play Scraper")
    print("=" * 60)
 
    # ── Étape 1 : Collecter tous les app_ids uniques ──
    all_app_ids = set()
 
    for query in SEARCH_QUERIES:
        ids = search_apps(query)
        all_app_ids.update(ids)
        time.sleep(DELAY)
 
    print(f"\n[INFO] Total apps uniques trouvées : {len(all_app_ids)}")
 
    # ── Étape 2 : Extraire les détails de chaque app ──
    print("\n[INFO] Extraction des détails des applications...")
    all_apps    = load_json(OUTPUT_APPS)     # Charger les données existantes si relance
    seen_ids    = {a["app_id"] for a in all_apps}
 
    for i, app_id in enumerate(all_app_ids):
 
        if app_id in seen_ids:
            print(f"  [{i+1}/{len(all_app_ids)}] {app_id} — déjà extrait, ignoré.")
            continue
 
        print(f"  [{i+1}/{len(all_app_ids)}] Extraction : {app_id}")
        details = get_app_details(app_id)
 
        if details:
            all_apps.append(details)
            seen_ids.add(app_id)
 
            # Sauvegarde intermédiaire toutes les 10 apps (évite de tout perdre en cas d'erreur)
            if len(all_apps) % 10 == 0:
                save_json(all_apps, OUTPUT_APPS)
 
        time.sleep(DELAY)
 
    # Sauvegarde finale des apps
    save_json(all_apps, OUTPUT_APPS)
    print(f"\n[OK] {len(all_apps)} applications sauvegardées dans '{OUTPUT_APPS}'")
 
    # ── Étape 3 : Extraire les avis de chaque app ──
    print("\n[INFO] Extraction des avis utilisateurs...")
    all_reviews_data = load_json(OUTPUT_REVIEWS)
    reviewed_ids     = {r["app_id"] for r in all_reviews_data}
 
    for i, app_data in enumerate(all_apps):
        app_id   = app_data["app_id"]
        app_name = app_data["name"]
 
        if app_id in reviewed_ids:
            print(f"  [{i+1}/{len(all_apps)}] {app_name} — avis déjà extraits, ignoré.")
            continue
 
        print(f"  [{i+1}/{len(all_apps)}] Avis pour : {app_name} ({app_id})")
        app_reviews_data = get_app_reviews(app_id, app_name)
        all_reviews_data.extend(app_reviews_data)
        reviewed_ids.add(app_id)
 
        # Sauvegarde intermédiaire tous les 5 apps
        if (i + 1) % 5 == 0:
            save_json(all_reviews_data, OUTPUT_REVIEWS)
 
        time.sleep(DELAY)
 
    # Sauvegarde finale des avis
    save_json(all_reviews_data, OUTPUT_REVIEWS)
 
    # ── Résumé final ──
    print("\n" + "=" * 60)
    print("  RÉSUMÉ")
    print("=" * 60)
    print(f"  Applications extraites : {len(all_apps)}")
    print(f"  Avis extraits          : {len(all_reviews_data)}")
    print(f"  Fichier apps           : {OUTPUT_APPS}")
    print(f"  Fichier avis           : {OUTPUT_REVIEWS}")
 
    # Aperçu des données
    if all_apps:
        print("\n  Aperçu des 3 premières apps :")
        for a in all_apps[:3]:
            print(f"    • {a['name']} — Note: {a['rating']} — Installs: {a['installs']}")
 
    if all_reviews_data:
        print("\n  Aperçu du premier avis :")
        r = all_reviews_data[0]
        print(f"    App     : {r['app_name']}")
        print(f"    Note    : {r['rating']}/5")
        print(f"    Contenu : {str(r['content'])[:120]}...")
 
 
if __name__ == "__main__":
    main()
 