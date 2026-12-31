"""The dying comet hands its tail to the new comet. comet.py OUT W H SPP a:b:c | t t t   (then smoke.py, fire.py, cp.py with fire())"""
import os as _o;BASE=_o.environ['KIT'].replace('\\','/')
import sys;ARGV=sys.argv[1:];sys.argv=sys.argv[:1]
exec(open(BASE+'/kit.py').read())
R=.42;N=336;C={}
def ramp(T,f,st):
    x=T.n('ShaderNodeValToRGB');T.l(f,x.inputs[0]);e=x.color_ramp.elements;e[0].position,e[1].position=st[0][0],st[-1][0];e[0].color,e[1].color=(*st[0][1],1),(*st[-1][1],1)
    for p,c in st[1:-1]: q=e.new(p);q.color=(*c,1)
    return x.outputs[0]
def sunskin(name,side,limb=False):
    """values T time, L front radius + Fx Fy Fz front centre (new), H crown heat 0..1 (old), E embers, X dissolve, K brightness"""
    m,T=mat(name);V={k:T.val(k,v) for k,v in dict(T=0.,L=-1.,Fx=0.,Fy=0.,Fz=0.,H=0.,E=1.,X=0.,K=1.).items()}
    tc=T.n('ShaderNodeAttribute',attribute_name='c').outputs[1] if limb else T.n('ShaderNodeTexCoord').outputs[3];g=T.n('ShaderNodeNewGeometry')
    def n4(vec,s,det,rf,sp): x=T.n('ShaderNodeTexNoise',noise_dimensions='4D');T.l(vec,x.inputs['Vector']);x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=rf;T.l(T.m('MULTIPLY',V['T'],sp),x.inputs['W']);return x
    def warp(src,k): w=T.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD');T.l(src.outputs[1],w.inputs[0]);w.inputs[1].default_value=(k,)*3;T.l(tc,w.inputs[2]);return w.outputs[0]
    fa=T.n('ShaderNodeLayerWeight');fa.inputs[0].default_value=.5
    gr=T.noise(tc,7,7,.68);big=T.noise(tc,1.9,5,.6);w2=T.n('ShaderNodeTexNoise');T.l(tc,w2.inputs['Vector']);w2.inputs['Scale'].default_value=4;w2.inputs['Detail'].default_value=7;w2=warp(w2,.36)
    def vor(s): x=T.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');T.l(w2,x.inputs['Vector']);x.inputs['Scale'].default_value=s;return x.outputs[0]
    v1,v2=vor(2.7),vor(7.5);n2=T.noise(tc,26,5,.7);inv=lambda a:T.m('SUBTRACT',1,a)
    fl_=n4(tc,3.,4,.6,.9).outputs[0]
    en=T.noise(tc,3.4,5,.62)
    if side==27:
        cb=T.n('ShaderNodeCombineXYZ');[T.l(V[k],cb.inputs[i]) for i,k in enumerate(('Fx','Fy','Fz'))];d=T.n('ShaderNodeVectorMath',operation='DISTANCE');T.l(g.outputs['Position'],d.inputs[0]);T.l(cb.outputs[0],d.inputs[1]);dd=T.m('SUBTRACT',V['L'],T.m('ADD',d.outputs['Value'],T.m('MULTIPLY',T.m('SUBTRACT',en,.5),.42)))
        lit=T.ss(dd,0,.05);rim=T.m('MULTIPLY',lit,T.m('SUBTRACT',1,T.ss(dd,.03,.24)));sc_=T.ss(dd,-.10,0)
        col=T.mix(T.ss(T.m('ADD',T.m('MULTIPLY',big,.5),T.m('MULTIPLY',gr,.5)),.38,.60),(.09,.18,.28),(.47,.62,.74));col=T.mix(T.m('MULTIPLY',T.ss(gr,.60,.70),.6),col,(.10,.12,.15));c1=inv(T.ss(v1,.004,.05));ro,hh=.30,T.m('ADD',T.m('MULTIPLY',gr,.55),T.m('MULTIPLY',c1,-.25));emb=0.
    else:
        if limb: lit=0.
        else: z=T.n('ShaderNodeSeparateXYZ');T.l(tc,z.inputs[0]);lit=T.ss(T.m('ADD',T.m('ADD',z.outputs[2],T.m('MULTIPLY',T.m('SUBTRACT',en,.5),.9)),T.m('MULTIPLY',V['H'],.8)),1.,1.16)
        rim=0.
        c1,c2=inv(T.ss(v1,.004,.038)),inv(T.ss(v2,.004,.05));hot=inv(T.ss(v1,.0,.16))
        col=T.mix(T.ss(gr,.55,.72),T.mix(n2,(.007,.008,.010),(.075,.080,.088)),(.17,.20,.23));col=T.mix(T.m('MAXIMUM',c1,T.m('MULTIPLY',c2,.6)),col,(.004,.003,.003));ro,hh=.7,T.m('ADD',T.m('ADD',T.m('MULTIPLY',n2,.18),T.m('MULTIPLY',gr,.5)),T.m('MULTIPLY',T.m('ADD',c1,T.m('MULTIPLY',c2,.4)),-.55))
        pt=T.ss(T.noise(tc,1.9,3),.36,.62);emb=T.m('MULTIPLY',T.m('MULTIPLY',V['E'],pt),T.m('ADD',T.m('MULTIPLY',c1,2.6),T.m('ADD',T.m('MULTIPLY',T.m('MULTIPLY',c2,hot),.9),T.m('MULTIPLY',hot,.10))))
    b=T.n('ShaderNodeBsdfPrincipled');T.l(col,b.inputs['Base Color']);b.inputs['Roughness'].default_value=ro;b.inputs['Specular IOR Level'].default_value=.3;bp=T.n('ShaderNodeBump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.05;T.l(hh,bp.inputs['Height']);T.l(bp.outputs[0],b.inputs['Normal'])
    if side==26: e0=T.n('ShaderNodeEmission');e0.inputs[0].default_value=(.10,.46,1.,1);T.l(emb,e0.inputs[1]);b=T.add(b,e0)
    gl=T.m('MULTIPLY',V['K'],T.m('ADD',T.m('ADD',.05,T.m('MULTIPLY',T.m('POWER',fa.outputs[1],2.0),1.25)),T.m('ADD',T.m('MULTIPLY',c1,1.6),T.m('MULTIPLY',T.ss(fl_,.45,.75),.35))))
    if side==26: gl=T.m('ADD',gl,.7)
    e1=T.n('ShaderNodeEmission');T.l(T.mix(rim,(.16,.55,1.),(.65,.92,1.)),e1.inputs[0]);T.l(T.m('MULTIPLY',lit,T.m('ADD',gl,T.m('MULTIPLY',rim,3.5))),e1.inputs[1]);s=T.add(b,e1)
    if side==26:
        dn=T.ss(T.noise(tc,3.2,6,.65),.28,.72,.02,1.);x=T.m('MULTIPLY',V['X'],1.02);e2=T.n('ShaderNodeEmission');e2.inputs[0].default_value=(.25,.65,1,1);e2.inputs[1].default_value=2.2;s=T.mixs(T.m('MULTIPLY',T.m('GREATER_THAN',V['X'],.001),T.m('LESS_THAN',T.m('SUBTRACT',dn,x),.05)),s,e2);s=T.mixs(T.m('GREATER_THAN',x,dn),s,T.n('ShaderNodeBsdfTransparent'))
    T.out(s);return m,V
def lump(n,m,sub=7):      # one icy boulder, the same for both
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=bpy.context.object;o.name=n;me=o.data;v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);g=np.random.default_rng(21);d0=v.copy()
    for _ in range(26): d=nr(g.normal(size=3));h=g.uniform(.80,.95);k=np.maximum(v@d-h,0);v=v-(k*.88)[:,None]*d
    a=np.zeros(len(v))
    for f,A in((3.1,.030),(6.3,.018),(13,.009),(27,.005)):
        for _ in range(4): q=nr(g.normal(size=3));a+=A*(1-2*np.abs(np.sin(f*(d0@q)+g.uniform(0,6)+1.3*np.sin(f*.7*(d0@nr(g.normal(size=3)))))))*.6
    for _ in range(9): q=nr(g.normal(size=3));w=g.uniform(.12,.26);e=np.arccos(np.clip(d0@q,-1,1))/w;a+=np.where(e<1.4,.16*w*(np.minimum(e*e,1)-1)+.10*w*np.exp(-((e-1.05)/.18)**2),0)*1.6
    v=v*(1.05+a)[:,None]*[1.03,.98,1.05];me.vertices.foreach_set('co',v.ravel().astype(np.float32));me.materials.append(m);me.shade_smooth();me.update();return o
for s in(26,27):
    m,V=sunskin(f'b{s}',s);ml,Vl=sunskin(f'l{s}',s,True);C[s]=Char(s,R,m,ml,body=lump(f'body{s}',m));C[s].V=[V,Vl]
def plight(n,col,size): l=bpy.data.lights.new(n,'POINT');l.color=col;l.shadow_soft_size=size;return l,link(bpy.data.objects.new(n,l))
l6,l6o=plight('l6',(.25,.60,1),.12);l7,l7o=plight('l7',(.35,.68,1),.40)
E0={k:LT[k].energy for k in LT}
# the old one breaks into pieces: Voronoi cells of the same lump
import bmesh
def frags(n,m,mi):
    g=np.random.default_rng(8);S=nr(g.normal(size=(n,3)))*(g.random((n,1))**.45)*.92;b0=lump('tmp',m,5);O=[];src=bmesh.new();src.from_mesh(b0.data);b0.hide_render=True
    for i in range(n):
        b=src.copy()
        for j in np.argsort(np.linalg.norm(S-S[i],axis=1))[1:22]:
            q=S[j]-S[i];bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(S[i]+S[j])/2-nr(q)*.004,plane_no=nr(q),clear_outer=True);e=[x for x in b.edges if x.is_boundary]
            if e: [setattr(f,'material_index',1) for f in bmesh.ops.contextual_create(b,geom=e,mat_nr=1)['faces']]
        me=bpy.data.meshes.new(f'fr{i}');b.to_mesh(me);b.free();me.materials.append(m);me.materials.append(mi)
        if len(me.vertices)<4: continue
        v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);o=own(link(bpy.data.objects.new(f'fr{i}',me)),26);o.hide_render=True;c=v.mean(0);O.append((o,c,dict(w=g.normal(size=3)*3,v=nr(c)*g.uniform(.45,1.25)+[0,0,g.uniform(.1,.9)],t=g.uniform(0,.22),r=np.linalg.norm(v-c,axis=1).max(),q=g.uniform(1.3,2.6))))
    return O
m,T=mat('inner');p=T.n('ShaderNodeTexCoord').outputs[3];b=T.n('ShaderNodeBsdfPrincipled');T.l(T.mix(T.noise(p,7,6,.7),(.010,.016,.024),(.11,.15,.19)),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;e=T.n('ShaderNodeEmission');e.inputs[0].default_value=(.12,.5,1,1);INN=T.val('g',.6);T.l(T.m('MULTIPLY',INN,T.ss(T.noise(p,4,4),.4,.7)),e.inputs[1]);T.out(T.add(b,e))
FRG=frags(46,C[26].body.data.materials[0],m)
# burnt crust that breaks off
m,T=mat('crust');p=T.n('ShaderNodeTexCoord').outputs[3];b=T.n('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.10,.12,.14,1);e=T.n('ShaderNodeEmission');e.inputs[0].default_value=(.12,.5,1,1);T.l(T.ss(T.noise(p,2.2,4),.50,.66,0,.9),e.inputs[1]);T.out(T.add(b,e))
g=np.random.default_rng(11);IM_=[rockme(20+i,m) for i in range(5)];NI=150;IO=[link(bpy.data.objects.new(f'cr{i}',IM_[i%5])) for i in range(NI)];[own(o,26) for o in IO];ID=[]
for i in range(NI):
    q=nr(g.normal(size=3));ID.append(dict(t0=g.uniform(0,8.6) if i<80 else g.uniform(9.68,9.95),q=q,s=(.005+.016*g.random()**2.5) if i<80 else .008+.034*g.random()**2,v=g.normal(0,.12,3) if i<80 else q*g.uniform(.5,1.5)+[0,0,.5],w=g.normal(size=3)*4))
# --- timetable
TA,TC,TW,TB=5.65,5.9,6.50,6.86;TS_=9.70;TJ=10.95       # foreheads meet, first catch, whoosh, all alight
X26=KP((0,-.97),(.55,-.95),(1.0,-.86),(1.45,-.85),(2.0,-.77),(2.5,-.76),(4.7,-.74),(5.2,-.56),(TA,-.440),(6.6,-.438),(7.0,-.47),(7.6,-.62),(8.2,-.76),(9.3,-.86),(14,-.86))
Z26=KP((0,1.00),(.5,.97),(.85,1.02),(1.2,.95),(1.7,1.01),(2.2,.96),(3,1.0),(4.8,.99),(TA,1.05),(6.6,1.05),(7.3,1.03),(7.9,.98),(8.4,.90),(8.75,.70),(9.25,.41),(9.4,.43),(9.55,.41),(14,.41))
L26=KP((0,.30),(.6,.40),(1.1,.28),(1.6,.40),(2.2,.28),(3.4,.24),(4.8,.30),(TA,.80),(6.6,.84),(7.3,.40),(8.0,.10),(8.6,.45),(9.3,1.15),(9.6,1.12),(14,1.12))
X27=KP((0,.78),(4.5,.78),(5.2,.55),(TA,.425),(6.6,.425),(7.0,.50),(7.5,.72),(8.2,.77),(10.95,.77),(11.35,.60),(11.75,.05),(12.15,-.55),(12.55,-.62),(12.95,-.25),(13.4,.22),(14,.47));Z27=KP((0,1.12),(1.5,1.13),(3,1.115),(4.6,1.12),(TA,1.09),(6.55,1.08),(6.9,1.02),(7.35,1.20),(7.9,1.13),(9.8,1.14),(10.5,1.10),(10.95,.90),(11.35,1.55),(11.75,1.95),(12.15,2.0),(12.55,1.85),(12.95,1.62),(13.4,1.56),(14,1.66));Y27=KP((0,0),(10.95,0),(11.75,-.3),(12.15,-1.0),(12.55,-2.4),(12.95,-3.6),(13.4,-3.9),(14,-4.15))
L27=KP((0,.0),(3.7,.02),(4.6,.10),(TA,.55),(6.5,.55),(7.0,.05),(7.4,-.28),(8.1,-.05),(9.6,.10),(10.4,.05),(10.95,.30),(11.5,.3),(14,.25))
SW=lambda t,a,f,p=0: a*np.sin(2*np.pi*f*t+p)
YW=.50
FT26=dict(n=(-1.10,[(.05,.5,-.97),(1.35,1.8,-.86),(2.4,2.7,-.80),(4.75,5.1,-.62),(7.2,7.6,-.90)]),f=(-.93,[(.75,1.25,-.79),(1.9,2.3,-.66),(5.0,5.4,-.42),(7.4,7.9,-.70)]))
FT27=dict(n=(.87,[(4.65,5.05,.64),(6.95,7.3,.87)]),f=(.71,[(4.9,5.3,.44),(7.1,7.5,.71)]))
FR=KP((0,-1.),(TC-.02,-.3),(TC+.12,.13),(TC+.35,.20),(TW-.12,.10),(TW,.16),(TW+.14,.65),(TB+.08,1.45),(7.5,2.6),(8.3,60),(14,60.))    # radius of the fire front on the new one
def apply(t):
    c6=np.array([X26(t),0,Z26(t)+SW(t,.006,.7)]);c7=np.array([X27(t),Y27(t),Z27(t)+SW(t,.005,.45,1)]);l6_,l7_=L26(t)+SW(t,.015,.8)*(t<9),L27(t)
    B6,B7=rotB(1,l6_,YW*(1-.6*ss(t,4.8,TA)*(1-ss(t,7,8)))),rotB(-1,l7_,YW*(1-.6*ss(t,4.8,TA)*(1-ss(t,7,8))),SW(t,.02,.3));tr=.006*np.array([np.sin(t*31),0,np.cos(t*27)])*(1 if t<8 else 0)
    fl=1+.12*np.sin(t*13)*np.sin(t*7.3)+.06*np.sin(t*23);F=c7+R*nr(np.array([-.93,-.25,.42]));Lr=FR(t);lv=ss(t,TW,TB+.25);cat=ss(t,TC,TC+.15)*(1-lv)
    def hang(c,B,k,out=.10,z=-.40): y=B[:,1]*(-1 if (k=='n')==(B[0,0]>0) else 1);y=y*np.sign(y[1])*(-1 if k=='n' else 1);return dict(w=c+y*(R*.72+out)+B[:,0]*.06+[0,0,z],hx=(B[0,0]*.12,0,-1),hz=-y,cu=(.2,.25,.3,.35),sp=.12,th=(.15,.2),pole=-B[:,0]*[1,1,0])
    z0=1.27;zl=.60;lo=ss(t,4.75,5.45)
    def tc_(s): return dict(w=np.array([s*.045,-.02,(z0-.12)*(1-lo)+zl*lo])+(tr if s<0 else 0),hx=(-s*.07,.0,1),hz=(-s,0,0),cu=(-.05,-.05,0,.05),sp=.8*(1-lo)+.3*lo,th=(-.1,0),pole=(s*.2,-s*.2,-1))
    sw=.10*np.sin(2*np.pi*.9*t)*(1-ss(t,2.4,3));h6={k:hang(c6,B6,k) for k in'nf'};h6['n']['w']=h6['n']['w']+[sw,0,0];h6['f']['w']=h6['f']['w']+[-sw,0,0];A6=dict(h6)
    A6['f']=mixh(h6['f'],tc_(-1),ss(t,2.6,3.55),(.10,0,0));r_=ss(t,6.75,7.4)
    if r_>0:
        dn={'n':hang(c6,B6,'n',.05,-.34),'f':dict(w=c6+np.array([.60,.02,.16]),hx=(1,0,.12),hz=(0,-.3,-1),cu=(.1,.15,.2,.25),sp=.5,pole=(0,0,-1))}
        fz=ss(t,8.3,9.3);gr_={'n':dict(w=np.array([-.52,-.56,.035]),hx=(.95,-.2,0),hz=(0,0,-1),cu=(.2,.25,.3,.35),sp=.3,pole=(-.2,-1,.15)),'f':dict(w=np.array([-.27,-.10,.035]),hx=(1,-.05,.03),hz=(0,0,-1),cu=(.10,.12,.16,.22),sp=.6,pole=(0,1,.25))}
        A6={k:mixh(mixh(A6[k],dn[k],r_),gr_[k],fz) for k in'nf'}
    h7={k:hang(c7,B7,k) for k in'nf'};A7=dict(h7);A7['f']=mixh(h7['f'],tc_(1),ss(t,3.55,4.3),(-.10,0,0))
    fy=lambda e:{k:dict(w=c7+np.array([(.44-.16*ss(t,10.8,12.3) if k=='n' else -.48),(-.30 if k=='n' else .05),.10+.52*e+SW(t,.02,.5)]),hx=((.8 if k=='n' else -.8),-.1,.25+.6*e),hz=(0,-1,.3),cu=(.0,.05,.08,.12),sp=.8,pole=((1 if k=='n' else -1),0,-.4)) for k in'nf'}
    u_=ss(t,6.75,7.35);A7={k:mixh(A7[k],fy(ss(t,6.9,7.5))[k],u_,(-.05,-.2 if k=='n' else .15,0)) for k in'nf'};dn_=ss(t,8.1,9.1)*(1-ss(t,10.7,11.2));A7={k:mixh(A7[k],h7[k],dn_*.9,(.1 if k=='n' else -.1,0,0)) for k in'nf'}
    F6_=nr(B6[:,0]*[1,1,0]);F7_=nr(B7[:,0]*[1,1,0]);f6={};f7={};kn=ss(t,8.3,9.25)
    for k,y in(('n',-.17),('f',.17)):
        x,z=walk(FT26[k][1],t,FT26[k][0]);a0=np.array([x,y,ANK+z]);dr_=np.array([(-1.66 if k=='n' else -1.60),y*1.7,.07]);f6[k]=(lerp(a0,dr_,kn),nr(F6_*(1-kn)+np.array([-.75,-.1 if k=='n' else .1,-.1])*kn+np.array([0,-.35*kn*(1-kn)*4,0])),lerp(F6_,[0,-1 if k=='n' else 1,.35],kn))
        x,z=walk(FT27[k][1],t,FT27[k][0]);f7[k]=(np.array([x,y,ANK+z]),F7_)
    fly=ss(t,TJ,TJ+.45)
    if fly>0:
        e_=.10;vd=nr(np.array([K_(min(t+e_,14))-K_(t-e_) for K_ in(X27,Y27,Z27)])+[0,0,1e-4]);h_=ss(t,11.15,11.75);rf=np.array([-(1-h_),0,-h_]);pd=nr(rf-vd*(rf@vd));sd=np.cross(vd,pd)
        q_=Ro.from_matrix(B7);BF=Ro.from_matrix(np.stack([pd,sd,vd],1));B7=(q_*Ro.from_rotvec((q_.inv()*BF).as_rotvec()*fly)).as_matrix()
        A7={k:mixh(A7[k],dict(w=c7+(vd*.98+pd*.12+sd*.10 if k=='f' else -vd*.42+sd*.52),hx=vd if k=='f' else nr(-vd+sd*.4),hz=(-pd if k=='f' else -sd),cu=(.0,.05,.08,.12),sp=.5,pole=-pd),fly) for k in'nf'}
        for k,o_ in(('n',.12),('f',-.12)): f7[k]=(lerp(f7[k][0],c7-vd*1.0+sd*(o_*1.2)+pd*(.10*np.sin(t*7+(2 if k=='n' else 0))),fly),nr(f7[k][1]*(1-fly)-vd*fly+pd*.01),lerp(f7[k][2] if len(f7[k])>2 else [-1,0,0],pd,fly))
    C[26].pose(c6+tr*.4,B6,A6,f6);C[27].pose(c7,B7,A7,f7)
    heat=float(np.interp(t,[0,4,TC,TW,TB,7.6],[.62,.55,.60,.42,.12,-.5]))*(1+.10*(fl-1));em=float(np.interp(t,[0,4,TW,TB,8,9.2,9.6,10.2],[.75,.7,.65,.40,.25,.30,2.2,2.2]))*fl
    for V in C[26].V: V['T'].default_value=t;V['H'].default_value=heat;V['E'].default_value=em;V['K'].default_value=1.15*fl
    C[26].V[1]['X'].default_value=ss(t,TS_,11.2)*1.02;C[26].hide(t>11.3)
    if t>=TS_:
        C[26].body.hide_render=True;MB=rotB(1,L26(TS_),YW);cb=np.array([X26(TS_),0,Z26(TS_)])
        for o,c,d in FRG:
            x=max(t-TS_-d['t'],0);P=cb+MB@c*R+(MB@d['v']*.8+[0,0,.25])*min(x,1.)+np.array([0,0,-.5*1.9*x*x]);lo_=max(d['r']*R*.45,.015)
            k_=1-ss(x,d['q']*.7,d['q']+.4)
            if P[2]<lo_: P[2]=lo_
            P[0]=min(P[0],-.06-d['r']*R);RQ=Ro.from_rotvec(d['w']*min(x,.9)).as_matrix()@MB;o.hide_render=bool(k_<.02);o.matrix_world=M4(RQ,P-RQ@c*R*k_,R*max(k_,.001))
        INN.default_value=1.6*float(np.exp(-(t-TS_)/.5))+.15
    else:
        for o,c,d in FRG: o.hide_render=True
    for V in C[27].V:
        V['T'].default_value=t+40;V['L'].default_value=Lr;V['K'].default_value=1.0+.10*(fl-1)+.9*float(np.exp(-((t-TB)/.22)**2))+.5*fly
        for a,v in zip(('Fx','Fy','Fz'),F): V[a].default_value=float(v)
    for o in [C[27].body]+list(C[27].L.values()): o.visible_shadow=bool(lv<.35)
    cr=c6+B6[:,2]*R*1.12;l6o.location=cr+[0,-.12,.05];l6.energy=max(0,heat+.1)*26*fl*(1-ss(t,7.1,7.6))+24*float(np.exp(-((t-TS_-.05)/.16)**2));l7o.location=c7;l7.energy=(150*lv+420*float(np.exp(-((t-TB)/.18)**2)))*(1+.05*(fl-1))+10*cat
    dim=1-.86*ss(t,TW,TB+.4)
    for k in('k7','b7','f7'): LT[k].energy=E0[k]*(1-.80*lv);LT[k].color=(1-.62*lv,1-.30*lv,1)
    for o,d in zip(IO,ID):
        x=t-d['t0'];o.hide_render=bool(x<=0 or x>4.2)
        if x<=0 or x>4.2: continue
        t0=d['t0'];S0=np.array([X26(t0),0,Z26(t0)])+d['q']*R*(1. if t0<9 else .9);S0[2]=max(S0[2],.03);P=S0+d['v']*x+np.array([0,0,-.5*1.7*x*x])
        if P[2]<.012: vz=d['v'][2];tf=(vz+np.sqrt(max(vz*vz+2*1.7*S0[2],0)))/1.7;P=S0+d['v']*min(x,tf*1.15);P[2]=.012
        P[0]=min(P[0],-.05);o.matrix_world=M4(Ro.from_rotvec(d['w']*min(x,1.4)).as_matrix(),P,d['s']*min(1,x/.08)*np.clip((4.2-x)/1.,0,1))
    LINEV.default_value=1+.5*np.exp(-((t-4.35)/.25)**2)+1.2*float(np.exp(-((t-TW-.1)/.25)**2))
    fi=[dict(p=c6+B6[:,2]*R*.93,r=.15*max(heat+.35,0),rate=1.15*min(1,max(heat*2.2,0))*fl,up=.95,sparks=1.6 if t<TB else 0,vx=.16*ss(t,5.3,TA)*(1-ss(t,TB,7.4)))]
    if Lr>0:
        pw=float(np.exp(-((t-TB)/.3)**2));fi.append(dict(p=c7,r=R*.98,rate=(.75 if t<TW else .80+.8*pw)*(1+.1*(fl-1)),out=.05+.35*pw,up=.05,mask=(*F,Lr) if Lr<1.6 else None,sparks=2+14*pw+2*lv+14*fly))
        if t>TW+.1:
            q=(1-.85*ss(t,TJ-.1,TJ+.3));fi.append(dict(p=c7+np.array([0,0,.22]),r=.25,rate=1.25+.8*pw,up=(1.5+1.6*pw)*q,sparks=5))
        if fly>0: fi.append(dict(p=c7-vd*.15,r=.34,rate=1.7,up=.9*vd[2]*-.5,vx=-.45*vd[0],sparks=10))
    if TS_<t<TS_+.3: fi.append(dict(p=(-.86,0,.41),r=.33,rate=.45,out=.5,sparks=14))
    sm=[]
    if 0<=t<8: sm.append((c6[0]-.05,0,c6[2]+.38,.12,.07+.03*np.sin(t*2)))
    if 6.9<t<9.6: sm+=[(c6[0],0,c6[2]+.33,.20,.34),(c6[0]+.15,0,c6[2]+.15,.12,.18)]
    if TS_<=t<13.2: a=np.sin(np.pi*min((t-TS_+.25)/3.75,1));sm+=[(-.86,0,.22,.36,.75*a),(-1.2,0,.10,.24,.5*a),(-.45,0,.10,.24,.45*a)]
    gd=np.array([.16,.50,1.]);pk=float(np.exp(-((t-TB)/.22)**2))
    bk=[(c7[0],0,c7[2],1.25+.35*ss(t,10.6,12.6),tuple(gd*(.42*lv+.7*pk)*(1-fly)),27),(c7[0],0,c7[2],1.5,tuple(gd*(.05*lv+.16*pk+.25*fly)),0),(cr[0],0,cr[2],.6,tuple(np.array([.12,.42,1])*.22*max(heat,0)*fl),26)]
    fr=[(cr[0],0,cr[2]+.05,.35,tuple(np.array([.14,.45,1])*.16*max(heat,0)*fl)),(c7[0],c7[1],c7[2],.62,tuple(gd*(.08*lv+.30*pk+.10*fly))),(F[0],F[1],F[2],.22,tuple(gd*.5*cat*fl))]
    return dict(pc=.8,smoke=sm,smoke_c=(.17,.20,.24),pal='gas',spark_c=(.9,1.7,2.6),fire_o=.75,fire=fi,cool=.026-.012*fly,buoy=.13*(1-fly),fmask=[(c7[0],c7[1],c7[2],R*.96,.72*lv)],warm=tuple(np.array([-.62,-.22,.42])*lv),back=bk,front=fr,line=LINEV.default_value,right=dim,flash=.22*float(np.exp(-((t-TB)/.09)**2)))
def info(OUT):   # python3 NAME.py OUT info : only what the comp and fire.py need, for all frames (seconds)
    os.makedirs(D+OUT,exist_ok=True);[np.save(f'{D}{OUT}/{i:04d}.npy',apply(i/FPS),allow_pickle=True) for i in range(N)]
if __name__=='__main__': info(ARGV[0]) if ARGV[1]=='info' else render(ARGV,apply,N)
