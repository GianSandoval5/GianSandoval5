"""Export only explicitly selected public fields for the web experience."""
import datetime as dt
import json
from pathlib import Path
import evolution

def snapshot(path, sources, user):
    try:
        old=json.loads(path.read_text(encoding="utf-8"))
    except (OSError,ValueError):
        old={}
    result={k:old[k] for k in ("projects","pull_requests","days","packages") if k in old}
    failed=[]
    for key,load in sources.items():
        try:
            result[key]=load()
        except Exception as exc:
            failed.append(key)
            print("Web snapshot retained:",key,type(exc).__name__)
    result["unavailable_sources"]=failed
    if any(k not in failed for k in sources):
        result["updated"]=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    elif "updated" in old:
        result["updated"]=old["updated"]
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return failed

def project_rows(rows):
    return [{"name":r["name"],"description":r.get("description") or "","language":r.get("language") or "","stars":r.get("stargazers_count",0),"updated":r.get("pushed_at") or "","url":r["html_url"]} for r in rows if r.get("private") is False and not r.get("fork") and not r.get("archived")]

def pr_rows(rows,user):
    return [{"title":p["title"],"repository":p["repository_url"].split("/repos/")[-1],"state":"MERGED" if p.get("pull_request",{}).get("merged_at") else p["state"].upper(),"updated":p.get("updated_at") or "","url":p["html_url"]} for p in evolution.external_prs(rows,user)]

def day_rows(weeks):
    return sorted([{"date":d["date"],"count":d["contributionCount"]} for w in weeks for d in w["contributionDays"]],key=lambda d:d["date"])

def package_rows(rows):
    return [{"registry":registry,"name":name,"version":version,"url":("https://pub.dev/packages/" if registry=="pub.dev" else "https://www.npmjs.com/package/")+name} for registry,name,focus,version in rows]

def validate():
    assert project_rows([{"private":True}])==[]
    assert day_rows([{"contributionDays":[{"date":"2026-01-01","contributionCount":3}]}])==[{"date":"2026-01-01","count":3}]
    assert package_rows([("npm","example","test","1.0")])[0]["url"]=="https://www.npmjs.com/package/example"
