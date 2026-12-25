"""Katmanlardan 2D çizim: düz renk + değişken kalınlıkta mürekkep çizgisi. python murekkep.py [ad ...]
Katmanları katman/ klasöründen okur, saydam PNG'yi ../../2d/ klasörüne yazar. numpy, scipy ve Pillow ister."""
import sys,json,pathlib,numpy as np
from PIL import Image
from scipy import ndimage as nd
BURA=pathlib.Path(__file__).resolve().parent; CIKTI=BURA.parent.parent/'2d'
def oku(a,k): return np.asarray(Image.open(BURA/'katman'/f'{a}-{k}.png').convert('RGBA')).astype(np.float32)
def disk(m,r): return nd.distance_transform_edt(~m)<=r if m.any() else m
def yumusat(m,s): return nd.gaussian_filter(m.astype(np.float32),s)
def ciz(a,kucuk=2,kal=.66,cikti=None):
    c,z,n=oku(a,0),oku(a,1),oku(a,2); al=z[...,3]>127; H=c.shape[0]; u=H/3000*kal
    dz=(z[...,0]+z[...,1]/255)/255*2.4; dz=np.where(al,dz,9.); kim=np.round(z[...,2]/255*20).astype(int); N=n[...,:3]/127.5-1
    E=np.zeros(al.shape,np.float32); K=np.zeros_like(E); F=np.zeros_like(E)
    for ax in (0,1):
        d1=np.diff(dz,axis=ax); a0=np.take(al,range(al.shape[ax]-1),ax)&np.take(al,range(1,al.shape[ax]),ax)
        # derinlik sıçraması: eğimin devamı değilse çizgi
        ic=lambda s: tuple(slice(None) if q!=ax else s for q in (0,1))
        e=np.abs(np.roll(dz,-3,ax)+np.roll(dz,3,ax)-2*dz); e[~al]=0; E=np.maximum(E,np.where(e<4,e,0))
        k=np.zeros_like(E); k[ic(slice(0,-1))]=(np.diff(kim,axis=ax)!=0)&a0; K=np.maximum(K,k)
        q=np.zeros_like(E); q[ic(slice(2,-2))]=1-np.clip((np.take(N,range(4,N.shape[ax]),ax)*np.take(N,range(0,N.shape[ax]-4),ax)).sum(-1),-1,1); q[~al]=0; F=np.maximum(F,q)
    ic=nd.binary_erosion(al,iterations=4); dis=al&~nd.binary_erosion(al,iterations=1)
    sac=kim==9; ten=kim==6
    buyuk=(E>.035)&ic; orta=((E>.012)&ic&~sac)|((E>.016)&ic&sac)|((K>0)&ic); ince=(F>np.where(sac,.55,np.where(ten,.75,.38)))&ic
    # açık renkli ince şerit (bağcık, fermuar, ip): kenar çizgisi atılmaz
    par=rgbh=c[...,:3].max(-1); ac=nd.white_tophat(par,size=int(15*u)|1)>45; ac=disk(ac,2.5*u); orta&=~(ac&~sac&~ten); ince&=~ac
    def temiz(m,s):
        l,k=nd.label(m,np.ones((3,3))); 
        if not k: return m
        b=np.bincount(l.ravel()); b[0]=0; return b[l]>=s*u*u
    buyuk,orta,ince=temiz(buyuk,60),temiz(orta,60),temiz(ince,140)
    L=np.maximum.reduce([yumusat(disk(dis,5.2*u),1.6*u),yumusat(disk(nd.binary_erosion(disk(buyuk,3*u),iterations=max(1,int(2*u))),2.1*u),1.3*u),yumusat(disk(nd.binary_erosion(disk(orta,3*u),iterations=max(1,int(2*u))),.9*u),1.1*u),yumusat(ince,.9*u)*1.0])
    # saçta çizgi daha ince: uçlar akıcı kalır
    sb=yumusat(disk(sac,4*u),2*u); Ls=np.maximum.reduce([yumusat(disk(dis,2.6*u),1.2*u),yumusat(disk(nd.binary_erosion(disk((buyuk|orta)&sac,3*u),iterations=max(1,int(2*u))),.6*u),.9*u)*.9,yumusat(ince,.9*u)*.9]); L=L*(1-sb)+Ls*sb
    L=np.clip((L-.36)/.22,0,1)
    # çizgiden ince sivri uçlar (saç) çizgiye boğulmaz: kendi rengiyle kalır
    ucl=al&(sac|disk(sac&dis,3*u))&~disk(nd.distance_transform_edt(al)>5.5*u,6.5*u); L=np.where(yumusat(ucl,1.2*u)>.30,L*(1-.80*np.clip(yumusat(ucl,1.2*u)*1.6,0,1)),L)
    A=np.maximum(al.astype(np.float32),L)
    rgb=c[...,:3].copy(); doldur=nd.distance_transform_edt(~al,return_distances=False,return_indices=True); rgb=rgb[doldur[0],doldur[1]]
    koyu=nd.uniform_filter(rgb,(int(9*u)|1,int(9*u)|1,1)); ren=koyu*np.array([.26,.17,.24])+np.array([14,7,16]); dk=(yumusat(disk(dis,9*u),2*u)*(1-.55*sb))[...,None]; isik=nd.maximum_filter(koyu.max(-1),int(7*u)|1)[...,None]; kk=np.clip((62-isik)/16,0,1); ren=ren*(1-kk)+(koyu*1.35+np.array([34,32,46]))*kk; ren=ren*(1-dk)+np.array([26,18,30])*dk
    rgb=rgb*(1-L[...,None])+ren*L[...,None]
    o=np.dstack([rgb*A[...,None],A*255]); im=Image.fromarray(np.clip(o,0,255).astype(np.uint8),'RGBa').resize((c.shape[1]//kucuk,H//kucuk),Image.LANCZOS).convert('RGBA'); CIKTI.mkdir(exist_ok=True); im.save(cikti or CIKTI/f'{a}.png',optimize=True); return im
if __name__=='__main__':
    for a in sys.argv[1:] or [i['ad'] for i in json.loads((BURA/'isler.json').read_text('utf8'))]: ciz(a); print(a)
