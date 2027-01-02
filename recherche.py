"""Recherche gratuite d'offres (Indeed Suisse + LinkedIn) avec JobSpy.
Écrit offres.json, lu ensuite par la page « Mes offres d'emploi »."""
import json, re, datetime as dt
import pandas as pd
from jobspy import scrape_jobs

TERMES = ["employé de commerce", "assistant administratif", "employé administratif",
          "secrétaire", "réceptionniste", "service clients", "collaborateur administratif",
          "vendeur", "caissier", "collaborateur de vente"]
LIEUX = ["Biel/Bienne, Switzerland", "Neuchâtel, Switzerland", "La Chaux-de-Fonds, Switzerland",
         "Saint-Imier, Switzerland", "Moutier, Switzerland",
         "Yverdon-les-Bains, Switzerland", "Lausanne, Switzerland",
         "Fribourg, Switzerland", "Bulle, Switzerland", "Bern, Switzerland",
         "Delémont, Switzerland", "Tramelan, Switzerland", "Le Locle, Switzerland"]
EXCLURE = re.compile(r"apprenti|lehrling|lernende|stagiaire|praktik|stage\b|internship|senior|head of|directeur|director", re.I)

frames = []
for lieu in LIEUX:
    for terme in TERMES:
        try:
            df = scrape_jobs(site_name=["indeed", "linkedin"], search_term=terme, location=lieu,
                             distance=25, results_wanted=15, hours_old=72, country_indeed="Switzerland",
                             description_format="markdown")
            frames.append(df)
        except Exception as e:  # un site qui bloque ne casse pas tout
            print("erreur", lieu, terme, e)

offres = {}
if frames:
    tout = pd.concat(frames, ignore_index=True)
    for _, j in tout.iterrows():
        titre = str(j.get("title") or "").strip()
        ent = str(j.get("company") or "").strip()
        if not titre or not ent or EXCLURE.search(titre):
            continue
        cle = re.sub(r"\W+", "-", f"{ent}-{titre}".lower()).strip("-")[:90]
        if cle in offres:
            continue
        desc = str(j.get("description") or "")
        offres[cle] = {
            "id": f"{j.get('site')}-{cle}"[:120],
            "titre": titre, "entreprise": ent,
            "lieu": str(j.get("location") or "").split(",")[0].strip(),
            "url": str(j.get("job_url_direct") or j.get("job_url") or ""),
            "source": str(j.get("site") or ""),
            "publie_le": str(j.get("date_posted") or ""),
            "type": str(j.get("job_type") or ""),
            "extrait": re.sub(r"\s+", " ", desc)[:400],
        }

json.dump({"mis_a_jour": dt.datetime.utcnow().isoformat() + "Z", "offres": list(offres.values())},
          open("offres.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(offres), "offres")
