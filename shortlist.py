import os
import json
import requests
from geotext import GeoText
from dotenv import load_dotenv

load_dotenv()

API_KEY        = os.environ["AIRTABLE_API_KEY"]
BASE_ID        = os.environ["BASE_ID"]           
APPL_TABLE_ID  = os.environ["APPLICANTS_TABLE"]  
SHORT_TABLE_ID = os.environ["SHORTLIST_TABLE"]   

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type":  "application/json",
}
API_URL = f"https://api.airtable.com/v0/{BASE_ID}"

ALLOWED_COUNTRIES = {
    "united states", "usa",
    "canada",
    "united kingdom", "uk", "britain",
    "germany", "deutschland",
    "india"
}


def list_candidates_to_shortlist():
    """Fetch Applicants with JSON filled and not yet shortlisted."""
    formula = "AND(NOT({Compressed JSON} = ''), {Shortlist Status} != 'Shortlisted')"
    resp = requests.get(
        f"{API_URL}/{APPL_TABLE_ID}",
        headers=HEADERS,
        params={"filterByFormula": formula, "pageSize": 100}
    )
    resp.raise_for_status()
    return resp.json().get("records", [])


def location_ok(raw_location: str) -> bool:
    """
    Use GeoText to extract country mentions and check against allowed list.
    If none found, fallback to last segment after comma.
    """
    gt = GeoText(raw_location)
    countries = {c.lower() for c in gt.country_mentions}

    if countries & ALLOWED_COUNTRIES:
        return True

    last = raw_location.split(",")[-1].strip().lower()
    return last in ALLOWED_COUNTRIES


def evaluate_candidate(comp_json: str):
    """
    Return (should_shortlist: bool, reason: str) based on rules:
      • ≥4 yrs exp OR Tier-1 company
      • rate ≤100 & availability ≥20
      • location in allowed countries
    """
    data       = json.loads(comp_json)
    personal   = data["personal"]
    experience = data["experience"]
    salary     = data["salary"]

    total_years = 0.0
    for exp in experience:
        s = exp.get("start","").split("-")
        e = exp.get("end","").split("-")
        if len(s)==3 and len(e)==3:
            y1,m1,d1 = map(int, s)
            y2,m2,d2 = map(int, e)
            total_years += (y2 + m2/12 + d2/365) - (y1 + m1/12 + d1/365)
    years_ok = total_years >= 4

    tier1 = {"google","meta","openai"}
    worked_tier1 = any(exp.get("company","").lower() in tier1 for exp in experience)
    exp_ok = years_ok or worked_tier1

    comp_ok = (salary.get("rate",999) <= 100) and (salary.get("availability",0) >= 20)

    loc_ok = location_ok(personal.get("location",""))

    should = exp_ok and comp_ok and loc_ok

    flags = [
        "Exp ✓" if exp_ok else "Exp ✗",
        "Comp ✓" if comp_ok else "Comp ✗",
        "Loc ✓" if loc_ok else "Loc ✗",
    ]
    return should, "; ".join(flags)


def create_shortlist_record(app_rec, reason: str):
    """Create a record in Shortlisted Leads linking back to the applicant."""
    payload = {
        "records": [{
            "fields": {
                "Applicant":       [app_rec["id"]],
                "Compressed JSON": app_rec["fields"]["Compressed JSON"],
                "Score Reason":    reason
            }
        }]
    }
    resp = requests.post(
        f"{API_URL}/{SHORT_TABLE_ID}",
        headers=HEADERS,
        json=payload
    )
    resp.raise_for_status()
    return resp.json()["records"][0]["id"]


def mark_as_shortlisted(app_rec_id: str):
    """Update the Applicant’s Shortlist Status to prevent re-processing."""
    resp = requests.patch(
        f"{API_URL}/{APPL_TABLE_ID}/{app_rec_id}",
        headers=HEADERS,
        json={"fields": {"Shortlist Status": "Shortlisted"}}
    )
    resp.raise_for_status()


def run_shortlist():
    candidates = list_candidates_to_shortlist()
    print(f"Found {len(candidates)} candidate(s) to evaluate.")
    for app in candidates:
        comp_json = app["fields"].get("Compressed JSON","")
        ok, reason = evaluate_candidate(comp_json)
        if ok:
            lead_id = create_shortlist_record(app, reason)
            mark_as_shortlisted(app["id"])
            print(f"→ Shortlisted {app['id']} as lead {lead_id}: {reason}")
        else:
            print(f"→ Skipped {app['id']}: {reason}")


if __name__ == "__main__":
    run_shortlist()
