"""Trace known VAL-06 cases. No new holdout, and no future value enters prediction."""
import json,sys
from restart_signal import P,E,verify,bdg,make,point,update
sys.path.insert(0,str(E/"LEBRE-V0.56-DIAG-05"))
from trace05 import snapshot
from run04 import core_without_m1
CASES={"gas:Wolf_office_Rochelle":14111,"gas:Lamb_education_Dolly":9819,
       "gas:Lamb_education_Bettye":8139,"gas:Lamb_industrial_Willard":6080}

def main():
    verify()
    result={}
    for ident,X,y,q,kw in bdg(CASES):
        t=CASES[ident]; S=make(X.shape[1],kw)
        a=[]
        for j in range(t+7):
            f=point(S,X[j])
            if j>=t:
                d=snapshot(S[1]);a.append(dict(k=j-t, truth=float(y[j]) if y[j]==y[j] else None,
                    predictions=f,core=core_without_m1(S[1]),
                    m1=d["m1w"],m2=d["m2w"],memory=d["clipped"],guard=S[2].weight("graded"),lags=d["lag"]))
            update(S,y[j],q[j])
        result[ident]=a
    (P/"cases.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()
