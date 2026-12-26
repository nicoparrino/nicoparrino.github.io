# Generates the contour watermarks and the vegetation layer used by the site (static/img).
import numpy as np, math, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else '../static/img'
def hs(i,j,sd):
    t=np.sin(i*127.1+j*311.7+sd*74.7)*43758.5453; return t-np.floor(t)
def vn(x,y,sd):
    i=np.floor(x); j=np.floor(y); u=x-i; v=y-j; su=u*u*(3-2*u); sv=v*v*(3-2*v)
    a=hs(i,j,sd); b=hs(i+1,j,sd); c=hs(i,j+1,sd); d=hs(i+1,j+1,sd)
    return a+(b-a)*su+(c-a)*sv+(a-b-c+d)*su*sv
land=lambda sd:(lambda x,y:70*vn(x/280,y/280,sd)+30*vn(x/120,y/120,sd+3)+10*vn(x/50,y/50,sd+7)+y*0.02)
def coast(sd):
    def f(x,y):
        w=np.clip((y-140)/320,0,1); return y*0.11+w*(13*vn(x/170,y/55,sd)+5*vn(x/70,y/28,sd+2))
    return f
E=[[],[(3,2)],[(2,1)],[(3,1)],[(0,1)],[(0,1),(3,2)],[(0,2)],[(3,0)],[(3,0)],[(0,2)],[(0,3),(1,2)],[(0,1)],[(3,1)],[(1,2)],[(3,2)],[]]
def iso(F,W,H,dz,g=10):
    xs=np.arange(0,W+g,g); ys=np.arange(0,H+g,g); X,Y=np.meshgrid(xs,ys); V=F(X,Y)
    mi=[];ma=[]
    A=V[:-1,:-1];B=V[:-1,1:];C=V[1:,1:];D=V[1:,:-1]
    for k in range(int(math.ceil(V.min()/dz)),int(V.max()//dz)+1):
        z=k*dz; ID=(A>z)*8+(B>z)*4+(C>z)*2+(D>z)*1; d=[]
        for j,i in zip(*np.nonzero((ID>0)&(ID<15))):
            a,b,c,dd=A[j,i],B[j,i],C[j,i],D[j,i]; x0=i*g;y0=j*g
            P=lambda e:(x0+g*(z-a)/(b-a),y0) if e==0 else (x0+g,y0+g*(z-b)/(c-b)) if e==1 else (x0+g*(z-dd)/(c-dd),y0+g) if e==2 else (x0,y0+g*(z-a)/(dd-a))
            for e1,e2 in E[ID[j,i]]:
                p,q=P(e1),P(e2); d.append('M%.0f %.0fL%.0f %.0f'%(p[0],p[1],q[0],q[1]))
        (ma if k%5==0 else mi).append(''.join(d))
    return ''.join(mi),''.join(ma)
def svg_lines(name,F,W,H,dz,col):
    mi,ma=iso(F,W,H,dz)
    s=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMin slice">'%(W,H)+
       '<path fill="none" stroke="%s" stroke-opacity="0.15" stroke-width="0.7" d="%s"/>'%(col,mi)+
       '<path fill="none" stroke="%s" stroke-opacity="0.26" stroke-width="1.1" d="%s"/></svg>'%(col,ma))
    open('%s/%s'%(OUT,name),'w').write(s); print(name,len(s))
for suf,W in (('',1440),('-phone',390)):
    svg_lines('contours-coast%s.svg'%suf,coast(1.3),W,2400,6,'#8C7450')
    svg_lines('contours-125%s.svg'%suf,land(3.4),W,2400,7,'#8C7450')
    svg_lines('contours-230%s.svg'%suf,land(5.5),W,2400,7,'#8C7450')
    svg_lines('contours-woods%s.svg'%suf,land(9.2),W,2400,7,'#7D8559')
# vegetation: grass on the dunes, then umbrella pines, palms and mangroves
def veg(name,W,VH):
    n=[0]
    def rnd():
        n[0]+=1; t=math.sin(n[0]*91.7+3.1)*43758.5453; return t-math.floor(t)
    el=lambda x,y,rx,ry:'M%.1f %.1fa%.1f %.1f 0 1 0 %.1f 0a%.1f %.1f 0 1 0 %.1f 0'%(x-rx,y,rx,ry,2*rx,rx,ry,-2*rx)
    gr=pi=li=pa=ma=ro=tr=''; T=[]
    for q in range(round(W*VH/700)):
        x=rnd()*W; y=rnd()*VH; p=y/VH
        if p<0.5:
            if rnd()<0.08+p*0.6:
                h=4+rnd()*4; gr+='M%d %dL%d %dL%d %d'%(x-3,y,x,y-h,x+3,y)
            continue
        if rnd()<(p-0.45)*1.3: T.append((x,y,p))
    for x,y,p in sorted(T,key=lambda t:t[1]):
        s1=0.7+p*0.6
        kind=rnd()
        if kind<0.5: # umbrella pine
            w=(16+rnd()*14)*s1; h=w*0.32; ty=y-h*0.4
            tr+='M%.1f %.1fL%.1f %.1f'%(x,y+w*0.55,x+(rnd()-0.5)*6,ty)
            for k in range(4): pi+=el(x+(rnd()-0.5)*w*1.1,ty-h*0.3+(rnd()-0.5)*h*0.8,w*(0.35+rnd()*0.25),h*(0.55+rnd()*0.3))
            li+=el(x-w*0.15,ty-h*0.55,w*0.35,h*0.3)
        elif kind<0.75: # palm: leaning trunk, drooping fronds
            h=(26+rnd()*12)*s1; r=h*0.42; b=y+h*0.4; cx=x+(rnd()-0.5)*h*0.4; cy=b-h
            tr+='M%.1f %.1fQ%.1f %.1f %.1f %.1f'%(x,b,x,b-h*0.6,cx,cy)
            for a in (-1,-0.8,-0.45,0.1,0.5,0.85,1):
                tx=cx+a*r; ty=cy+r*(1.5*abs(a)**3-0.75)*(0.85+rnd()*0.3); mx=cx+a*r*0.6; my=min(cy,ty)-r*0.3
                pa+='M%.1f %.1fQ%.1f %.1f %.1f %.1fQ%.1f %.1f %.1f %.1fZ'%(cx,cy,mx,my,tx,ty,mx,my+r*0.36,cx,cy)
        else: # mangrove: low dense crown on arching prop roots
            w=(18+rnd()*10)*s1; h=w*0.42; b=y+w*0.5
            for a in (-0.5,-0.3,-0.12,0.12,0.3,0.5): ro+='M%.1f %.1fQ%.1f %.1f %.1f %.1f'%(x+a*w*0.2,y,x+a*w*0.95,y+w*0.08,x+a*w,b)
            for k in range(5): ma+=el(x+(k-2)*w*0.2,y-h*(0.55-0.09*abs(k-2))+(rnd()-0.5)*h*0.2,w*0.24,h*(0.42+rnd()*0.16))
    s=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMax slice">'%(W,VH)+
       '<path fill="none" stroke="#6F8A55" stroke-opacity="0.28" stroke-linecap="round" d="%s"/>'%gr+
       '<path fill="none" stroke="#6B5A45" stroke-opacity="0.35" stroke-width="1.2" stroke-linecap="round" d="%s"/>'%tr+
       '<path fill="none" stroke="#6B5A45" stroke-opacity="0.45" stroke-width="0.9" stroke-linecap="round" d="%s"/>'%ro+
       '<path fill="#6F9A85" fill-opacity="0.5" d="%s"/><path fill="#5E7F4C" fill-opacity="0.38" d="%s"/><path fill="#A9C08A" fill-opacity="0.35" d="%s"/><path fill="#6C8B45" fill-opacity="0.6" d="%s"/></svg>'%(ma,pi,li,pa))
    open('%s/%s'%(OUT,name),'w').write(s); print(name,len(s))
veg('woods.svg',1440,460); veg('woods-phone.svg',390,380)
