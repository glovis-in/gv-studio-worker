"""Cloudflare Workers AI का आज/कल का खर्च (neurons), मॉडल-वार — सिर्फ़ पढ़ना, कोई AI नहीं चलता।"""
import os, json, datetime, requests
A, T = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
now = datetime.datetime.utcnow()
start = (now - datetime.timedelta(hours=34)).strftime("%Y-%m-%dT%H:00:00Z")
q = """query($a:String!,$s:Time!){viewer{accounts(filter:{accountTag:$a}){
 aiInferenceAdaptiveGroups(limit:500, filter:{datetime_geq:$s}, orderBy:[datetimeHour_ASC]){
  sum{totalNeurons} count dimensions{modelId datetimeHour}}}}}"""
r = requests.post("https://api.cloudflare.com/client/v4/graphql", headers={"Authorization": "Bearer " + T},
                  json={"query": q, "variables": {"a": A, "s": start}}, timeout=60)
print(r.status_code)
j = r.json()
print(json.dumps(j)[:1500])
if j.get("errors"):
    print(json.dumps(j["errors"])[:800])
rows = (((j.get("data") or {}).get("viewer") or {}).get("accounts") or [{}])[0].get("aiInferenceAdaptiveGroups") or []
by = {}
for x in rows:
    d = x["dimensions"]; h = d["datetimeHour"]
    print(h, d["modelId"], round(x["sum"]["totalNeurons"]), x["count"])
