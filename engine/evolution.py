"""GIAN OS 2.0 — public project universe, milestones and engineering journal."""
import datetime as dt
import math
import urllib.parse
import xml.etree.ElementTree as ET
from functools import lru_cache

COLORS={"Dart":"#38bdf8","TypeScript":"#a78bfa","JavaScript":"#fbbf24","Python":"#2dd4bf","Java":"#fb7185","Kotlin":"#c084fc","Swift":"#fb923c"}

def compact(value,limit):
    value=" ".join(str(value or "").split())
    return value if len(value)<=limit else value[:limit-1]+"…"

def public_repos(request,user):
    url="https://api.github.com/users/"+urllib.parse.quote(user,safe="")+"/repos?type=owner&sort=updated&per_page=100"
    rows=[]
    for page in range(1,101):
        batch=request(url+"&page="+str(page),github=True)
        if not isinstance(batch,list):
            raise RuntimeError("Unexpected repository data")
        rows.extend(r for r in batch if r.get("private") is False and r.get("fork") is False and not r.get("archived") and r.get("owner",{}).get("login","").lower()==user.lower())
        if len(batch)<100:
            return rows
    raise RuntimeError("Repository pagination limit exceeded")

def external_prs(items,user):
    return [p for p in items if p["repository_url"].split("/repos/")[-1].split("/")[0].lower()!=user.lower()]

def universe(rows,frame,text,rect):
    # Deterministic constellation, not invented star ratings. Nodes are actual public repositories.
    featured=sorted(rows,key=lambda r:(r.get("stargazers_count",0),r.get("pushed_at") or ""),reverse=True)[:12]
    body='<circle cx="500" cy="231" r="155" fill="none" stroke="#30435e" stroke-dasharray="3 7"/><circle cx="500" cy="231" r="85" fill="none" stroke="#253d59"/>'
    for i,r in enumerate(featured):
        a=2*math.pi*i/max(1,len(featured))-math.pi/2
        x=500+365*math.cos(a)
        y=231+128*math.sin(a)
        color=COLORS.get(r.get("language"),"#94a3b8")
        body+=f'<path d="M500 231L{x:.1f} {y:.1f}" stroke="{color}" opacity=".28" stroke-dasharray="3 5"/>'
    for i,r in enumerate(featured):
        a=2*math.pi*i/max(1,len(featured))-math.pi/2
        x=500+365*math.cos(a)
        y=231+128*math.sin(a)
        color=COLORS.get(r.get("language"),"#94a3b8")
        body+=rect(x-111,y-23,222,46,"#102139",color)
        body+=text(x,y-3,compact(r["name"],25),12,"#e6edf7","middle","bold")
        body+=text(x,y+13,f'{r.get("language") or "Other"} / {r.get("stargazers_count",0)} stars',10,color,"middle")
    body+='<circle cx="500" cy="231" r="58" fill="#142943" stroke="#38bdf8" stroke-width="2"/>'
    body+=text(500,223,len(rows),31,"#f1f5f9","middle","bold")+text(500,244,"PUBLIC PROJECTS",11,"#7dd3fc","middle")
    body+=text(30,407,"Active, owned public repositories · up to 12 ranked by stars, then recent push",12,"#9fb5d0")
    return frame("05 / PROJECT UNIVERSE","PUBLIC REPOSITORIES",428,body)

def vault(rows,prs,frame,text,rect):
    merged=sum(bool(p.get("pull_request",{}).get("merged_at")) for p in prs)
    data=[("PUBLIC PROJECTS",len(rows),"Owned · active · non-forks","#38bdf8"),("COMMUNITY STARS",sum(r.get("stargazers_count",0) for r in rows),"Across public projects","#fbbf24"),("EXTERNAL PRs",len(prs),"Public · other owners","#a78bfa"),("MERGED PRs",merged,"External public contributions","#2dd4bf")]
    body=""
    for i,(label,value,desc,color) in enumerate(data):
        x=30+237*i
        body+=rect(x,65,229,122)
        body+=text(x+14,88,label,12,color,weight="bold")
        body+=text(x+14,132,f"{value:,}",35,"#f1f5f9",weight="bold")
        body+=text(x+14,164,desc,11,"#9fb5d0")
    body+=text(30,211,"Verified engineering metrics · not official GitHub achievement badges",12,"#9fb5d0")
    return frame("06 / ACHIEVEMENT VAULT","GITHUB API",230,body)

def journal(prs,frame,text,rect):
    rows=sorted(prs,key=lambda p:p.get("updated_at") or "",reverse=True)[:5]
    body=""
    if not rows:
        body+=text(30,95,"No public external pull requests found.",17,"#9fb5d0")
    for i,p in enumerate(rows):
        y=65+i*63
        repo=p["repository_url"].split("/repos/")[-1]
        merged=bool(p.get("pull_request",{}).get("merged_at"))
        state="MERGED" if merged else "OPEN" if p.get("state")=="open" else "CLOSED"
        color={"MERGED":"#2dd4bf","OPEN":"#fbbf24","CLOSED":"#94a3b8"}[state]
        body+=rect(30,y,940,54)
        body+=text(45,y+19,compact(repo+" #"+str(p["number"]),65),12,"#7dd3fc",weight="bold")
        body+=text(45,y+39,compact(p["title"],95),15)
        body+=text(955,y+19,state,12,color,"end","bold")
        body+=text(955,y+39,(p.get("updated_at") or "")[:10],11,"#9fb5d0","end")
    return frame("07 / ENGINEERING JOURNAL","RECENT EXTERNAL PR ACTIVITY",max(125,78+63*len(rows)),body)

def timeline(rows,frame,text,rect):
    years={}
    for row in rows:
        year=(row.get("created_at") or "")[:4]
        if year.isdigit():
            years[year]=years.get(year,0)+1
    values=sorted(years.items())[-8:]
    body=""
    if not values:
        body+=text(30,100,"No dated public repositories available.",16,"#9fb5d0")
    else:
        peak=max(n for _,n in values)
        width=940/len(values)
        for i,(year,n) in enumerate(values):
            x=30+width*(i+.5)
            h=100*n/peak
            body+=rect(x-min(40,width/3),180-h,min(80,width*2/3),h,"#155e83","#38bdf8")
            body+=text(x,170-h,n,16,"#e6edf7","middle","bold")
            body+=text(x,203,year,14,"#7dd3fc","middle","bold")
        body+='<path d="M30 180H970" stroke="#3e5977"/>'
    body+=text(30,228,"Creation year of currently active public repositories · not an employment timeline",12,"#9fb5d0")
    return frame("08 / ENGINEERING TIMELINE","PUBLIC PROJECT HISTORY",247,body)

def modules(request,user,get_prs,frame,text,rect):
    repos=lru_cache(maxsize=1)(lambda:public_repos(request,user))
    prs=lru_cache(maxsize=1)(lambda:external_prs(get_prs(),user))
    return [
        ("project-universe.svg",lambda:universe(repos(),frame,text,rect)),
        ("achievement-vault.svg",lambda:vault(repos(),prs(),frame,text,rect)),
        ("engineering-journal.svg",lambda:journal(prs(),frame,text,rect)),
        ("engineering-timeline.svg",lambda:timeline(repos(),frame,text,rect)),
    ]

def validate(frame,text,rect):
    sample=[{"name":"sample & test","language":"Dart","stargazers_count":2,"created_at":"2025-01-01","pushed_at":"2026-01-01"}]
    pr=[{"repository_url":"https://api.github.com/repos/flutter/flutter","number":1,"title":"Fix <widget>","state":"closed","pull_request":{"merged_at":"2026-01-01"},"updated_at":"2026-01-01"}]
    for result in [universe(sample,frame,text,rect),vault(sample,pr,frame,text,rect),journal(pr,frame,text,rect),timeline(sample,frame,text,rect),universe([],frame,text,rect),journal([],frame,text,rect),timeline([],frame,text,rect)]:
        ET.fromstring(result)
    assert len(external_prs(pr,"GianSandoval5"))==1
    assert "Fix &lt;widget&gt;" in journal(pr,frame,text,rect)
