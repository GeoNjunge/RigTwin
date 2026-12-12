// Geometry in illustrative metres. No manufacturer dimensions implied.
export const palette={red:'#b93435',white:'#e3e4df',steel:'#647786',dark:'#35434b',yellow:'#e7b63d',blue:'#287e9c',mud:'#92714a'};
const {red,white,steel,dark,yellow,blue,mud}=palette;
export function build(id,row=null,phase=0){const parts=[]; const box=(x,y,z,w,h,d,c=steel)=>parts.push({type:'box',x,y,z,w,h,d,c}); const rod=(a,b,r,c=steel)=>parts.push({type:'rod',a,b,r,c}); const cyl=(x,y,z,r,h,c=steel)=>rod([x,y,z],[x,y+h,z],r,c); const frame=(x,y,z,w,d)=>{box(x,y,z,w,.22,d,dark); for(const i of [-1,1])box(x+i*w*.38,y-.15,z,.18,.18,d,steel)};
const flange=(y,r=.65)=>cyl(0,y,0,r,.15,dark);
switch(id){
case 'derrick':{frame(0,2,0,8,7);for(const x of [-3,3])for(const z of [-2.5,2.5])rod([x,0,z],[x,2,z],.18,dark);const corner=(i,j,k)=>[i*(3.2-.11*k),2+k*2,j*(2.7-.09*k)];for(let k=0;k<12;k++){let c=k%4<2?red:white;for(const i of [-1,1])for(const j of [-1,1]){let a=corner(i,j,k),b=corner(i,j,k+1);rod(a,b,.10,c);rod(a,corner(-i,j,k),.065,c);rod(a,corner(i,-j,k),.065,c);rod(a,corner(-i,j,k+1),.045,c);rod(a,corner(i,-j,k+1),.045,c)}}box(0,26,0,3.8,.4,3.2,dark);box(0,15,2,3,.18,1.5,yellow);rod([0,26,0],[0,9,0],.035,dark);break;}
case 'top_drive':box(0,2.4,0,1.4,1.8,1.1,red);box(0,3.5,0,1.1,.45,.9,dark);cyl(0,.5,0,.24,1.1,dark);for(const x of [-.9,.9])rod([x,.4,0],[x,4,0],.1,steel);for(let i=0;i<6;i++)box(.73,1.7+i*.25,0,.12,.08,1.15,steel);break;
case 'drawworks':frame(0,.2,0,4,2.8);rod([-1.4,1.3,0],[1.4,1.3,0],.72,dark);for(const x of [-1.4,1.4])rod([x-.12,1.3,0],[x+.12,1.3,0],.88,steel);for(let i=0;i<16;i++)rod([-1.2+i*.15,1.3,0],[-1.15+i*.15,1.3,0],.74,steel);box(1.8,1,0,.8,1.1,1.2,blue);break;
case 'drillstring':for(let i=0;i<5;i++){cyl(0,i*1.5,0,.17,1.5,steel);cyl(0,i*1.5+.05,0,.23,.2,dark)}cyl(0,-.5,0,.36,.5,yellow);for(let i=0;i<5;i++){let a=i*Math.PI*2/5;rod([0,-.45,0],[.43*Math.cos(a),-.65,.43*Math.sin(a)],.13,dark)}break;
case 'mud_pump':frame(0,.2,0,5,2.7);box(-.6,1,0,2.5,1.4,1.8,red);box(1.15,1,0,1,1.1,1.9,steel);for(const z of [-.65,0,.65]){rod([.9,1.55,z],[1.9,1.55,z],.22,dark);cyl(1.7,1.55,z,.2,.55,steel)}rod([1.7,2.1,-.8],[1.7,2.1,.8],.15,blue);rod([-2.3,1,0],[-1.6,1,0],.55,blue);break;
case 'motor':frame(0,.2,0,3.5,2);rod([-1.2,1,0],[1.2,1,0],.7,blue);for(let i=0;i<12;i++){let a=i*Math.PI/6;rod([-1,1+.72*Math.cos(a),.72*Math.sin(a)],[1,1+.72*Math.cos(a),.72*Math.sin(a)],.055,steel)}rod([1.2,1,0],[1.8,1,0],.15,dark);box(0,1.8,0,.7,.35,.7,dark);break;
case 'mud_tank':frame(0,.2,0,6,3);box(0,.45,0,5.8,.25,2.8,blue);for(const x of [-2.9,2.9])box(x,1.3,0,.15,1.8,2.8,blue);for(const z of [-1.4,1.4])box(0,1.3,z,5.8,1.8,.15,blue);box(0,row&&Number.isFinite(row.tank_volume_m3)? .58+1.5*Math.max(0,Math.min(1,row.tank_volume_m3/60)):1.4,0,5.5,.08,2.5,mud);for(const x of [-1.5,1.5]){box(x,2.2,0,.25,.2,2.8,steel);cyl(x,2.3,0,.25,.35,dark);rod([x,1.4,0],[x,2.3,0],.07,steel)}break;
case 'shale_shaker':frame(0,.2,0,4,2.8);for(const x of [-1.5,1.5])for(const z of [-1,1])cyl(x,.4,z,.16,.55,dark);box(0,1.1,0,3.5,.2,2.4,steel);for(let i=0;i<15;i++)box(-1.65+i*.23,1.24,0,.035,.04,2.3,dark);for(const z of [-1.2,1.2])box(0,1.5,z,3.6,.6,.12,red);box(-.7,2,0,.8,.45,.8,blue);break;
case 'iron_roughneck':frame(0,.2,0,3,2);box(-.9,1.5,0,.6,2.6,.7,red);for(const y of [1.2,2]){rod([-.9,y,0],[.5,y,0],.2,steel);for(const z of [-.4,.4])box(.65,y,z,.8,.35,.35,yellow)}break;
case 'bop':cyl(0,0,0,.45,3.5,steel);for(const y of [.25,1.3,2.4,3.3])flange(y);for(const y of [.8,1.9]){box(0,y,0,1.3,.65,1.1,red);rod([-1.2,y,0],[1.2,y,0],.3,dark)}cyl(0,2.8,0,.65,.45,red);break;
case 'christmas_tree':cyl(0,0,0,.35,3.2,steel);for(const y of [.2,1,1.8,2.7,3.1])flange(y,.48);for(const y of [1.4,2.3]){box(0,y,0,.65,.55,.65,red);rod([-1.1,y,0],[1.1,y,0],.16,steel);for(const x of [-1.1,1.1])rod([x,y,-.25],[x,y,.25],.27,red)}break;
case 'sensor':cyl(0,0,0,.16,.65,steel);cyl(0,.65,0,.42,.24,dark);rod([-.55,1.1,0],[.55,1.1,0],.42,blue);rod([.55,1.1,0],[.62,1.1,0],.3,dark);box(0,1.5,0,.45,.2,.45,steel);break;
}
// Animated markers are illustrative, not mechanical position measurements.
const speed=id==='motor'?row?.load_pct:id==='mud_pump'?row?.pump_rpm:row?.rpm;
if(Number.isFinite(speed)&&speed>0){const a=phase*Math.min(speed,150)/60*2*Math.PI;
 if(id==='top_drive'||id==='drillstring'){const y=id==='top_drive'?.8:-.45;rod([0,y,0],[.48*Math.cos(a),y,.48*Math.sin(a)],.065,yellow);}
 if(id==='motor')rod([1.81,1,0],[1.81,1+.28*Math.cos(a),.28*Math.sin(a)],.055,yellow);
 if(id==='mud_pump')for(const z of [-.65,0,.65])rod([1.9,1.55,z],[2.15+.18*Math.sin(a+z*3),1.55,z],.12,yellow);
}return parts;}

// Illustrative site coordinates, not surveyed Amosing layout.
export const siteLayout=[
 ['derrick',0,0,0],['top_drive',0,12,0],['drillstring',0,2,0],
 ['bop',0,-1.6,0],['drawworks',-5,0,0],['iron_roughneck',2,2,1],
 ['mud_pump',-10,0,8],['motor',-14,0,8],['mud_tank',-10,0,14],
 ['shale_shaker',-3,0,14],['sensor',-8,2,8],['christmas_tree',15,0,-8]
];
export function buildSite(row=null,phase=0){
 const parts=[];
 const box=(x,y,z,w,h,d,c)=>parts.push({type:'box',x,y,z,w,h,d,c});
 const pipe=(a,b,c)=>parts.push({type:'rod',a,b,r:.12,c});
 // Thin pad tiles leave the well centre open for a schematic cutaway.
 box(-11,-.35,0,20,.5,38,'#b99a70');box(11,-.35,0,20,.5,38,'#b99a70');
 box(0,-.35,-10,2,.5,18,'#b99a70');box(0,-.35,10,2,.5,18,'#b99a70');
 for(const [id,x,y,z] of siteLayout){for(const p of build(id,row,phase)){parts.push(p.type==='box'?{...p,asset:id,x:p.x+x,y:p.y+y,z:p.z+z}:{...p,asset:id,a:p.a.map((v,i)=>v+[x,y,z][i]),b:p.b.map((v,i)=>v+[x,y,z][i])});}}
 function flowMarker(a,b,q){if(!Number.isFinite(q)||q<=0)return;const t=(phase*q/50)%1;const v=a.map((x,i)=>x+(b[i]-x)*t);box(...v,.25,.25,.25,'#f5d86b');}
 // Schematic circulation route, supply blue and return ochre.
 for(const [a,b] of [[[-10,1,12],[-10,1,9]], [[-8,2,8],[-4,2,8]],[[-4,2,8],[-4,2,0]],[[-4,2,0],[-4,12,0]],[[-4,12,0],[0,12,0]]]){pipe(a,b,'#258dbb');flowMarker(a,b,row?.flow_in_lps);}
 for(const [a,b] of [[[0,0,0],[0,0,14]],[[0,0,14],[-3,1,14]],[[-5,1,14],[-7,1,14]]]){pipe(a,b,'#a87536');flowMarker(a,b,row?.flow_out_lps);}
 pipe([0,-2,0],[0,-12,0],'#566c79');
 box(15,.05,-8,7,.15,7,'#777b76');
 // Pipe storage and generic control cabin; no assigned measurements.
 for(let i=0;i<6;i++)pipe([5,.45,5+i*.5],[13,.45,5+i*.5],'#647786');
 box(7,1.5,-5,4,3,3,'#e3e4df');box(7,2,-3.47,2.8,.8,.08,'#287e9c');
 return parts;
}
