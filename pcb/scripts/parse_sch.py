import json,re,sys
def parse(path):
    d=json.load(open(path))
    wires=[];labels={}
    libs=[]
    for s in d['shape']:
        t=s.split('~')[0]
        if t=='W':
            pts=list(map(float,s.split('~')[1].split()))
            wires.append(((pts[0],pts[1]),(pts[-2],pts[-1])))
        elif t=='N':
            f=s.split('~'); labels[(float(f[1]),float(f[2]))]=f[5]
        elif t=='LIB':
            parts=s.split('#@$'); h=parts[0].split('~')
            a=h[3]; kv=dict(zip(a.split('`')[0::2],a.split('`')[1::2]))
            ref=''; pins=[]
            for p in parts[1:]:
                if p.startswith('T~P~'): ref=p.split('~')[12]
                if p.startswith('P~'):
                    seg=p.split('^^'); f=seg[0].split('~'); xy=seg[1].split('~')
                    pins.append((f[3],float(xy[0]),float(xy[1])))
            libs.append(dict(ref=ref,kv=kv,head=h,pins=pins,raw=s))
    def net_at(pt):
        if pt in labels: return labels[pt]
        for a,b in wires:
            if a==pt and b in labels: return labels[b]
            if b==pt and a in labels: return labels[a]
        return None
    for L in libs:
        L['nets']={n:net_at((x,y)) for n,x,y in L['pins']}
    return libs
if __name__=='__main__':
    libs=parse(sys.argv[1])
    for L in libs:
        print(L['ref'],L['kv'].get('Supplier Part'),L['nets'])
