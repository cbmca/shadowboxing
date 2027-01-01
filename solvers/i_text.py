import sys,re,html,glob,os
order=[l.strip().strip('/').split('/')[-1].removesuffix('-index') for l in open(sys.argv[2])]
for s in order:
    f=f"{sys.argv[1]}/{s}.html"
    if not os.path.exists(f): print(f"## {s}: MISSING"); continue
    t=open(f,errors="ignore").read(); t=re.sub(r"(?s)<(script|style).*?</\1>","",t); t=html.unescape(re.sub(r"<[^>]+>"," ",t)); t=re.sub(r"\s+"," ",t)
    a=t.find("Current Puzzle Archive",t.find("CURRENT PUZZLE")); e=t.find("Who We Are")
    b=t[a+22:e if e>0 else None].strip()
    b=re.sub(r"^.*?: Puzzle (Show Solution )?","",b,count=1)
    print(f"## {s}: {b[:520]}")
