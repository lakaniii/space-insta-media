"""The old astronaut gives its last breath to the empty new suit. as.py OUT W H SPP a:b:c | t t t"""
import os as _o;BASE=_o.environ['KIT'].replace('\\','/')

import sys;ARGV=sys.argv[1:];sys.argv=sys.argv[:1]
exec(open(BASE+'/kit.py').read().replace('(.05,.05,.05),(.34,.33,.32)','(.03,.028,.026),(.22,.20,.18)'))
N=336;C={};MS=np.load(D+'as_mesh.npz');GOLD=(1,.60,.20);AK=.118
SW=lambda t,a,f,p=0: a*np.sin(2*np.pi*f*t+p)
def nsm(P,k,sd):   # cheap smooth noise
    r=np.random.default_rng(sd);o=0
    for _ in range(7): d=r.normal(size=3);o=o+np.sin(P@d*k+r.uniform(0,6.3))
    return o/2.6
def flat(v,K):     # the empty suit sinks to the floor like cloth, world space
    if K<=0: return v
    v=v.copy();z=np.maximum(v[:,2],0);w=.020*nsm(v*[1,1,.3],16,3)+.012*nsm(v*[1,1,.3],37,4);v[:,2]=np.maximum(z*(1-K)+K*(.030+.30*z+w*np.clip(z/.08,.2,1)),.004);return v
def verts(o,P): o.data.vertices.foreach_set('co',np.asarray(P,np.float32).ravel());o.data.update()
def norms(o): n=np.zeros(len(o.data.vertices)*3,np.float32);o.data.vertex_normals.foreach_get('vector',n);return n.reshape(-1,3).astype(float)
def attr(o,n,v,ty='FLOAT_VECTOR'): me=o.data;a=me.attributes.get(n) or me.attributes.new(n,ty,'POINT');a.data.foreach_set('vector' if ty=='FLOAT_VECTOR' else 'value',np.asarray(v,np.float32).ravel())
def tube(pts,r,n=14):
    from scipy.interpolate import CubicSpline;pts=np.array(pts,float);c=CubicSpline(np.arange(len(pts)),pts)(np.linspace(0,len(pts)-1,60));T_=nr(np.gradient(c,axis=0));a=nr(np.cross(T_,[.3,.2,.93]));b=np.cross(T_,a);q=np.linspace(0,2*np.pi,n,endpoint=False);rr=r*(1+.10*np.sin(np.arange(60)*2.1))[:,None,None]
    P=(c[:,None]+rr*(a[:,None]*np.cos(q)[:,None]+b[:,None]*np.sin(q)[:,None])).reshape(-1,3);return P,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(59) for j in range(n)]
def torus(R_,r,n=72,m=16,sq=1.):   # axis x
    p=np.linspace(0,2*np.pi,n,endpoint=False);q=np.linspace(0,2*np.pi,m,endpoint=False);P=np.array([[r*np.sin(b)*sq,(R_+r*np.cos(b))*np.cos(a),(R_+r*np.cos(b))*np.sin(a)] for a in p for b in q]);return P,[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
def plain(n,c,ro,met=0.,dirt=0.):
    m,T=mat(n);b=T.n('ShaderNodeBsdfPrincipled');p=T.n('ShaderNodeTexCoord').outputs[3];T.l(T.mix(T.m('MULTIPLY',T.ss(T.noise(p,9,6,.68),.38,.62),dirt),c,(.05,.042,.036)),b.inputs['Base Color']);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=met;T.out(b);return m
def addglow(m,k=1.):   # light from inside the suit, attribute gw per vertex
    T=NT.__new__(NT);T.t=m.node_tree;ou=[n for n in T.t.nodes if n.type=='OUTPUT_MATERIAL'][0];s=ou.inputs[0].links[0].from_node;a=T.n('ShaderNodeAttribute',attribute_name='gw').outputs[2];p=T.n('ShaderNodeAttribute',attribute_name='c').outputs[1];e=T.n('ShaderNodeEmission');e.inputs[0].default_value=(1,.50,.13,1);T.l(T.m('MULTIPLY',a,T.m('ADD',.35,T.m('MULTIPLY',T.ss(T.noise(p,4.5,6,.62),.36,.66),1.1*k))),e.inputs[1]);x=T.add(s,e);T.t.links.new(x.outputs[0],ou.inputs[0])
# helmet: white shell with an opening, dark visor, rim
HR=.275;inv_=lambda d:(np.arctan2(d[:,1],d[:,0])/1.10)**2+((np.arcsin(np.clip(d[:,2],-1,1))-.03)/.70)**2
nu,nv=220,130;la=np.linspace(-np.pi/2,np.pi/2,nv);lo=np.linspace(-np.pi,np.pi,nu,endpoint=False);SP=np.stack([np.outer(np.cos(la),np.cos(lo)),np.outer(np.cos(la),np.sin(lo)),np.outer(np.sin(la),np.ones(nu))],-1).reshape(-1,3);SF=np.array([(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j) for i in range(nv-1) for j in range(nu)]);SHF=SF[inv_(nr(SP[SF].mean(1)))>1.]
a=np.linspace(0,2*np.pi,100,endpoint=False);rc=np.stack([np.cos(.70*np.sin(a)+.03)*np.cos(1.10*np.cos(a)),np.cos(.70*np.sin(a)+.03)*np.sin(1.10*np.cos(a)),np.sin(.70*np.sin(a)+.03)],1);rt=nr(np.roll(rc,-1,0)-np.roll(rc,1,0));rn=np.cross(rt,rc);q=np.linspace(0,2*np.pi,12,endpoint=False);RMP=np.concatenate([(c_*HR*1.002+.017*(c_*np.cos(q)[:,None]*.8+n_*np.sin(q)[:,None])) for c_,n_ in zip(rc,rn)]);RMF=[(i*12+j,((i+1)%100)*12+j,((i+1)%100)*12+(j+1)%12,i*12+(j+1)%12) for i in range(100) for j in range(12)]
def visor(n,old):
    m,T=mat(n);p=T.n('ShaderNodeTexCoord').outputs[3];b=T.n('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.012,.013,.018,1) if old else (.010,.016,.028,1);b.inputs['Specular IOR Level'].default_value=.7;V={k:T.val(k,0.) for k in 'GS'}
    T.l(T.m('ADD',.07,T.m('MULTIPLY',T.ss(T.noise(p,7,6,.7),.45,.7),.45)) if old else .05,b.inputs['Roughness'])
    mp=T.n('ShaderNodeVectorMath',operation='ADD');T.l(p,mp.inputs[0]);cb=T.n('ShaderNodeCombineXYZ');T.l(T.m('MULTIPLY',V['S'],.22),cb.inputs[1]);T.l(T.m('MULTIPLY',V['S'],-.35),cb.inputs[2]);T.l(cb.outputs[0],mp.inputs[1]);nn=T.noise(mp.outputs[0],2.2,5,.6,1.1)
    g=T.n('ShaderNodeNewGeometry');dt=T.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');T.l(g.outputs['Normal'],dt.inputs[0]);T.l(g.outputs['Incoming'],dt.inputs[1]);fc=T.m('POWER',T.m('ABSOLUTE',dt.outputs['Value'],0),1.5);d=T.m('MULTIPLY',fc,T.m('ADD',.25,T.m('MULTIPLY',T.ss(nn,.35,.68),1.3)));e=T.n('ShaderNodeEmission');T.l(T.mix(T.m('MULTIPLY',d,.75,0,True),(1,.36,.07),(1,.80,.45)),e.inputs[0]);em=T.m('MULTIPLY',d,V['G'])
    if old:
        w_=T.n('ShaderNodeVectorMath',operation='ADD');T.l(p,w_.inputs[0]);w_.inputs[1].default_value=(.31,.17,.4);v=T.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');T.l(w_.outputs[0],v.inputs['Vector']);v.inputs['Scale'].default_value=2.6;ck=T.m('MULTIPLY',T.m('SUBTRACT',1,T.ss(v.outputs[0],.004,.016)),T.ss(T.noise(p,1.6,2),.46,.56));em=T.m('ADD',em,T.m('MULTIPLY',ck,T.m('ADD',.22,T.m('MULTIPLY',V['G'],1.2))))
    T.l(em,e.inputs[1]);T.out(T.add(b,e));return m,V
XC=[c for c in(LB.A.P[:,0]/LB.A.SC,LB.LP[:,0])]
class Suit(Char):
    K=0.;S=0.
    def root(s,k,v,c,B): sd=(-1. if k=='n' else 1.)*s.f;return c+B@np.array([v[0],v[1]*sd,v[2]])
    def _set(s,o,v,mir):
        arm=o in(s.L['an'],s.L['af']);x=XC[0 if arm else 1]
        if not arm: a_=v[np.abs(x)<.03].mean(0);v=a_+(v-a_)*np.where(x>-.01,.42,1.)[:,None]      # the bare foot hides in the boot
        Char._set(s,o,v,mir);n=norms(o);x0=x.min();u=np.clip(x/x0,0,1);S=s.S
        z=np.clip(-x/(.05 if arm else .04),0,1);z=z*z*(3-2*z);k=(9 if arm else 8);fo=np.sin(2*np.pi*(u*k+.16*nsm(v,14,5)))*.6+.28*nsm(v,34,6);fo=fo*np.sin(np.pi*np.clip(u*1.05,0,1))**.5
        inf=(.013+(.040 if arm else .036)*z*(1-.55*S)+fo*z*(.0065+.005*S)-.055*np.clip((u-.80)/.2,0,1)**1.5);s.vv=flat(v+n*inf[:,None],s.K);Char._set(s,o,s.vv,mir)
    def dress(s,t,glow,H,hp,vis):
        K,S,c,B=s.K,s.S,s.c,s.B;f0=s.f0;P=s.P0*[1-.20*S,1-.14*S,1-.05*S]+s.N0*((s.f0*(.008+.013*S))-.012*S)[:,None];P=P+np.array([[.0,0,-.05*S]])*np.clip((s.P0[:,2:]+.1)/.4,0,1)
        W=c+P@B.T;gw=0
        for (gx,gz,r,a_) in glow: gw=gw+a_*np.exp(-(((s.P0-[gx,0,gz])*[.6,1,1])**2).sum(1)/r**2)
        attr(s.body,'gw',gw,'FLOAT');verts(s.body,flat(W,K))
        for o,P in s.soft: verts(o,flat(c+(P*[1-.22*(S-.25),1-.16*(S-.25),1])@B.T,K))
        s.pack.matrix_world=M4(B,c+B@np.array([-.255+.05*S,0,.08-.03*S])-np.array([0,0,.12*K]))
        s.neck.matrix_world=M4(B@Ro.from_euler('y',-90,degrees=True).as_matrix(),flat((c+B@np.array([.02,0,.375-.05*S]))[None],K)[0]+[0,0,.02*K])
        for o in s.head: o.matrix_world=M4(H,hp)
        s.vv_['G'].default_value=vis;s.vv_['S'].default_value=t
    def rings(s,arms,feet):
        for k in 'nf':
            a_=arms[k];hx=nr(np.array(a_['hx'],float));hz=np.array(a_['hz'],float);hz=nr(hz-hx*(hz@hx));R_=np.stack([hx,np.cross(hz,hx),hz],1);w=np.array(a_['w'],float)-hx*.035;s.cuff[k].matrix_world=M4(R_@np.diag([1,1.,.82]),w+[0,0,.02*s.K])
            an,to=np.array(feet[k][0],float),nr(np.array(feet[k][1],float));up=np.array(feet[k][2] if len(feet[k])>2 else (0,0,1.),float) if s.K<=0 else np.array([-1.,0,.2]);up=np.array(feet[k][3]) if len(feet[k])>3 else np.array([0,0,1.]);up=nr(up-to*(up@to));s.boot[k].matrix_world=M4(np.stack([to,np.cross(up,to),up],1),an)
for s in(26,27):
    old=s==26;ck=dict(crack=.4 if old else 0.,embers=(1,.50,.12),spec=.2,rough=.85,bump=.40 if old else .30,hmap='as_h.png')
    m,V=skin(f'b{s}','as_live.png','as_dead.png',True,**ck);ml,Vl=skin(f'l{s}','as_live.png','as_dead.png',True,**ck);addglow(m)
    P0=MS['V1'];bd=mesh(f'body{s}',P0,MS['F1'],m);N0=norms(bd)
    if (N0*P0).sum(1).mean()<0: bd.data.flip_normals();bd.data.update();N0=norms(bd)
    attr(bd,'q',nr(P0*[1,1,.8]));attr(bd,'c',P0*1.9+s);attr(bd,'gw',P0[:,0]*0,'FLOAT')
    c=Suit(s,1.,m,ml,body=bd,al=(.46,.44),ll=(.42,.42),ath=1.10,lth=1.05,hs=1.6,fs=1.2,sh=(.0,.27,.215),hip=(.0,.135,-.30));c.V=[V,Vl];C[s]=c;c.P0,c.N0=P0,N0
    z_=P0[:,2];ph_=np.arctan2(P0[:,1],P0[:,0]);wd=np.exp(-((z_+.05)/.11)**2)+.45*np.exp(-((z_+.30)/.10)**2)+.25*(np.abs(P0[:,1])>.17);c.f0=wd*(.75*np.sin(z_*95+1.6*nsm(P0,9,7))+.22*nsm(P0,30,8))+.25*nsm(P0,22,9)
    sm_=mesh;wh=plain(f'wh{s}',(.17,.15,.135) if old else (.78,.78,.77),.5 if old else .3,0,.8 if old else 0.);rd=plain(f'rd{s}',(.16,.045,.025) if old else (.80,.10,.025),.5 if old else .3,0,.7 if old else 0.);gy=plain(f'gy{s}',(.05,.048,.046) if old else (.17,.18,.20),.6 if old else .4,.3,.4*old);sv=plain(f'sv{s}',(.16,.14,.12) if old else (.62,.63,.66),.45 if old else .2,.9,.5*old)
    F3=MS['F3'];c.pack=mesh(f'pk{s}',MS['V3'],F3,wh);n3=norms(c.pack)
    if (n3*MS['V3']).sum(1).mean()<0: c.pack.data.flip_normals()
    unit=mesh(f'un{s}',MS['V4']+[.215,0,.09],MS['F4'],wh);P_,F_=tube([(.225,-.07,.06),(.27,-.13,.0),(.20,-.235,-.02),(.02,-.27,.0),(-.17,-.22,.03),(-.25,-.13,.06)],.016);P2=P_*[1,-1,1]
    kn=[];kf=[];off=0
    for y,z,r in((-.055,.115,.017),(.0,.115,.017),(.055,.115,.017)): q=np.linspace(0,2*np.pi,24,endpoint=False);A=np.r_[np.c_[0*q+.262,y+r*np.cos(q),z+r*np.sin(q)],np.c_[0*q+.285,y+r*.9*np.cos(q),z+r*.9*np.sin(q)]];kn.append(A);kf+=[(off+i,off+(i+1)%24,off+24+(i+1)%24,off+24+i) for i in range(24)]+[tuple(off+24+i for i in range(24))];off+=48
    c.soft=[(unit,MS['V4']+[.215,0,.09]),(mesh(f'h1{s}',P_,F_,gy),P_),(mesh(f'h2{s}',P2,[f[::-1] for f in F_],gy),P2),(mesh(f'kn{s}',np.concatenate(kn),kf,rd,False),np.concatenate(kn))]
    P_,F_=torus(.155,.026,sq=1.2);c.neck=mesh(f'ne{s}',P_,F_,rd)
    P_,F_=torus(.062,.017,48,12,1.3);c.cuff={k:mesh(f'cu{k}{s}',P_,F_,rd) for k in 'nf'}
    mb=plain(f'bt{s}',(.13,.115,.10) if old else (.66,.66,.66),.7 if old else .45,0,.7*old);c.boot={k:mesh(f'bo{k}{s}',MS['V2'],MS['F2'],mb) for k in 'nf'}
    if (norms(c.boot['n'])*MS['V2']).sum(1).mean()<0: c.boot['n'].data.flip_normals();c.boot['f'].data.flip_normals()
    mh,Vh=skin(f'he{s}','as_live.png','as_dead.png',False,rough=.28 if not old else .5,crack=.35*old,spec=.5,bump=.1 if not old else .5);c.V.append(Vh);mv,c.vv_=visor(f'vi{s}',old)
    di=[];df=[];off=0
    for sg in(-1,1): q=np.linspace(0,2*np.pi,40,endpoint=False);A=np.concatenate([np.c_[r*np.cos(q)-.03,0*q+sg*y,r*np.sin(q)-.02] for r,y in((.075,.235),(.075,.285),(.062,.296),(.0,.296))]);di.append(A);df+=[(off+i*40+j,off+i*40+(j+1)%40,off+(i+1)*40+(j+1)%40,off+(i+1)*40+j)[::-sg] for i in range(3) for j in range(40)];off+=160
    c.head=[mesh(f'hs{s}',SP*HR,SHF,mh),mesh(f'hv{s}',SP*HR*.965,SF,mv),mesh(f'hr{s}',RMP,RMF,sv),mesh(f'hd{s}',np.concatenate(di),df,rd)]
    for o in [c.pack,c.neck]+c.head+[x[0] for x in c.soft]+list(c.cuff.values())+list(c.boot.values()): own(o,s)
# round cloth joints of the inflated new suit, they grow out of the shoulders and hips from 9.3 s
JT={(p,k):own(sphere(f'jt{p}{k}',.1,5,bpy.data.materials['wh27']),27) for p in 'ah' for k in 'nf'}
# gold dust in the breath
m,T=mat('spk');e=T.n('ShaderNodeEmission');e.inputs[0].default_value=(1,.66,.26,1);e.inputs[1].default_value=9.;T.out(e);g=np.random.default_rng(5);NS_=150;bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);_o=bpy.context.object;_o.data.materials.append(m);_o.hide_render=True;SPK=[link(bpy.data.objects.new(f'sp{i}',_o.data)) for i in range(NS_)]
for o in SPK: o.visible_diffuse=o.visible_shadow=False
SD=[dict(t0=g.uniform(6.0,7.05),d=g.uniform(.65,1.0),o=g.normal(0,.055,3),f=g.uniform(2,5),p=g.uniform(0,6.3),s=.003+.0085*g.random()**2.5) if i<110 else dict(t0=g.uniform(0,5.6),d=g.uniform(1.6,2.6),o=np.array([g.uniform(-.12,.25),g.uniform(-.24,-.12),g.uniform(-.1,.3)]),f=g.uniform(1,2),p=g.uniform(0,6.3),s=.002+.004*g.random()**2) for i in range(NS_)]
rl=bpy.data.lights.new('rl','POINT');rl.color=(1,.60,.25);rl.shadow_soft_size=.12;rlo=link(bpy.data.objects.new('rl',rl));rlo.visible_camera=rlo.visible_glossy=False
# --- timetable
TT,TS,TE,TP=5.50,5.95,7.25,7.60        # helmets touch, part, the breath is over, first breath of the new one
TJ=10.75
X26=KP((0,-1.00),(.55,-.97),(1.0,-.88),(1.45,-.87),(2.0,-.78),(2.5,-.77),(4.8,-.75),(TT-.05,-.505),(TT+.12,-.495),(TS,-.50),(6.6,-.64),(8.3,-.66),(9.2,-.62),(14,-.62))
Z26=KP((0,1.09),(.5,1.05),(.85,1.10),(1.2,1.04),(1.7,1.09),(2.2,1.04),(3,1.08),(4.7,1.08),(TT,1.09),(6.6,1.05),(8.2,.99),(8.6,.80),(9.05,.42),(9.35,.20),(14,.18))
L26=KP((0,.30),(.6,.38),(1.1,.26),(1.6,.38),(2.2,.26),(3.4,.24),(4.8,.24),(TT,.36),(TS,.36),(6.6,.20),(8.2,.30),(8.7,.55),(9.3,1.42),(14,1.45))
K26=KP((0,0),(8.45,0),(8.9,.22),(9.45,.92),(9.8,1),(14,1));S26=KP((0,.35),(5.5,.35),(7.2,.85),(8.4,1.),(14,1.))
X27=KP((0,.79),(3.8,.79),(4.8,.76),(TT-.05,.505),(TT+.12,.495),(TS,.50),(6.6,.64),(7.5,.72),(9,.76),(TJ,.76),(12.5,.70),(14,.64))
Z27=KP((0,1.05),(1.5,1.06),(3,1.05),(4.8,1.06),(TT,1.09),(6.6,1.07),(TP,1.05),(TP+.5,1.13),(8.8,1.10),(9.6,1.09),(10.3,1.15),(TJ-.18,.92),(TJ,1.02),(TJ+.40,1.38),(TJ+1.0,1.68),(TJ+1.8,1.62),(TJ+2.6,1.52),(14,1.50))
Y27=KP((0,0),(TJ,0),(12.4,-.7),(14,-1.7))
L27=KP((0,.34),(3.6,.34),(4.4,.24),(4.8,.24),(TT,.36),(TS,.36),(6.6,.16),(TP,.18),(TP+.5,-.10),(8.8,.04),(9.6,.10),(10.3,-.13),(TJ-.18,.25),(TJ+.3,-.02),(14,-.10))
S27=KP((0,1.),(6.9,1.),(TP,.92),(TP+.55,.15),(8.5,.30),(9.5,.28),(10.3,-.25),(TJ,.0),(12,-.10),(14,-.12))
HP27=KP((0,.55),(3.4,.55),(4.2,.10),(TT,-.36),(TS,-.36),(6.6,-.05),(TP,.10),(TP+.5,-.35),(8.6,-.05),(9.5,.05),(10.3,-.38),(TJ-.1,.0),(12,-.25),(14,-.12))      # head pitch relative to the body (+ = down)
HP26=KP((0,.10),(1,.2),(2,.05),(3.2,-.15),(4.8,-.2),(TT,-.36),(TS,-.36),(6.6,-.05),(8.2,.35),(14,.35))
YB=KP((0,.52),(4.8,.52),(TT,.22),(TS,.22),(6.7,.45),(14,.55));YH=KP((0,.62),(4.7,.55),(TT,.10),(TS,.10),(6.7,.48),(9,.75),(14,.85))
def br(t,p): return .5-.5*np.cos(2*np.pi*t/p)
def headpos(c,B,H,S): return c+B@np.array([.02,0,.40-.05*S])+H@np.array([.0,0,.20])
def apply(t):
    dead=t>8.45;tr=.005*np.array([np.sin(t*31),0,np.cos(t*27)])*(t<8.3);b6=br(t+.3,1.55);inh=float(np.interp(t,[7.2,TP,8.1,8.6],[0,1,1,0]))
    c6=np.array([X26(t),0,Z26(t)+.008*b6*(not dead)]);c7=np.array([X27(t),Y27(t),Z27(t)+(.010*br(t,1.9) if 8.6<t<TJ else SW(t,.004,.45,1))])
    s6,s7=C[26],C[27];s6.K,s6.S=K26(t),S26(t)-.16*b6*(t<6);s7.S=S27(t)-(.10*br(t,1.9) if 8.4<t<9.8 else 0)
    B6,B7=rotB(1,L26(t)+SW(t,.012,.8)*(not dead),YB(t),SW(t,.02,.55)*(not dead)),rotB(-1,L27(t),YB(t),SW(t,.012,.3))
    H6=rotB(1,L26(t)+HP26(t)+SW(t,.02,.6,1)*(t<5),YH(t),SW(t,.03,.4)*(t<5));H7=rotB(-1,L27(t)+HP27(t),YH(t),.05*np.sin(t*.8)*(t>8))
    h6,h7=headpos(c6,B6,H6,s6.S),headpos(c7,B7,H7,s7.S)
    TH=8.92      # the helmet comes off, falls and rolls to a stop facing us
    if t>TH:
        c0=np.array([X26(TH),0,Z26(TH)]);Bq=rotB(1,L26(TH),YB(TH));Hq=rotB(1,L26(TH)+HP26(TH),YH(TH));p0=headpos(c0,Bq,Hq,S26(TH));x=t-TH;tf=.30;ro=1-np.exp(-max(x-.05,0)/.62);p1=np.array([-.45,-.92,HR]);xy=p0[:2]+(p1[:2]-p0[:2])*ro
        z=p0[2]-.5*(2*(p0[2]-HR)/tf**2)*x*x if x<tf else HR+.07*abs(np.sin(np.pi*min((x-tf)/.34,1)))+.02*abs(np.sin(np.pi*np.clip((x-tf-.34)/.22,0,1)))
        dv=p1[:2]-p0[:2];L_=np.linalg.norm(dv);ax=nr(np.array([-dv[1],dv[0],0.]));ang=(1-ro)*L_/HR*1.7;He=rotB(1,.10,1.12,-.16+.05*np.exp(-x)*np.sin(x*6));Rr=Ro.from_rotvec(ax*(-ang)).as_matrix()@He;k=ss(x,0,.25);q=Ro.from_matrix(Hq);H6=(q*Ro.from_rotvec((q.inv()*Ro.from_matrix(Rr)).as_rotvec()*k)).as_matrix();h6=np.array([xy[0],xy[1],z])
    # the breath: 0 old chest .. 1 old helmet .. 2 new helmet .. 3 new chest
    u=float(np.interp(t,[0,4.9,TS,6.25,TE-.15,TP+.1],[0,0,1,1,2,3]));pul=.55+.45*b6
    m6,m7=h6+H6[:,0]*HR,h7+H7[:,0]*HR;pc6=c6+B6@np.array([.2,0,.10]);pc7=c7+B7@np.array([.2,0,.12])
    a6=float(np.interp(t,[0,TS,6.4,TE,7.6],[1,1,.75,.12,0]));a7=float(np.interp(t,[6.4,TE,TP,TP+.3,8.6,14],[0,.5,1.,2.0,.75,.70]))*(1+.25*(br(t,1.9)-.5)*(t>8.5));up=ss(t,4.9,TS)
    G6=[(.10,.10+.0*up,.17,1.5*a6*pul*(1-.75*up)),(.03,.10+.27*up,.12,1.5*a6*up*(1-ss(t,6.6,7.2)))];dn=ss(t,6.9,TP+.15);G7=[(.03,.38-.26*dn,.12+.07*dn,1.5*a7*(1-.35*ss(t,TP+.4,9)))]
    v6=a6*(.16+.12*pul+1.7*up);v7=float(np.interp(t,[TT-.2,TS,6.5,TE,TP,TP+.35,8.8,14],[0,.25,.5,1.8,1.5,1.7,.75,.70]))*(1+.12*np.sin(t*3.1))
    # hands
    def hang(c,B,k,sg,limp=0.): y=B[:,1]*(1 if (B[1,1]<0)==(k=='n') else -1);return dict(w=c+y*(.33-.03*limp)+B[:,0]*.05+[0,0,-.43-.05*limp],hx=(B[0,0]*.12,0,-1),hz=-y,cu=(.25,.3,.35,.4),sp=.15,th=(.15,.2),pole=-B[:,0]*[1,1,0]+y*.7)
    z0=1.21;A6={k:hang(c6,B6,k,1) for k in'nf'};A7={k:hang(c7,B7,k,-1,s7.S) for k in'nf'}
    if t<2.7: s_=.07*np.sin(t*4.2);A6['n']['w']=A6['n']['w']+[s_,0,abs(s_)*.3];A6['f']['w']=A6['f']['w']+[-s_,0,0]
    t6=dict(w=np.array([-.058,.02,z0-.13])+tr,hx=(.06,.0,1),hz=(1,0,0),cu=(-.02,-.02,0,.05),sp=.8,th=(-.1,0),pole=(-.2,.3,-1));t7=dict(w=np.array([.058,.02,z0-.13]),hx=(-.06,.0,1),hz=(-1,0,0),cu=(-.02,-.02,0,.05),sp=.8,th=(-.1,0),pole=(.2,.3,-1))
    rel=ss(t,6.3,7.0);A6['f']=mixh(A6['f'],t6,ss(t,2.6,3.55)*(1-rel));A7['f']=mixh(A7['f'],t7,ss(t,3.6,4.35)*(1-rel))
    # near hands hold the other one's shoulder while the helmets touch
    e6=dict(w=np.array([-.20,-.36,1.12]),hx=(1,.25,.25),hz=(.2,.9,-.3),cu=(.25,.25,.3,.35),sp=.4,th=(.1,.1),pole=(-.5,-.7,-.8));e7=dict(w=np.array([.22,-.38,1.02]),hx=(-1,.25,.25),hz=(-.2,.9,-.3),cu=(.25,.25,.3,.35),sp=.4,th=(.1,.1),pole=(.5,-.7,-.8));kk=ss(t,4.8,TT)*(1-ss(t,6.2,6.9))
    A6['n']=mixh(A6['n'],e6,kk);A7['n']=mixh(A7['n'],e7,kk)
    if t>7: # the new one puts a hand on its own chest and feels the breath
        ch=dict(w=c7+B7@np.array([.30,.0,.07])+np.array([.10,-.10,-.02]),hx=(-.85,.25,.25),hz=(.35,1,-.0),cu=(.2,.22,.25,.3),sp=.4,th=(.1,.1),pole=(.7,-.5,-1));A7['n']=mixh(A7['n'],ch,ss(t,7.7,8.4)*(1-ss(t,9.6,10.2)),(0,-.12,0))
        op={k:dict(w=c7+np.array([(.42 if k=='n' else -.40),(-.30 if k=='n' else .16),-.16]),hx=((.7 if k=='n' else -.7),-.2,-.6),hz=(0,-1,.4),cu=(.0,.05,.1,.15),sp=.8,pole=(0,.6,-1)) for k in'nf'};o_=ss(t,9.8,10.35)*(1-ss(t,TJ-.35,TJ-.1));A7={k:mixh(A7[k],op[k],o_) for k in'nf'}
        fl_=ss(t,TJ-.12,TJ+.5);fy={'f':dict(w=c7+np.array([-.50,-.12,.36+SW(t,.03,.45)]),hx=(-.75,-.1,.65),hz=(-.2,-1,.2),cu=(.0,.0,.05,.1),sp=.6,pole=(-1,0,-.2)),'n':dict(w=c7+np.array([.38,-.28,-.28+SW(t,.02,.5,1)]),hx=(.45,-.2,-.9),hz=(-.3,-.6,-.4),cu=(.1,.12,.16,.2),sp=.5,pole=(.5,.3,-1))};A7={k:mixh(A7[k],fy[k],fl_,(-.15,-.15,0)) for k in'nf'}
    fz=ss(t,8.5,9.35)
    if fz>0: gr={'n':dict(w=np.array([-.50,-.52,.05]),hx=(.95,-.25,0),hz=(0,0,-1),cu=(.2,.25,.3,.35),sp=.4,pole=(-.2,-1,.2)),'f':dict(w=np.array([-.25,.12,.05]),hx=(1,-.05,.0),hz=(0,0,-1),cu=(.10,.12,.16,.22),sp=.6,pole=(0,1,.2))};A6={k:mixh(A6[k],gr[k],fz) for k in'nf'}
    F6=nr(B6[:,0]*[1,1,0]);F7=nr(B7[:,0]*[1,1,0]);f6={};f7={};kn=ss(t,8.45,9.25)
    S6=dict(n=(-1.16,[(.05,.5,-1.03),(1.35,1.8,-.93),(2.4,2.7,-.90),(4.95,5.3,-.72)]),f=(-.93,[(.75,1.25,-.77),(1.9,2.3,-.64),(4.75,5.1,-.46)]));S7=dict(n=(.92,[(4.95,5.3,.72),(6.9,7.3,.90)]),f=(.66,[(4.75,5.1,.46),(6.6,7.0,.62)]))
    for k,y in(('n',-.16),('f',.16)):
        x,z=walk(S6[k][1],t,S6[k][0],.05);a0=np.array([x,y,AK+z]);q_=np.array([(-1.42 if k=='n' else -1.36),y*2.,.085]);f6[k]=(lerp(a0,q_,kn),nr(nr(F6*[1,.7,1])*(1-kn)+np.array([-.35,-1 if k=='n' else 1,.0])*kn),lerp(F6,[0,-1 if k=='n' else 1,.35],kn),nr(np.array([0,0,1.])*(1-kn)+np.array([1.,0,.15])*kn))
        x,z=walk(S7[k][1],t,S7[k][0],.05);g0=np.array([x,y,AK+z]);fl=ss(t,TJ+.05,TJ+.8);da=c7+np.array([(.10 if k=='n' else -.02)+SW(t,.03,.4,1 if k=='n' else 2),y*.8+(.14 if k=='n' else .05),-1.05+(.10 if k=='n' else .0)]);up_=ss(t,TJ-.03,TJ+.25)
        f7[k]=(lerp(g0,da,up_),nr(nr(F7*[1,.7,1])+np.array([0,0,-1.1])*fl),lerp(F7,F7+[0,0,.0],fl),nr(np.array([0,0,1.])+F7*.9*fl))
    s6.pose(c6+tr*.3,B6,A6,f6,False);s7.pose(c7,B7,A7,f7,False);s6.rings(A6,f6);s7.rings(A7,f7);s6.dress(t,G6,H6,h6,v6);s7.dress(t,G7,H7,h7,v7)
    for (p_,k),o in JT.items():
        ga=ss(t,9.3,9.95) if p_=='a' else ss(t,TJ-.1,TJ+.35);o.hide_render=bool(ga<=0);o.location=s7.root(k,(0,.262,.205) if p_=='a' else (0,.128,-.30),c7,B7);o.scale=(((.070+.062*ga) if p_=='a' else (.09+.036*ga)),)*3
    for V in s6.V: V['D'].default_value=float(np.interp(t,[0,5,8.4,9.8,14],[.98,1.0,1.05,1.1,1.12]));V['E'].default_value=1.1*a6*pul
    for V in s7.V: V['C'].default_value=.55*(1-ss(t,TP-.1,TP+.6))
    # gold dust
    cr=np.clip((t-6.05)/1.1,0,1);cu_=float(np.interp(t,[TS,6.3,6.9,7.35],[0,1,1,0]))
    for o,d in zip(SPK,SD):
        x=(t-d['t0'])/d['d'];o.hide_render=bool(x<=0 or x>=1)
        if o.hide_render: continue
        if d['t0']>=5.99: q=x*x*(3-2*x);p=lerp(m6,m7,q)+(d['o']+.03*np.array([np.sin(d['f']*x*4+d['p']),np.cos(d['f']*x*5+d['p']),np.sin(d['f']*x*3+d['p']*2)]))*np.sin(np.pi*q)+[0,-.02,.03*np.sin(np.pi*q)]
        else: p=np.array([X26(d['t0']),0,Z26(d['t0'])])+d['o']+np.array([.04*np.sin(d['f']*x*5+d['p']),0,.42*x])
        o.location=p;o.scale=(d['s']*np.sin(np.pi*x)**.6,)*3
    gp=lerp(m6,m7,np.clip(u-1,0,1));cross=cu_*np.exp(-((gp[0]-.0)/.2)**2);pop=float(np.exp(-((t-TP-.08)/.20)**2))
    pL=lerp(pc6,m6,up)+[0,-.12,0] if t<6.2 else lerp(gp+[0,-.1,0],pc7+[-.10,-.18,0],ss(t,TE-.1,TP+.1));rlo.location=pL;rl.energy=float(np.interp(t,[0,4.9,TT+.2,6.6,TE,TP,TP+.15,8.8,14],[3.0,3.2,6,9,8,8,17,3.5,3.0]))*(.75+.35*pul if t<5 else 1.)
    LINEV.default_value=1+.5*np.exp(-((t-4.35)/.25)**2)+.6*np.exp(-((t-TT-.05)/.2)**2)+1.3*float(cross)
    sm=[];s2=[]
    if 6.05<t<7.2: s2=[(*(lerp(lerp(m6,gp,ss(t,6.6,7.25)*.8),gp,q_)*[1,0,1]+np.array([0,0,.035*np.sin(9*q_+t*8)*np.sin(np.pi*min(q_,.9))])),.045+.02*q_,.40*cu_,-.02,.7) for q_ in np.linspace(.05,1.05,9)]
    if t<8.3: s2.append((pc6[0],0,pc6[2]+.25,.05,.05*a6*pul,.5,0))
    if 0<=t<2.8: sm.append((c6[0]-.2,0,.05,.10,.10))
    if 8.7<t<10.6: q=np.sin(np.pi*(t-8.7)/1.9);sm+=[(-.80,0,.14,.24,.40*q,.4),(-.45,0,.10,.20,.30*q,.4),(-1.1,0,.10,.2,.22*q,.4)]
    if TJ-.05<t<TJ+.4: sm+=[(.7,0,.05,.2,.4)]
    gc=np.array([1,.58,.20]);wm=np.array([.07,.02,-.04])*ss(t,TP,TP+.8)
    bk=[(pL[0],0,pL[2],.75,tuple(gc*((.07*a6*pul if t<5 else .12)+.32*float(cross))*(t<TP)),0),(c7[0],0,c7[2]+.2,1.2,tuple(gc*(.15*ss(t,TP,TP+.5)+.55*pop)),27)]
    fr=[(pL[0],0,pL[2],.30,tuple(gc*((.05*a6*pul if t<5 else .10*up*(t<TP))+.38*float(cross)+.30*pop)))]
    return dict(pc=1.*ss(t,4.8,5.8)*(1-ss(t,8.2,9.6)),smoke=sm,smoke2=s2,gold=(1,.56,.18),warm=tuple(wm),back=bk,front=fr,line=LINEV.default_value,right=1.-.52*ss(t,5.0,6.1)+.32*ss(t,8,9.4),left=1.,flash=.22*float(np.exp(-((t-TP-.05)/.07)**2)))
if __name__=='__main__' and ARGV[3]=='0':   # only the numbers for smoke.py
    os.makedirs(D+ARGV[0],exist_ok=True);[np.save(f'{D}{ARGV[0]}/{i:04d}.npy',apply(i/FPS),allow_pickle=True) for i in range(N)]
elif __name__=='__main__': render(ARGV,apply,N)
