"""GIAN OS: render public engineering signals as self-contained SVGs."""
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from functools import lru_cache
import evolution
import web_snapshot

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "gian-os"
USER = "GianSandoval5"
PACKAGES = [
    ("pub.dev", "screaming_architecture", "Architecture generator"),
    ("pub.dev", "modal_date_picker", "Cross-platform date picker"),
    ("pub.dev", "share_image_whatsapp", "Media sharing plugin"),
    ("pub.dev", "flutter_animated_bubble_background", "Animated UI component"),
    ("npm", "react-native-custom-keyboard-pro", "Custom keyboard"),
    ("npm", "react-native-sliver", "Scroll composition"),
]
TARGETS = [
    ("Flutter", "Flutter", ["flutter/flutter", "flutter/packages"]),
    ("Dart", "Dart", ["dart-lang/sdk"]),
    ("React Native", "React Native", ["facebook/react-native"]),
    ("Firebase", "Firebase", ["firebase/flutterfire", "firebase/firebase-js-sdk"]),
]
TOKEN = os.getenv("GH_TOKEN", "")

def request(url, payload=None, github=False):
    headers = {"User-Agent": "GIAN-OS-public-profile", "Accept": "application/json"}
    if github:
        headers["Accept"] = "application/vnd.github+json"
        if TOKEN:
            headers["Authorization"] = "Bearer " + TOKEN
    if payload is not None:
        headers["Content-Type"] = "application/json"
    data = json.dumps(payload).encode() if payload is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=20) as response:
        return json.load(response)

def text(x, y, value, size=14, color="#e6edf7", anchor="start", weight="normal"):
    return (f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{html.escape(str(value))}</text>')

def rect(x,y,w,h,fill="#101d30",stroke="#30435e"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}"/>'

def frame(title, subtitle, height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title">'
            f'<title id="title">{html.escape(title)}</title><rect x="1" y="1" width="998" height="{height-2}" rx="17" fill="#0b1424" stroke="#31445d"/>'
            + text(30,34,title,18,"#7dd3fc",weight="bold") + text(970,34,subtitle,12,"#9fb5d0","end")
            + '<path d="M30 50H970" stroke="#30435e"/>' + body + '</svg>\n')

def public_prs():
    query = f"author:{USER} is:pr is:public"
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": query, "sort":"updated","order":"desc","per_page":100})
    items = []
    for page in range(1,11):
        result = request(url + "&page=" + str(page), github=True)
        if result.get("incomplete_results"):
            raise RuntimeError("GitHub returned incomplete search results")
        batch = result["items"]
        items.extend(batch)
        if len(batch) < 100:
            break
    if len(items) < result["total_count"]:
        raise RuntimeError("PR search exceeds available results")
    return items

def mission(items):
    body = ""
    for i,(name,_,repos) in enumerate(TARGETS):
        relevant = [p for p in items if p["repository_url"].split("/repos/")[-1].lower() in repos]
        opened = sum(p["state"]=="open" for p in relevant)
        merged = sum(bool(p.get("pull_request",{}).get("merged_at")) for p in relevant)
        closed = sum(p["state"]=="closed" and not p.get("pull_request",{}).get("merged_at") for p in relevant)
        x = 30 + i*237
        body += rect(x,65,229,125)
        body += text(x+15,88,name,17,"#f1f5f9",weight="bold")
        for j,(label,value,color) in enumerate([("OPEN",opened,"#fbbf24"),("MERGED",merged,"#2dd4bf"),("CLOSED*",closed,"#9fb5d0")]):
            xx=x+40+j*74
            body += text(xx,128,value,27,color,"middle","bold")+text(xx,149,label,10,"#9fb5d0","middle")
        body += text(x+15,176,"Official repositories",11,"#829bb8")
    body += text(30,217,"*Closed without merge · selected official repositories · public pull requests only",12,"#9fb5d0")
    return frame("02 / OPEN SOURCE MISSION CONTROL","PUBLIC GITHUB DATA",237,body)

def calendar():
    if not TOKEN:
        raise RuntimeError("GH_TOKEN is required for GraphQL")
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    result=request("https://api.github.com/graphql",{"query":query,"variables":{"login":USER}},github=True)
    if result.get("errors"):
        raise RuntimeError("Contribution calendar unavailable")
    return result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def city(weeks):
    body = ""
    days=[d for week in weeks for d in week["contributionDays"]]
    if not days:
        raise RuntimeError("Empty calendar response")
    peak=max(d["contributionCount"] for d in days)
    # Back-to-front isometric columns. Heights are logarithmic so busy days remain readable.
    for w,week in enumerate(weeks):
        for d in week["contributionDays"]:
            row=(dt.date.fromisoformat(d["date"]).weekday()+1)%7
            n=d["contributionCount"]
            x=70+w*16-row*5
            y=128+row*11+w*.65
            h=0 if n==0 else 5+51*math.log1p(n)/math.log1p(max(peak,1))
            a=7
            body += f'<path d="M{x-a} {y}l7 -3.5 7 3.5 -7 3.5Z" fill="#20354d" stroke="#31445d" stroke-width=".5"/>'
            if n:
                body += f'<g><title>{html.escape(d["date"])}: {n} contributions</title><path d="M{x-a} {y}v{-h}l7 3.5v{h}Z" fill="#17608b"/><path d="M{x} {y+3.5}v{-h}l7 -3.5v{h}Z" fill="#234b78"/><path d="M{x-a} {y-h}l7 -3.5 7 3.5 -7 3.5Z" fill="#67e8f9"/></g>'
    body += text(30,272,"Every contribution builds something.",17,"#f1f5f9",weight="bold")
    body += text(970,272,f'{sum(d["contributionCount"] for d in days):,} contributions · {days[0]["date"]} to {days[-1]["date"]}',13,"#9fb5d0","end")
    body += text(30,294,"Height is logarithmic · contribution calendar may include anonymous counts according to GitHub settings.",11,"#9fb5d0")
    return frame("03 / CONTRIBUTION CITY","GITHUB CONTRIBUTION CALENDAR",314,body)

def package_data():
    rows=[]
    failures=0
    for registry,name,focus in PACKAGES:
        try:
            if registry=="pub.dev":
                result=request("https://pub.dev/api/packages/"+urllib.parse.quote(name,safe=""))
                version=result["latest"]["version"]
            else:
                result=request("https://registry.npmjs.org/"+urllib.parse.quote(name,safe="")+"/latest")
                version=result["version"]
            rows.append((registry,name,focus,str(version)))
        except Exception:
            failures+=1
            rows.append((registry,name,focus,"unavailable"))
    if failures == len(PACKAGES):
        raise RuntimeError("All package registry requests failed")
    return rows

def packages(rows):
    body=""
    for i,(registry,name,focus,version) in enumerate(rows):
        x=30+(i%2)*475
        y=65+(i//2)*89
        body+=rect(x,y,465,81)
        body+=text(x+13,y+20,registry.upper(),11,"#7dd3fc",weight="bold")
        body+=text(x+13,y+42,name,15,"#f1f5f9",weight="bold")
        body+=text(x+13,y+63,focus,12,"#9fb5d0")
        body+=text(x+452,y+20,("v"+version) if version!="unavailable" else "unavailable",12,"#2dd4bf" if version!="unavailable" else "#9fb5d0","end")
    return frame("04 / PACKAGE LAB","REGISTRY RELEASES",343,body)

def write(name,svg):
    ET.fromstring(svg)
    path=ASSETS/name
    if not path.exists() or path.read_text(encoding="utf-8")!=svg:
        path.write_text(svg,encoding="utf-8")

def validate():
    for path in ASSETS.glob("*.svg"):
        ET.parse(path)
    # Offline render smoke tests: no fixture data is ever written to public assets.
    for svg in (mission([]),city([{"contributionDays":[{"date":"2026-01-01","contributionCount":3}]}]),packages([("npm","test","fixture","1.0.0")])):
        ET.fromstring(svg)
    assert "MERGED" in mission([])
    evolution.validate(frame,text,rect)
    web_snapshot.validate()
    print("SVG validation and offline render checks passed")

def main():
    validate()
    if "--check" in sys.argv:
        return
    failures=[]
    prs=lru_cache(maxsize=1)(public_prs)
    weeks=lru_cache(maxsize=1)(calendar)
    registry=lru_cache(maxsize=1)(package_data)
    for name,generate in [
        ("mission-control.svg",lambda:mission(prs())),
        ("contribution-city.svg",lambda:city(weeks())),
        ("package-lab.svg",lambda:packages(registry())),
    ] + evolution.modules(request,USER,prs,frame,text,rect):
        try:
            write(name,generate())
            print("Updated",name)
        except Exception as error:
            # Never replace last known data with a fabricated zero or disclose tokens.
            print("Retained previous asset:",name,type(error).__name__)
            failures.append(name)
    failures.extend(web_snapshot.snapshot(ROOT / "web" / "data.json", {
        "projects":lambda:web_snapshot.project_rows(evolution.public_repos(request,USER)),
        "pull_requests":lambda:web_snapshot.pr_rows(prs(),USER),
        "days":lambda:web_snapshot.day_rows(weeks()),
        "packages":lambda:web_snapshot.package_rows(registry()),
    },USER))
    if failures:
        print("Unavailable sources:",", ".join(failures))
        sys.exit(2)

if __name__=="__main__":
    main()
