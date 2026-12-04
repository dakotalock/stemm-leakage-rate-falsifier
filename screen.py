"""Smallest compatible rate-change cap with ordered time and rate intervals."""
from fractions import Fraction as Q
import argparse
import json


def screen(observations):
    if not observations:
        raise ValueError("at least one observation required")
    A,B,L,U=[],[],[],[]
    labels=[]
    for i,row in enumerate(observations):
        a,b=map(Q,row["time"])
        l,u=map(Q,row["rate"])
        if a>b or not 0<=l<=u:
            raise ValueError("reversed time band or invalid nonnegative rate band")
        A.append(a)
        B.append(b)
        L.append(l)
        U.append(u)
        labels.append(row.get("label",str(i)))
    n=len(A)
    g=[[max(Q(0),L[i]-U[j],L[j]-U[i]) for j in range(n)] for i in range(n)]
    best=Q(0)
    cert=None
    for i in range(n):
        d={i:Q(0)}
        pred={}
        for j in range(i+1,n):
            k=max(range(i,j),key=lambda k:d[k]+g[k][j])
            d[j]=d[k]+g[k][j]
            pred[j]=k
            span=B[j]-A[i]
            if span<0:
                return dict(status="inconsistent_order",start=labels[i],end=labels[j])
            if not span and d[j]:
                return dict(status="no_finite_cap",start=labels[i],end=labels[j],
                            required_rate_travel=d[j])
            if span and d[j]/span>best:
                best=d[j]/span
                path=[j]
                while path[-1]!=i:
                    path.append(pred[path[-1]])
                cert=dict(path=[labels[k] for k in reversed(path)],
                          required_rate_travel=d[j],available_time=span)
    t=[]
    for j in range(n):
        t.append(max([A[j]]+[t[i]+(g[i][j]/best if best else 0) for i in range(j)]))
    y=[max(L[i]-best*abs(ti-t[j]) for i,ti in enumerate(t)) for j in range(n)]
    return dict(status="bounded_below",minimum_compatible_cap=best,certificate=cert,
                witness=[dict(label=l,time=a,rate=b) for l,a,b in zip(labels,t,y)])


def scenarios(data):
    out={}
    rows=data["observations"]
    for name,s in data["scenarios"].items():
        scale=Q(s["reported_error_multiplier"])
        if scale<0:
            raise ValueError("nonnegative error multiplier required")
        times=s["time_windows"]
        if len(times)!=len(rows):
            raise ValueError("need one time window per observation")
        obs=[]
        for r,t in zip(rows,times):
            c,e=Q(r["rate"]),Q(r["reported_plusminus"])
            obs.append(dict(label=r["label"],time=t,rate=[max(0,c-scale*e),c+scale*e]))
        out[name]=screen(obs)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_path")
    a=p.parse_args()
    try:
        with open(a.json_path,encoding="utf-8") as f:
            s=json.load(f,parse_float=Q)
        print(json.dumps(scenarios(s),default=str,indent=2))
    except (TypeError,ValueError,KeyError,ZeroDivisionError,OSError) as e:
        p.error(str(e))


if __name__=="__main__":
    main()
