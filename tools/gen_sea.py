import numpy as np, sys
def hs(i,j,sd):
    t=np.sin(i*127.1+j*311.7+sd*74.7)*43758.5453; return t-np.floor(t)
def vn(x,y,sd):
    i=np.floor(x); j=np.floor(y); u=x-i; v=y-j; su=u*u*(3-2*u); sv=v*v*(3-2*v)
    a=hs(i,j,sd); b=hs(i+1,j,sd); c=hs(i,j+1,sd); d=hs(i+1,j+1,sd)
    return a+(b-a)*su+(c-a)*sv+(a-b-c+d)*su*sv
def elev(x,y,W,HH,sd=4.7):
    w=np.clip((HH-y)/260.0,0,1)
    ax=W*0.42+70*np.sin(y/110+sd)+30*np.sin(y/47)
    can=45*np.exp(-(x-ax)**2/2400)*np.clip((HH-y-60)/300.0,0,1)
    return (y-HH)*0.3 + w*(28*(vn(x/300,y/300,sd)-0.5)+10*(vn(x/110,y/110,sd+5)-0.5)) - can
E=[[],[(3,2)],[(2,1)],[(3,1)],[(0,1)],[(0,1),(3,2)],[(0,2)],[(3,0)],[(3,0)],[(0,2)],[(0,3),(1,2)],[(0,1)],[(3,1)],[(1,2)],[(3,2)],[]]
def build(W,HH,out):
    g=8; xs=np.arange(0,W+g,g); ys=np.arange(0,HH+g,g)
    X,Y=np.meshgrid(xs,ys); V=elev(X,Y,W,HH)
    dz=10; kmin=int(np.floor(V.min()/dz))
    lvls=[k*dz for k in range(-1,kmin-1,-1)]
    def lerp(a,b,t): return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
    hx=lambda c:'#%02X%02X%02X'%c
    shallow=(0xE6,0xF0,0xF2); deep=(0x8C,0xB7,0xC2)
    n=len(lvls); parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMax slice">'%(W,HH),'<rect width="%d" height="%d" fill="#EAF2F3"/>'%(W,HH)]
    # fills: region V<z (deeper), column scan from top
    for k,z in enumerate(lvls):
        t=min(1,(k+1)/max(1,n-1)); col=hx(lerp(shallow,deep,t**0.8))
        pts=[]
        for ci,x in enumerate(xs):
            colv=V[:,ci]; idx=np.argmax(colv>=z)
            if colv[idx]<z: yb=HH
            elif idx==0: yb=0
            else:
                a,b=colv[idx-1],colv[idx]; yb=ys[idx-1]+g*(z-a)/(b-a)
            pts.append('%d %d'%(x,round(yb)))
        parts.append('<path fill="%s" d="M0 0L%sL%d 0Z"/>'%(col,'L'.join(pts),xs[-1]))
    # lines
    mi=[];ma=[]
    ny,nx=V.shape
    for k,z in enumerate(lvls):
        d=[]
        A=V[:-1,:-1];B=V[:-1,1:];C=V[1:,1:];D=V[1:,:-1]
        ID=(A>z)*8+(B>z)*4+(C>z)*2+(D>z)*1
        jj,ii=np.nonzero((ID>0)&(ID<15))
        for j,i in zip(jj,ii):
            a,b,c,dd=A[j,i],B[j,i],C[j,i],D[j,i]; x0=i*g;y0=j*g
            def P(e):
                if e==0: return (x0+g*(z-a)/(b-a),y0)
                if e==1: return (x0+g,y0+g*(z-b)/(c-b))
                if e==2: return (x0+g*(z-dd)/(c-dd),y0+g)
                return (x0,y0+g*(z-a)/(dd-a))
            for e1,e2 in E[ID[j,i]]:
                p,q=P(e1),P(e2); d.append('M%.0f %.0fL%.0f %.0f'%(p[0],p[1],q[0],q[1]))
        (ma if (k+1)%5==0 else mi).append(''.join(d))
    parts.append('<path fill="none" stroke="#1F5558" stroke-opacity="0.16" stroke-width="0.8" stroke-linecap="round" d="%s"/>'%''.join(mi))
    parts.append('<path fill="none" stroke="#1F5558" stroke-opacity="0.3" stroke-width="1.2" stroke-linecap="round" d="%s"/>'%''.join(ma))
    parts.append('</svg>')
    open(out,'w').write('\n'.join(parts)); print(out,n,len('\n'.join(parts)))
import sys; O=sys.argv[1] if len(sys.argv)>1 else '../static/img'
build(1440,640,O+'/sea.svg'); build(390,920,O+'/sea-phone.svg')
