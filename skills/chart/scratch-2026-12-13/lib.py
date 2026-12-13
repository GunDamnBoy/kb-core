import csv,os
S=os.path.expanduser('~/chart-of-the-day/data/series/')
def load(i):
    f=S+i.replace('^','_')+'.csv'
    out=[]
    for r in csv.DictReader(l for l in open(f) if not l.startswith('#')):
        try: out.append((r['date'],float(r['value'])))
        except: pass
    return out
def at(s,d):
    v=None
    for dd,x in s:
        if dd<=d: v=(dd,x)
    return v
