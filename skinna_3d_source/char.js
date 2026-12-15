import * as THREE from 'three';

// ---------------- SDF helpers ----------------
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*0.25;};
const smax=(a,b,k)=>-smin(-a,-b,k);
function rc(p,P){ // variable-radius capsule
  const ax=P.a[0],ay=P.a[1],az=P.a[2],bx=P.b[0]-ax,by=P.b[1]-ay,bz=P.b[2]-az;
  const px=p[0]-ax,py=p[1]-ay,pz=p[2]-az;let t=(px*bx+py*by+pz*bz)/P.ll;t=t<0?0:t>1?1:t;
  const dx=px-bx*t,dy=py-by*t,dz=pz-bz*t;return Math.sqrt(dx*dx+dy*dy+dz*dz)-(P.r1+(P.r2-P.r1)*t);
}
function el(p,P){ // ellipsoid (iq approx)
  const x=(p[0]-P.c[0]),y=(p[1]-P.c[1]),z=(p[2]-P.c[2]);
  const k0=Math.sqrt((x/P.r[0])**2+(y/P.r[1])**2+(z/P.r[2])**2);
  const k1=Math.sqrt((x/P.r[0]**2)**2+(y/P.r[1]**2)**2+(z/P.r[2]**2)**2);
  return k1<1e-9?-Math.min(...P.r):k0*(k0-1)/k1;
}
function prim(P){ if(P.a){const d=[P.b[0]-P.a[0],P.b[1]-P.a[1],P.b[2]-P.a[2]];P.ll=d[0]*d[0]+d[1]*d[1]+d[2]*d[2]||1e-9;P.f=rc;}else P.f=el; P.k=P.k??0.03; P.sub=!!P.sub; return P;}

function makeField(prims){
  prims.forEach(prim);
  return (p)=>{let d=1e9;for(const P of prims){const di=P.f(p,P);if(P.sub)d=smax(d,-di,P.k);else d=d>1e8?di:smin(d,di,P.k);}return d;};
}

// ---------------- surface nets ----------------
function surfaceNets(f,min,max,h){
  const nx=Math.ceil((max[0]-min[0])/h)+2,ny=Math.ceil((max[1]-min[1])/h)+2,nz=Math.ceil((max[2]-min[2])/h)+2;
  const V=new Float32Array(nx*ny*nz);const p=[0,0,0];let n=0;
  for(let k=0;k<nz;k++){p[2]=min[2]+k*h;for(let j=0;j<ny;j++){p[1]=min[1]+j*h;for(let i=0;i<nx;i++){p[0]=min[0]+i*h;V[n++]=f(p);}}}
  const I=(i,j,k)=>i+nx*(j+ny*k);
  const cv=new Int32Array(nx*ny*nz).fill(-1);const pos=[];
  const C=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]];
  const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  const v=new Float32Array(8);
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    let m=0;for(let c=0;c<8;c++){v[c]=V[I(i+C[c][0],j+C[c][1],k+C[c][2])];if(v[c]<0)m|=1<<c;}
    if(m===0||m===255)continue;let sx=0,sy=0,sz=0,cnt=0;
    for(const[a,b]of E){if((v[a]<0)!==(v[b]<0)){const t=v[a]/(v[a]-v[b]);sx+=C[a][0]+(C[b][0]-C[a][0])*t;sy+=C[a][1]+(C[b][1]-C[a][1])*t;sz+=C[a][2]+(C[b][2]-C[a][2])*t;cnt++;}}
    cv[I(i,j,k)]=pos.length/3;pos.push(min[0]+(i+sx/cnt)*h,min[1]+(j+sy/cnt)*h,min[2]+(k+sz/cnt)*h);
  }
  const idx=[];
  const quad=(a,b,c,d,axis,inside)=>{ if(a<0||b<0||c<0||d<0)return;
    const A=[pos[a*3],pos[a*3+1],pos[a*3+2]],B=[pos[b*3],pos[b*3+1],pos[b*3+2]],Cc=[pos[c*3],pos[c*3+1],pos[c*3+2]];
    const u=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],w=[Cc[0]-A[0],Cc[1]-A[1],Cc[2]-A[2]];
    const nn=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];
    const want=inside?1:-1; if(nn[axis]*want<0){idx.push(a,c,b,a,d,c);}else idx.push(a,b,c,a,c,d);};
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
    const v0=V[I(i,j,k)];
    if(i<nx-1&&j>0&&k>0){const v1=V[I(i+1,j,k)];if((v0<0)!==(v1<0))quad(cv[I(i,j-1,k-1)],cv[I(i,j,k-1)],cv[I(i,j,k)],cv[I(i,j-1,k)],0,v0<0);}
    if(j<ny-1&&i>0&&k>0){const v1=V[I(i,j+1,k)];if((v0<0)!==(v1<0))quad(cv[I(i-1,j,k-1)],cv[I(i,j,k-1)],cv[I(i,j,k)],cv[I(i-1,j,k)],1,v0<0);}
    if(k<nz-1&&i>0&&j>0){const v1=V[I(i,j,k+1)];if((v0<0)!==(v1<0))quad(cv[I(i-1,j-1,k)],cv[I(i,j-1,k)],cv[I(i,j,k)],cv[I(i-1,j,k)],2,v0<0);}
  }
  // gradient normals
  const N=new Float32Array(pos.length);const e=h*0.5;const q=[0,0,0];
  for(let s=0;s<pos.length;s+=3){
    const gx=(q[0]=pos[s]+e,q[1]=pos[s+1],q[2]=pos[s+2],f(q))-(q[0]=pos[s]-e,f(q));
    const gy=(q[0]=pos[s],q[1]=pos[s+1]+e,f(q))-(q[1]=pos[s+1]-e,f(q));
    const gz=(q[1]=pos[s+1],q[2]=pos[s+2]+e,f(q))-(q[2]=pos[s+2]-e,f(q));
    const l=Math.hypot(gx,gy,gz)||1;N[s]=gx/l;N[s+1]=gy/l;N[s+2]=gz/l;}
  // fix winding per triangle against gradient normals
  for(let t=0;t<idx.length;t+=3){const a=idx[t]*3,b=idx[t+1]*3,c=idx[t+2]*3;
    const ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],wx=pos[c]-pos[a],wy=pos[c+1]-pos[a+1],wz=pos[c+2]-pos[a+2];
    const nx_=uy*wz-uz*wy,ny_=uz*wx-ux*wz,nz_=ux*wy-uy*wx;
    const gx=N[a]+N[b]+N[c],gy=N[a+1]+N[b+1]+N[c+1],gz=N[a+2]+N[b+2]+N[c+2];
    if(nx_*gx+ny_*gy+nz_*gz<0){const tmp=idx[t+1];idx[t+1]=idx[t+2];idx[t+2]=tmp;}}
  return {pos:new Float32Array(pos),nor:N,idx};
}
function toGeo(m,colorFn,offset=[0,0,0]){
  const g=new THREE.BufferGeometry();const P=m.pos.slice();
  const col=new Float32Array(P.length);const c=new THREE.Color();
  for(let s=0;s<P.length;s+=3){colorFn([P[s],P[s+1],P[s+2]],c);col[s]=c.r;col[s+1]=c.g;col[s+2]=c.b;P[s]-=offset[0];P[s+1]-=offset[1];P[s+2]-=offset[2];}
  g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(m.nor,3));
  g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setIndex(m.idx);return g;
}
const srgb=(c,r,g,b)=>c.setRGB(r,g,b,THREE.SRGBColorSpace);
function hash3(x,y,z){const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s);}
function vnoise(x,y,z){const ix=Math.floor(x),iy=Math.floor(y),iz=Math.floor(z),fx=x-ix,fy=y-iy,fz=z-iz;
  const u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy),w=fz*fz*(3-2*fz);let r=0;
  for(let a=0;a<2;a++)for(let b=0;b<2;b++)for(let c=0;c<2;c++)r+=hash3(ix+a,iy+b,iz+c)*(a?u:1-u)*(b?v:1-v)*(c?w:1-w);return r;}

// ---------------- skeleton ----------------
const J={ hips:[0,0.98,0], spine:[0,1.12,0], chest:[0,1.30,0], neck:[0,1.48,-0.01], head:[0,1.60,0.0],
  shoulderR:[-0.05,1.43,-0.01], armR:[-0.19,1.42,-0.015], foreR:[-0.235,1.13,-0.03], handR:[-0.26,0.875,-0.005],
  shoulderL:[0.05,1.43,-0.01], armL:[0.19,1.42,-0.015], foreL:[0.235,1.13,-0.03], handL:[0.26,0.875,-0.005],
  upLegR:[-0.095,0.93,0], legR:[-0.1,0.52,0.01], footR:[-0.105,0.09,-0.02],
  upLegL:[0.095,0.93,0], legL:[0.1,0.52,0.01], footL:[0.105,0.09,-0.02] };
const PARENT={spine:'hips',chest:'spine',neck:'chest',head:'neck',shoulderR:'chest',armR:'shoulderR',foreR:'armR',handR:'foreR',
  shoulderL:'chest',armL:'shoulderL',foreL:'armL',handL:'foreL',upLegR:'hips',legR:'upLegR',footR:'legR',upLegL:'hips',legL:'upLegL',footL:'legL'};
const BN=Object.keys(J);
// A-pose: limbs are modelled spread out (so they don't fuse with the torso), the skeleton bends them back.
const ALPHA_ARM=0.62,ALPHA_LEG=0.1;
const CHAIN={armR:'armR',foreR:'armR',handR:'armR',armL:'armL',foreL:'armL',handL:'armL',upLegR:'upLegR',legR:'upLegR',footR:'upLegR',upLegL:'upLegL',legL:'upLegL',footL:'upLegL'};
const THETA={armR:-ALPHA_ARM,armL:ALPHA_ARM,upLegR:-ALPHA_LEG,upLegL:ALPHA_LEG};
function rotAbout(p,root,th){const c=Math.cos(th),s=Math.sin(th);const x=p[0]-root[0],y=p[1]-root[1];return [root[0]+x*c-y*s,root[1]+x*s+y*c,p[2]];}
const toA=(p,bone)=>{const r=CHAIN[bone];return r?rotAbout(p,J[r],THETA[r]):p;};
const fromA=(p,bone)=>{const r=CHAIN[bone];return r?rotAbout(p,J[r],-THETA[r]):p;};
const JA={};for(const n of BN)JA[n]=toA(J[n],n);

// region ids: 0 skin,1 sweater,2 jeans,3 shoes,4 shirt
function bodyPrims(){
  const P=[];const add=(o)=>P.push(o);
  add({c:[0,0.975,-0.005],r:[0.165,0.115,0.11],bone:'hips',reg:2,k:0.05});
  add({c:[0.07,0.92,-0.055],r:[0.085,0.095,0.075],bone:'hips',reg:2,k:0.04});
  add({c:[-0.07,0.92,-0.055],r:[0.085,0.095,0.075],bone:'hips',reg:2,k:0.04});
  add({c:[0,1.12,0.0],r:[0.16,0.15,0.115],bone:'spine',reg:1,k:0.06});
  add({c:[0,1.31,-0.005],r:[0.185,0.165,0.125],bone:'chest',reg:1,k:0.06});
  add({c:[0,1.30,0.045],r:[0.15,0.09,0.08],bone:'chest',reg:1,k:0.05});
  add({a:[-0.16,1.415,-0.015],b:[0.16,1.415,-0.015],r1:0.07,r2:0.07,bone:'chest',reg:1,k:0.05});
  add({a:[0,1.44,-0.012],b:[0,1.62,0.0],r1:0.06,r2:0.052,bone:'neck',reg:0,k:0.03});
  for(const s of[-1,1])add({c:[s*0.085,1.455,-0.025],r:[0.085,0.038,0.06],bone:'chest',reg:1,k:0.04});

  for(const s of[-1,1]){const R=s<0?'R':'L';
    add({a:[s*0.175,1.41,-0.015],b:[J['fore'+R][0],J['fore'+R][1],J['fore'+R][2]],r1:0.06,r2:0.05,bone:'arm'+R,reg:1,k:0.03});
    add({a:J['fore'+R],b:[s*0.258,0.905,-0.005],r1:0.048,r2:0.041,bone:'fore'+R,reg:1,k:0.03});
    add({a:[s*0.257,0.915,-0.005],b:[s*0.26,0.885,-0.005],r1:0.044,r2:0.044,bone:'fore'+R,reg:1,k:0.012}); // cuff
    add({a:[s*0.1,0.95,0.0],b:J['leg'+R],r1:0.09,r2:0.062,bone:'upLeg'+R,reg:2,k:0.035});
    add({a:J['leg'+R],b:[s*0.103,0.12,-0.015],r1:0.06,r2:0.052,bone:'leg'+R,reg:2,k:0.03});
    add({a:[s*0.104,0.13,-0.015],b:[s*0.105,0.07,-0.02],r1:0.054,r2:0.056,bone:'leg'+R,reg:2,k:0.01}); // hem
    add({c:[s*0.105,0.045,0.04],r:[0.048,0.042,0.13],bone:'foot'+R,reg:3,k:0.02});
  }
  for(const q of P){if(!CHAIN[q.bone])continue;if(q.a){q.a=toA(q.a,q.bone);q.b=toA(q.b,q.bone);}else q.c=toA(q.c,q.bone);}
  return P;
}
function bodyColor(p,reg,c){
  const [x,y,z]=p;const n=vnoise(x*180,y*180,z*180)*0.06-0.03;
  if(reg===4){srgb(c,0.17+n,0.30+n,0.52+n);return;}
  if(reg===0){ if(y<1.478){srgb(c,0.17+n,0.30+n,0.52+n);}else srgb(c,0.76+n,0.55+n,0.43+n);return;}
  if(reg===1){ // sweater: light grey/beige with dark band + lighter stripes (chest & sleeves at same heights)
    let base=[0.62,0.60,0.565];
    const ax=Math.abs(x);const yy=y;
    if(yy>1.235&&yy<1.315)base=[0.34,0.34,0.36];
    else if((yy>1.205&&yy<1.225)||(yy>1.325&&yy<1.345))base=[0.74,0.73,0.70];
    if(yy<1.03||(ax>0.24&&yy<0.93))base=[0.60,0.59,0.56]; // ribbed hem / cuffs
    if(yy>1.455&&ax<0.09)base=[0.60,0.59,0.56];
    const knit=(Math.sin(x*900+Math.sin(y*500)*2)*0.5+0.5)*0.035;
    srgb(c,base[0]+n-knit,base[1]+n-knit,base[2]+n-knit);return;}
  if(reg===2){const fade=vnoise(x*12,y*6,z*12)*0.08+(z>0.02&&y>0.35?0.05:0);const t=(Math.sin(y*1400+x*300)*0.5+0.5)*0.03;
    srgb(c,0.40+fade+n-t,0.45+fade+n-t,0.54+fade+n-t);return;}
  if(reg===3){srgb(c,0.25+n,0.18+n,0.13+n);return;}
}

function buildBody(h){
  const prims=bodyPrims();const f=makeField(prims);
  const m=surfaceNets(f,[-0.66,-0.02,-0.2],[0.66,1.68,0.24],h);
  const nv=m.pos.length/3;const si=new Uint16Array(nv*4),sw=new Float32Array(nv*4);const reg=new Uint8Array(nv);const dom=new Uint16Array(nv);
  const pd=new Float32Array(prims.length);
  for(let v=0;v<nv;v++){const p=[m.pos[v*3],m.pos[v*3+1],m.pos[v*3+2]];let mn=1e9,mi=0;
    for(let q=0;q<prims.length;q++){pd[q]=prims[q].f(p,prims[q]);if(pd[q]<mn){mn=pd[q];mi=q;}}
    reg[v]=prims[mi].reg;dom[v]=mi;
    const acc={};for(let q=0;q<prims.length;q++){const w=Math.exp(-(pd[q]-mn)/0.018);if(w<0.01)continue;const b=BN.indexOf(prims[q].bone);acc[b]=(acc[b]||0)+w;}
    const arr=Object.entries(acc).sort((a,b)=>b[1]-a[1]).slice(0,4);const tot=arr.reduce((s,a)=>s+a[1],0);
    arr.forEach(([b,w],i)=>{si[v*4+i]=+b;sw[v*4+i]=w/tot;});}
  let vi=0;const g=toGeo(m,(p,c)=>{const b=prims[dom[vi]].bone;bodyColor(fromA(p,b),reg[vi++],c);});
  g.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(sw,4));
  return g;
}

// ---------------- head ----------------
function headPrims(){const P=[];const add=o=>P.push(o);
  add({c:[0,1.72,-0.01],r:[0.076,0.093,0.098],k:0.02});            // cranium
  add({c:[0,1.668,0.028],r:[0.064,0.08,0.076],k:0.045});           // face mass
  add({c:[0,1.632,0.036],r:[0.052,0.042,0.062],k:0.04});           // jaw
  add({c:[0,1.608,0.072],r:[0.022,0.019,0.02],k:0.025});           // chin
  for(const s of[-1,1])add({c:[s*0.048,1.672,0.048],r:[0.03,0.036,0.04],k:0.04}); // cheek fill
  add({a:[-0.038,1.727,0.085],b:[0.038,1.727,0.085],r1:0.0075,r2:0.0075,k:0.018}); // brow ridge
  for(const s of[-1,1])add({c:[s*0.031,1.7045,0.097],r:[0.0145,0.0095,0.015],sub:true,k:0.005});
  for(const s of[-1,1])add({c:[s*0.031,1.7118,0.0905],r:[0.0138,0.005,0.0122],k:0.0025}); // upper lid
  for(const s of[-1,1])add({c:[s*0.031,1.6975,0.0905],r:[0.013,0.0035,0.0112],k:0.0025}); // lower lid
  add({a:[0,1.715,0.096],b:[0,1.677,0.117],r1:0.0068,r2:0.0105,k:0.012}); // nose
  for(const s of[-1,1])add({c:[s*0.0098,1.673,0.105],r:[0.0078,0.0062,0.0072],k:0.006});
  add({c:[0,1.6485,0.0975],r:[0.0205,0.0062,0.0098],k:0.008});
  add({c:[0,1.6372,0.0948],r:[0.018,0.0072,0.0098],k:0.008});
  add({a:[-0.02,1.643,0.107],b:[0.02,1.643,0.107],r1:0.0014,r2:0.0014,sub:true,k:0.003});
  for(const s of[-1,1]){add({c:[s*0.078,1.69,-0.008],r:[0.011,0.029,0.018],k:0.008});add({c:[s*0.085,1.688,-0.004],r:[0.005,0.016,0.009],sub:true,k:0.004});}
  add({a:[0,1.53,-0.012],b:[0,1.64,-0.005],r1:0.052,r2:0.05,k:0.03});
  return P;}
function headColor(p,c){const[x,y,z]=p;const n=vnoise(x*300,y*300,z*300)*0.05-0.025;let r=0.76,g=0.55,b=0.42;
  const ax=Math.abs(x);
  {const by=1.7235+0.0035*Math.sin(Math.min(1,Math.max(0,(ax-0.01)/0.042))*Math.PI);const th=0.0032*(1-0.5*Math.max(0,(ax-0.03)/0.02));if(Math.abs(y-by)<th&&ax>0.01&&ax<0.05&&z>0.07){const f=0.6+0.4*vnoise(x*900,y*900,1);r=r*(1-0.7*f)+0.18*0.7*f;g=g*(1-0.7*f)+0.12*0.7*f;b=b*(1-0.7*f)+0.08*0.7*f;}}
  if(Math.abs(y-1.7095)<0.0016&&ax>0.018&&ax<0.045&&z>0.09){r*=0.55;g*=0.5;b*=0.5;}
  {const e=(ax/0.021)**2+((y-1.6425)/(y>1.6425?0.0085:0.0105))**2;if(e<1&&z>0.085){const f=Math.min(1,(1-e)*3);r=r*(1-f)+0.70*f;g=g*(1-f)+0.44*f;b=b*(1-f)+0.39*f;}}
  if(Math.abs(y-1.68)<0.025&&ax>0.035&&ax<0.06&&z>0.06){r+=0.03;g-=0.02;}
  srgb(c,r+n,g+n,b+n);}
function hairField(){
  const cr={c:[0,1.718,-0.008],r:[0.077,0.094,0.099]};prim(cr);
  const shell={c:[0,1.722,-0.01],r:[0.0835,0.1,0.1065]};prim(shell);
  const quiff={c:[0.008,1.79,0.028],r:[0.062,0.026,0.064]};prim(quiff);
  return (p)=>{const[x,y,z]=p;let d=smin(el(p,shell),el(p,quiff),0.03);
    // hairline cuts
    const front=y-(1.752+ (z<0.06?0:0) ) ; // keep y above hairline in front
    let cut;
    if(z>0.03)cut=-(y-(1.748+0.01*Math.abs(x)/0.08));        // forehead
    else if(z>-0.04)cut=-(y-(1.70+ (Math.abs(x)>0.06?-0.02:0))); // temples / sideburn zone
    else cut=-(y-1.63);                                        // back
    d=smax(d,cut,0.012);
    // ears free
    for(const s of[-1,1]){const dx=x-s*0.082,dy=y-1.688,dz=z+0.004;d=smax(d,0.028-Math.hypot(dx*0.8,dy*0.7,dz),0.006);}
    const strands=Math.sin(x*260+Math.sin(z*40)*2)*0.0006+(vnoise(x*35,y*35,z*35)-0.5)*0.004;
    return d+strands;};
}
function hairColor(p,c){const[x,y,z]=p;const s=Math.sin(x*900+Math.sin(z*50)*4)*0.5+0.5;const n=vnoise(x*60,y*60,z*60);const v=0.75+0.5*s*n;
  srgb(c,0.33*v,0.2*v,0.11*v);}

// ---------------- hands ----------------
function handPrims(side,grip){ // side=-1 right (-X), 1 left; local frame: wrist origin, fingers -Y, palm normal toward body center (-side*X... ) thumb +Z
  const P=[];const pn=-side; // palm normal x sign: right hand palm faces +X
  P.push({c:[0,-0.005,0],r:[0.022,0.03,0.031],k:0.02});
  P.push({c:[0,-0.055,0.0],r:[0.016,0.05,0.043],k:0.02});
  P.push({c:[pn*0.006,-0.05,0.022],r:[0.017,0.03,0.018],k:0.015}); // thenar
  const fz=[0.029,0.01,-0.009,-0.027],fl=[[0.043,0.026,0.021],[0.047,0.029,0.022],[0.044,0.027,0.021],[0.035,0.021,0.018]];
  const fr=[0.0092,0.0098,0.0092,0.0082];
  const curls=grip?[[1.05,1.25,0.7],[1.45,1.5,0.9],[1.5,1.5,0.9],[1.5,1.45,0.9]]:[[0.25,0.35,0.25],[0.3,0.4,0.3],[0.35,0.45,0.3],[0.4,0.45,0.3]];
  for(let f=0;f<4;f++){let p=[0,-0.095+(f===3?0.006:0)+(f===0?0.002:0),fz[f]];let a=0;
    for(let s=0;s<3;s++){a+=curls[f][s];const d=[pn*Math.sin(a),-Math.cos(a),0];const L=fl[f][s];const q=[p[0]+d[0]*L,p[1]+d[1]*L,p[2]+d[2]*L];
      P.push({a:p,b:q,r1:fr[f]*(1-s*0.08),r2:fr[f]*(1-(s+1)*0.08),k:0.004});p=q;}
    P.push({c:[0,-0.095,fz[f]],r:[0.012,0.012,0.0105],k:0.01});}
  // thumb
  let tp=[pn*0.004,-0.03,0.03];const tdir=grip?[[pn*0.35,-0.55,0.75],[pn*0.75,-0.45,0.5],[pn*0.85,-0.35,0.15]]:[[pn*0.35,-0.6,0.7],[pn*0.45,-0.75,0.45],[pn*0.45,-0.85,0.2]];
  const tl=[0.035,0.03,0.026];
  for(let s=0;s<3;s++){const d=tdir[s];const l=Math.hypot(...d);const q=[tp[0]+d[0]/l*tl[s],tp[1]+d[1]/l*tl[s],tp[2]+d[2]/l*tl[s]];
    P.push({a:tp,b:q,r1:s===0?0.014:0.0105,r2:s===0?0.011:0.0095,k:0.006});tp=q;}
  return P;}
function handColor(p,c){const n=vnoise(p[0]*300,p[1]*300,p[2]*300)*0.05;srgb(c,0.76+n,0.55+n,0.43+n);}

// ---------------- gun (1911-ish) ----------------
export function buildGun(){
  const g=new THREE.Group();
  const steel=new THREE.MeshStandardMaterial({color:0x6a6e76,metalness:0.8,roughness:0.3});
  const steel2=new THREE.MeshStandardMaterial({color:0x4a4d53,metalness:0.7,roughness:0.42});
  const gripM=new THREE.MeshStandardMaterial({color:0x2a1d16,metalness:0.1,roughness:0.75});
  const ext=(pts,depth,mat,z=0,bev=0.0015)=>{const s=new THREE.Shape();s.moveTo(pts[0][0],pts[0][1]);for(const p of pts.slice(1))s.lineTo(p[0],p[1]);
    const geo=new THREE.ExtrudeGeometry(s,{depth,bevelEnabled:true,bevelThickness:bev,bevelSize:bev,bevelSegments:2,curveSegments:4});geo.translate(0,0,-depth/2+z);
    const m=new THREE.Mesh(geo,mat);m.castShadow=true;g.add(m);return m;};
  // slide (top) x from -0.105 to 0.112
  ext([[-0.105,0.0],[0.112,0.0],[0.112,0.024],[0.108,0.029],[-0.098,0.029],[-0.105,0.022]],0.019,steel,0,0.0025);
  for(let i=0;i<9;i++){const b=new THREE.Mesh(new THREE.BoxGeometry(0.0018,0.022,0.0245),steel2);b.position.set(-0.092+i*0.0045,0.016,0);g.add(b);}
  {const port=new THREE.Mesh(new THREE.BoxGeometry(0.03,0.011,0.002),new THREE.MeshStandardMaterial({color:0x111214,roughness:0.6}));port.position.set(0.0,0.02,-0.0115);g.add(port);
   const stop=new THREE.Mesh(new THREE.BoxGeometry(0.03,0.006,0.003),steel);stop.position.set(-0.03,-0.004,-0.012);g.add(stop);
   const pin=new THREE.Mesh(new THREE.CylinderGeometry(0.003,0.003,0.026,12),steel);pin.rotation.x=Math.PI/2;pin.position.set(-0.016,-0.007,0);g.add(pin);
   const safety=new THREE.Mesh(new THREE.BoxGeometry(0.012,0.006,0.026),steel);safety.position.set(-0.088,0.004,0);g.add(safety);
   const line=new THREE.Mesh(new THREE.BoxGeometry(0.2,0.0012,0.0225),new THREE.MeshStandardMaterial({color:0x101113}));line.position.set(0.0,0.0006,0);g.add(line);}
  // frame + dust cover
  ext([[-0.1,-0.016],[0.075,-0.016],[0.075,0.001],[-0.1,0.001]],0.02,steel2);
  // grip
  ext([[-0.072,-0.016],[-0.1,-0.01],[-0.127,-0.118],[-0.088,-0.126],[-0.058,-0.02]],0.024,steel2);
  ext([[-0.074,-0.028],[-0.1,-0.026],[-0.122,-0.11],[-0.093,-0.116],[-0.066,-0.034]],0.03,gripM,0,0.002);
  // trigger guard
  const tg=new THREE.Mesh(new THREE.TorusGeometry(0.022,0.003,8,24,Math.PI*1.1),steel2);tg.position.set(-0.035,-0.017,0);tg.rotation.z=Math.PI*0.95;tg.scale.set(1.15,1,1);g.add(tg);
  const trig=new THREE.Mesh(new THREE.BoxGeometry(0.005,0.018,0.006),steel);trig.position.set(-0.045,-0.026,0);trig.rotation.z=0.25;g.add(trig);
  // hammer, sights, bushing, muzzle
  const ham=new THREE.Mesh(new THREE.BoxGeometry(0.012,0.014,0.008),steel);ham.position.set(-0.108,0.027,0);ham.rotation.z=0.5;g.add(ham);
  const fs=new THREE.Mesh(new THREE.BoxGeometry(0.004,0.005,0.003),steel);fs.position.set(0.1,0.0315,0);g.add(fs);
  const rs=new THREE.Mesh(new THREE.BoxGeometry(0.006,0.006,0.012),steel);rs.position.set(-0.09,0.032,0);g.add(rs);
  const bush=new THREE.Mesh(new THREE.CylinderGeometry(0.0095,0.0095,0.006,24),steel);bush.rotation.z=Math.PI/2;bush.position.set(0.112,0.012,0);g.add(bush);
  const muz=new THREE.Mesh(new THREE.CircleGeometry(0.0055,20),new THREE.MeshBasicMaterial({color:0x000000}));muz.rotation.y=Math.PI/2;muz.position.set(0.1155,0.012,0);g.add(muz);
  const muzzle=new THREE.Object3D();muzzle.position.set(0.12,0.012,0);g.add(muzzle);
  g.traverse(o=>{if(o.isMesh)o.castShadow=true;});
  return {group:g,muzzle};
}

// ---------------- assemble ----------------
export function buildCharacter(opts={}){
  const t0=performance.now();
  const root=new THREE.Group();
  const bones={};
  for(const n of BN){const b=new THREE.Bone();b.name=n;bones[n]=b;}
  for(const n of BN){const p=PARENT[n];const jp=J[n];if(p){const pp=J[p];bones[n].position.set(JA[n][0]-JA[p][0],JA[n][1]-JA[p][1],JA[n][2]-JA[p][2]);bones[p].add(bones[n]);}else bones[n].position.set(...JA[n]);}
  const geo=buildBody(opts.h||0.0065);
  const clothMat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95,metalness:0,envMapIntensity:0.6});
  const body=new THREE.SkinnedMesh(geo,clothMat);body.castShadow=true;body.receiveShadow=true;body.frustumCulled=false;
  const skel=new THREE.Skeleton(BN.map(n=>bones[n]));body.add(bones.hips);body.bind(skel);root.add(body);
  // head
  const skinMat=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:0.62,metalness:0,sheen:0.25,sheenColor:new THREE.Color(0xffc0a0),clearcoat:0.05});
  const hf=makeField(headPrims());const hm=surfaceNets(hf,[-0.11,1.52,-0.13],[0.11,1.86,0.14],0.0024);
  const head=new THREE.Mesh(toGeo(hm,headColor,J.head),skinMat);head.castShadow=true;bones.head.add(head);
  const hfh=hairField();const hh=surfaceNets(hfh,[-0.11,1.6,-0.14],[0.11,1.86,0.15],0.0024);
  const hair=new THREE.Mesh(toGeo(hh,hairColor,J.head),new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:0.55,sheen:0.6,sheenColor:new THREE.Color(0x8a5a3a)}));hair.castShadow=true;bones.head.add(hair);
  // eyes
  const ec=document.createElement('canvas');ec.width=512;ec.height=256;const x=ec.getContext('2d');x.fillStyle='#d6ccc4';x.fillRect(0,0,512,256);
  const gr=x.createRadialGradient(128,128,4,128,128,46);gr.addColorStop(0,'#000');gr.addColorStop(0.36,'#0b0805');gr.addColorStop(0.4,'#4b3420');gr.addColorStop(0.8,'#6d4f30');gr.addColorStop(0.95,'#2a1c10');gr.addColorStop(1,'rgba(214,204,196,1)');
  x.fillStyle=gr;x.beginPath();x.arc(128,128,46,0,Math.PI*2);x.fill();
  const et=new THREE.CanvasTexture(ec);et.colorSpace=THREE.SRGBColorSpace;
  const eyeMat=new THREE.MeshPhysicalMaterial({map:et,roughness:0.25,clearcoat:0.6,clearcoatRoughness:0.08,envMapIntensity:0.4});
  for(const s of[-1,1]){const e=new THREE.Mesh(new THREE.SphereGeometry(0.0128,32,16),eyeMat);e.position.set(s*0.031-J.head[0],1.7045-J.head[1],0.0878-J.head[2]);bones.head.add(e);}
  // hands
  let handWrapR=null;
  const handMat=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:0.55,sheen:0.3,sheenColor:new THREE.Color(0xffc0a0)});
  for(const[side,R,grip]of[[-1,'R',true],[1,'L',false]]){const f=makeField(handPrims(side,grip));
    const m=surfaceNets(f,[-0.08,-0.2,-0.08],[0.08,0.05,0.12],0.0019);const hmesh=new THREE.Mesh(toGeo(m,handColor),handMat);hmesh.castShadow=true;const hw=new THREE.Group();hw.rotation.z=THETA['arm'+R];hw.add(hmesh);bones['hand'+R].add(hw);if(R==='R')handWrapR=hw;}
  // shirt collar (rigid on chest) + sweater neckline rib
  {const shirt=new THREE.MeshStandardMaterial({color:new THREE.Color().setRGB(0.16,0.28,0.5,THREE.SRGBColorSpace),roughness:0.7});
   const rib=new THREE.MeshStandardMaterial({color:new THREE.Color().setRGB(0.56,0.55,0.52,THREE.SRGBColorSpace),roughness:0.95});
   class Ell extends THREE.Curve{constructor(rx,rz,y,lift,z0){super();Object.assign(this,{rx,rz,y,lift,z0});}getPoint(u,o=new THREE.Vector3()){const a=u*Math.PI*2;return o.set(Math.sin(a)*this.rx,this.y+this.lift*Math.max(0,-Math.cos(a))-0.006*Math.max(0,Math.cos(a)),Math.cos(a)*this.rz+this.z0);}}
   const ribG=new THREE.TubeGeometry(new Ell(0.078,0.07,1.472-J.chest[1],-0.008,-0.012),80,0.011,12,true);const rm=new THREE.Mesh(ribG,rib);rm.castShadow=true;bones.chest.add(rm);
   const colG=new THREE.TubeGeometry(new Ell(0.066,0.059,1.497-J.chest[1],-0.012,-0.012),80,0.0075,12,true);const cm=new THREE.Mesh(colG,shirt);cm.castShadow=true;bones.chest.add(cm);
   for(const s of[-1,1]){const sh=new THREE.Shape();sh.moveTo(0,0);sh.lineTo(0.034,-0.004);sh.lineTo(0.03,-0.03);sh.lineTo(0.004,-0.012);sh.lineTo(0,0);
     const g=new THREE.ExtrudeGeometry(sh,{depth:0.002,bevelEnabled:true,bevelThickness:0.0015,bevelSize:0.0015,bevelSegments:2});
     const m=new THREE.Mesh(g,shirt);m.position.set(s*0.006,1.49-J.chest[1],0.052);m.rotation.set(-0.5,s<0?Math.PI:0,s*-0.15);if(s<0)m.scale.x=1;bones.chest.add(m);}}
  // gun in right hand: gun +X -> hand -Y, gun +Y -> hand +Z, gun +Z -> hand -X
  const gun=buildGun();const M=new THREE.Matrix4().makeBasis(new THREE.Vector3(0,-1,0),new THREE.Vector3(0,0,1),new THREE.Vector3(-1,0,0));
  gun.group.quaternion.setFromRotationMatrix(M);gun.group.position.set(0.031,-0.155,0.06);
  const gw=handWrapR;gw.add(gun.group);
  console.log('char built',((performance.now()-t0)/1000).toFixed(1)+'s', geo.attributes.position.count,'verts');
  const HANG={};for(const r of Object.keys(THETA))HANG[r]=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1),-THETA[r]);
  return {root,bones,body,muzzle:gun.muzzle,gunWrap:gw,gun:gun.group,J,HANG,CHAIN};
}
