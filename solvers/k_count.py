import k_regions as K, k_more as M
if __name__=="__main__":
    for a in (("bridge+dots","atmost1","equal-apart"),("bridge-cross","atmost1","equal-apart")):
        _,how,n,_=M.tight(a,limit=500,budget=90); print(a,how,n,flush=True)
    for a in (("knight",True,"rect"),("knight",True,"equal-apart")):
        how,s=K.solve(*a,budget=90,limit=500); print(a,how,len(s),flush=True)
