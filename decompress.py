import os, json, requests
from dotenv import load_dotenv

load_dotenv()

API_KEY        = os.environ["AIRTABLE_API_KEY"]
BASE_ID        = os.environ["BASE_ID"]
APPL_TABLE_ID  = os.environ["APPLICANTS_TABLE"]
PD_TABLE_ID    = os.environ["PERSONAL_TABLE"]
WORK_TABLE_ID  = os.environ["WORK_TABLE"]
SAL_TABLE_ID   = os.environ["SALARY_TABLE"]

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def list_records(table_id, filter_formula=None):
    url = f"https://api.airtable.com/v0/{BASE_ID}/{table_id}"
    params = {}
    if filter_formula:
        params["filterByFormula"] = filter_formula
    resp = requests.get(url, headers=HEADERS, params=params)
    resp.raise_for_status()
    return resp.json().get("records", [])

def delete_records(table_id, record_ids):
    url = f"https://api.airtable.com/v0/{BASE_ID}/{table_id}"
    chunks = [record_ids[i:i+10] for i in range(0, len(record_ids), 10)]
    for chunk in chunks:
        resp = requests.delete(url, headers=HEADERS, json={"records": chunk})
        resp.raise_for_status()

def upsert_personal(app_rec_id, personal_data):
    linked = list_records(PD_TABLE_ID, f"FIND('{app_rec_id}', ARRAYJOIN({{Applicant ID}}))")
    if linked:
        rec_id = linked[0]["id"]
        fields = {
            "Full Name": personal_data["name"],
            "Email":     personal_data["email"],
            "Location":  personal_data["location"],
            "LinkedIn":  personal_data["linkedIn"]
        }
        requests.patch(
            f"https://api.airtable.com/v0/{BASE_ID}/{PD_TABLE_ID}/{rec_id}",
            headers=HEADERS,
            json={"fields": fields}
        ).raise_for_status()
        return rec_id
    else:
        payload = {
            "fields": {
                **{
                    "Full Name": personal_data["name"],
                    "Email":     personal_data["email"],
                    "Location":  personal_data["location"],
                    "LinkedIn":  personal_data["linkedIn"]
                },
                "Applicant ID": [app_rec_id]
            }
        }
        resp = requests.post(
            f"https://api.airtable.com/v0/{BASE_ID}/{PD_TABLE_ID}",
            headers=HEADERS,
            json=payload
        )
        resp.raise_for_status()
        return resp.json()["id"]

def upsert_salary(app_rec_id, salary_data):
    linked = list_records(SAL_TABLE_ID, f"FIND('{app_rec_id}', ARRAYJOIN({{Applicant ID}}))")
    if linked:
        rec_id = linked[0]["id"]
        fields = {
            "Preferred Rate": salary_data["rate"],
            "Minimum Rate":   salary_data.get("minimumRate", salary_data["rate"]),
            "Currency":       salary_data["currency"],
            "Availability (hrs/wk)": salary_data["availability"]
        }
        requests.patch(
            f"https://api.airtable.com/v0/{BASE_ID}/{SAL_TABLE_ID}/{rec_id}",
            headers=HEADERS,
            json={"fields": fields}
        ).raise_for_status()
        return rec_id
    else:
        payload = {
            "fields": {
                **{
                    "Preferred Rate": salary_data["rate"],
                    "Minimum Rate":   salary_data.get("minimumRate", salary_data["rate"]),
                    "Currency":       salary_data["currency"],
                    "Availability (hrs/wk)": salary_data["availability"]
                },
                "Applicant ID": [app_rec_id]
            }
        }
        resp = requests.post(
            f"https://api.airtable.com/v0/{BASE_ID}/{SAL_TABLE_ID}",
            headers=HEADERS,
            json=payload
        )
        resp.raise_for_status()
        return resp.json()["id"]

def upsert_work(app_rec_id, exp_list):
    linked = list_records(WORK_TABLE_ID, f"FIND('{app_rec_id}', ARRAYJOIN({{Applicant ID}}))")
    if linked:
        delete_ids = [r["id"] for r in linked]
        delete_records(WORK_TABLE_ID, delete_ids)

    created_ids = []
    for exp in exp_list:
        payload = {
            "fields": {
                "Company":      exp["company"],
                "Title":        exp["title"],
                "Start":        exp["start"],
                "End":          exp["end"],
                "Technologies": exp["technologies"],
                "Applicant ID": [app_rec_id]
            }
        }
        resp = requests.post(
            f"https://api.airtable.com/v0/{BASE_ID}/{WORK_TABLE_ID}",
            headers=HEADERS,
            json=payload
        )
        resp.raise_for_status()
        created_ids.append(resp.json()["id"])
    return created_ids

def decompress_all():
    apps = list_records(APPL_TABLE_ID, "NOT({Compressed JSON} = '')")
    for app in apps:
        aid    = app["id"]
        data   = json.loads(app["fields"]["Compressed JSON"])

        pd_id   = upsert_personal(aid, data["personal"])
        sal_id  = upsert_salary(aid, data["salary"])
        work_ids= upsert_work(aid, data["experience"])

        print(f"→ Applicant {aid}: PD={pd_id}, SAL={sal_id}, WORK={len(work_ids)} records.")

if __name__ == "__main__":
    decompress_all()
