import os, requests, json
from dotenv import load_dotenv

load_dotenv()

API_KEY      = os.environ["AIRTABLE_API_KEY"]
BASE_ID      = os.environ["BASE_ID"]
TABLE        = os.environ["APPLICANTS_TABLE"]
HEADERS      = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}
API_ENDPOINT = f"https://api.airtable.com/v0/{BASE_ID}/{TABLE}"

def fetch_applicants():
    filter = (
        'AND(NOT({Compressed JSON}), '
        '{Personal Details}, '
        "{Work Experience}, "
        '{Salary Preferences})'
    )
    params = {"filterByFormula": filter, "pageSize": 50}
    resp = requests.get(API_ENDPOINT, headers=HEADERS, params=params)
    resp.raise_for_status()
    return resp.json().get("records", [])

def fetch_linked(table_name, record_ids):
    url    = f"https://api.airtable.com/v0/{BASE_ID}/{table_name}"
    params = {"filterByFormula": "OR(" + ",".join(f"RECORD_ID()='{rid}'" for rid in record_ids) + ")"}
    resp   = requests.get(url, headers=HEADERS, params=params)
    resp.raise_for_status()
    return {r["id"]: r["fields"] for r in resp.json().get("records", [])}

def compress_all():
    applicants = fetch_applicants()
    for app in applicants:
        aid    = app["id"]
        fields = app["fields"]
        pd_ids   = fields["Personal Details"]
        exp_ids  = fields["Work Experience"]
        sal_ids  = fields["Salary Preferences"]

        pd_data   = fetch_linked("Personal Details",   pd_ids)[pd_ids[0]]
        exp_data  = list(fetch_linked("Work Experience", exp_ids).values())
        sal_data  = fetch_linked("Salary Preferences", sal_ids)[sal_ids[0]]

        payload = {
            "personal": {
                "name":     pd_data["Full Name"],
                "email":    pd_data["Email"],
                "location": pd_data["Location"],
                "linkedIn": pd_data["LinkedIn"],
            },
            "experience": [
                {
                    "company":      e["Company"],
                    "title":        e["Title"],
                    "start":        e["Start"],
                    "end":          e["End"],
                    "technologies": e["Technologies"],
                }
                for e in exp_data
            ],
            "salary": {
                "rate":         sal_data["Preferred Rate"],
                "currency":     sal_data["Currency"],
                "availability": sal_data["Availability (hrs/wk)"],
            }
        }

        update = {
            "records": [
                {
                    "id":    aid,
                    "fields": {"Compressed JSON": (json.dumps(payload))}
                }
            ]
        }
        r = requests.patch(API_ENDPOINT, json=update, headers=HEADERS)
        r.raise_for_status()
        print(f"✅ Compressed JSON for {aid}")

if __name__ == "__main__":
    compress_all()
