import re,sys
src,out=sys.argv[1],sys.argv[2]
BUDGET=int(sys.argv[3]) if len(sys.argv)>3 else 150
lines=open(src).read().split("\n")
def cells(l): return [c.strip() for c in l.strip().strip("|").split("|")]
def plain(c): return re.sub(r"[*`]|\]\([^)]*\)|\[","",c)
warn=[]
i=0
while i<len(lines):
    if re.match(r"^\|(\s*:?-+:?\s*\|)+\s*$",lines[i]) and i>0 and lines[i-1].startswith("|"):
        j=i+1; rows=[cells(lines[i-1])]
        while j<len(lines) and lines[j].startswith("|"): rows.append(cells(lines[j])); j+=1
        n=len(rows[0]); budget=BUDGET
        col=lambda k:[plain(r[k]) if k<len(r) else "" for r in rows]
        mn=[int(max([len(w) for c in col(k) for w in c.split()]+[3])*1.2)+4 for k in range(n)]
        want=[max(mn[k],min(60,max(len(c) for c in col(k)))) for k in range(n)]
        if sum(mn)>budget: warn.append((lines[i-1][:60],sum(mn),budget)); w=mn
        elif sum(want)<=budget: w=want
        else:
            extra=budget-sum(mn); tot=sum(want[k]-mn[k] for k in range(n)) or 1
            w=[mn[k]+int(extra*(want[k]-mn[k])/tot) for k in range(n)]
        lines[i]="|"+"|".join("-"*x for x in w)+"|"
        i=j
    else: i+=1
open(out,"w").write("\n".join(lines))
for x in warn: print("TOO WIDE:",x,file=sys.stderr)
