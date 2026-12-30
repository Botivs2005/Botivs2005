// Original pixel scenery for the calendar. No game sprites or remote resources.
const {createCanvas}=require('@napi-rs/canvas');
const fs=require('node:fs');
const canvas=createCanvas(480,232),c=canvas.getContext('2d');
let seed=58251;
const R=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const int=(a,b)=>a+Math.floor(R()*(b-a+1));
const one=arr=>arr[int(0,arr.length-1)];
const b=(x,y,w,h,col)=>{c.fillStyle=col;c.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))};
function ramp(y,z,...colors){let g=c.createLinearGradient(0,y,0,z);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
function glow(x,y,r,col){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');b(x-r,y-r,2*r,2*r,g)}
function o(x,y,w,h,col){for(let j=-h;j<=h;j++){let i=Math.round(w*Math.sqrt(1-(j/(h+.2))**2));b(x-i,y+j,i*2+1,1,col)}}
function poly(col,...p){
  for(let y=0;y<210;y++){
    let xs=[];
    for(let i=0;i<p.length;i+=2){
      let j=(i+2)%p.length;
      if((p[i+1]<=y)!=(p[j+1]<=y))xs.push(Math.round(p[i]+(y-p[i+1])*(p[j]-p[i])/(p[j+1]-p[i+1])));
    }
    xs.sort((a,b)=>a-b);
    for(let i=0;i<xs.length;i+=2)b(xs[i],y,xs[i+1]-xs[i],1,col);
  }
}
const dark='#070d24';
b(0,0,480,210,ramp(0,155,'#050922','#091336','#14235d','#274296','#a578b6'));
glow(290,126,126,'#5e3bba4a');glow(66,106,65,'#3040b94d');
// Keep the sky and foreground separate so ribbons travel behind the mountains.
for(let i=0;i<480;i++)R();
for(let i=0;i<750;i++){
  let x=int(0,479),y=int(0,133);
  const pixel=one(y>98||y<23?['#738ddd','#b7ddfb','#eee2ff','#98e4ff']:['#36508e','#5b66a8','#8ca1d1','#2367b3']);
  if(y>34||x>438||y<6)b(x,y,1,1,pixel);
}
for(let [x,y] of [[6,74],[398,101],[42,102],[164,110],[260,106],[217,19],[467,34],[231,98],[301,109],[457,88]]){
  glow(x,y,6,'#82e5ff55');b(x-2,y,5,1,'#a2ccff');b(x,y-2,1,5,'#dffbff');
}
// Crescent above the eastern ridge.
glow(454,16,24,'#92d3ff6a');o(454,16,11,11,'#ffdea3');o(454,15,10,10,'#fff6d2');
o(450,12,10,10,'#101d44');b(458,19,2,2,'#ffe5b8');b(455,22,2,1,'#ffe1ac');
const write=(name,art)=>fs.writeFileSync(require('node:path').resolve(__dirname,'../art/'+name+'.png'),art.toBuffer('image/png'));
write('stars',canvas);
c.clearRect(0,0,480,232);
for(let i=0;i<40;i++){
  const x=int(0,480),y=int(120,146);
  b(x,y,int(12,48),1,'#e1a3e68a');b(x+6,y-1,int(3,19),1,'#9180d644');
}
function range(points,palette){
 let z=0;
 for(let i=1;i<points.length;i++){
  let [x0,y0]=points[i-1],[x1,y1]=points[i];
  for(let x=x0;x<x1;x++){
   z=z*.7+(R()-.5)*2;
   const y=Math.round(y0+(y1-y0)*(x-x0)/(x1-x0)+z);
   let bright=y1<y0;
   b(x,y,1,169-y,palette[0]);
   let k=Math.max(2,Math.round((Math.sin(x*.37)+1)*4+int(2,6)));
   b(x,y,1,bright?k:Math.round(k*.3),palette[1]);
   b(x,y,1,bright?int(1,4):1,palette[2]);
   if(bright&&R()<.8)b(x,y+int(5,9),1,int(1,4),palette[1]);
  }
 }
}
range([[0,119],[57,139],[99,116],[116,126],[137,119],[184,142],[196,135],[219,142],[241,132],[258,137],[310,112],[343,131],[363,121],[385,136],[412,119],[436,125],[480,102]],['#4e559f','#827dcd','#c6afef']);
range([[0,119],[28,132],[58,117],[96,134],[128,146],[190,127],[215,142],[239,148],[263,137],[277,143],[321,129],[370,142],[388,137],[418,143],[461,120],[480,122]],['#263671','#4758a0','#767ed1']);
// Ruined lookout above the lake.
for(let [x,y,w,h] of [[274,131,7,17],[281,120,12,28],[296,132,5,13]]){
 b(x,y,w,h,'#1b2c68');b(x,y,3,h,'#5160a1');b(x+w-3,y,3,h,'#142156');
 for(let j=0;j<h;j+=5){b(x-1,y+j,w+2,1,'#0e1747');b(x+2,y+j+2,1,2,j===10?'#ffcd7b':'#192755')}
 b(x-2,y-2,w+4,2,'#28386b');for(let j=0;j<w+1;j+=4)b(x+j-1,y-4,2,2,'#293970')
}
range([[0,126],[24,138],[45,128],[93,144],[115,136],[156,149],[180,143],[249,155],[290,139],[316,148],[367,130],[391,145],[443,129],[480,137]],['#172558','#273c74','#46558e']);
function spruce(x,y,h,col,rim){
 b(x,y-h,1,h,col);
 for(let j=1;j<h;j++){
   const l=h/6, w=Math.round(j*.115+j%l*.49);
   b(x-w,y-h+j,2*w+1,1,col);
   if(R()>.4)b(x+(x>242?-w:w),y-h+j,int(1,2),1,rim);
   if(R()>.52)b(x-w+int(0,w*2),y-h+j,1,2,col);
 }
}
for(let x=0;x<480;x+=int(1,3))spruce(x,159,int(3,9)+Math.round(Math.abs(x-240)/16),'#12204a','#283c76');
b(0,158,480,72,ramp(158,228,'#5184d3','#234b99','#152a60','#122147'));
for(let i=0;i<475;i++){
  const y=int(158,221),x=int(30,440);
  b(x,y,int(1,14),1,one(['#6098de9b','#15276e83','#0c265799','#96eef459']));
}
for(let i=0;i<90;i++)b(int(215,250),int(159,211),int(2,8),1,one(['#93f5e490','#b4c5ffcf','#7eaaebac']));
for(let side of [-1,1]){
  let X=x=>side===1?x:479-x;
  for(let i=0;i<188;i++){
    let y=Math.round(155+14*i/188+Math.sin(i*.071)*1.5);
    b(X(i),y,1,170-y,'#0b193e');
    if(i%4===0)spruce(X(i),y+1,Math.round(int(8,41)*(1-i/188))+3,'#0e1b41','#1b387a');
    b(X(i),170,2,1,'#081530');
    if(R()>.91)b(X(i),y+int(-2,3),1,1,'#ffbe77')
  }
  for(let i=0;i<129;i++){
    const y=156+Math.round(i/5)+int(0,3);
    b(X(i),y,1,188-y,'#08122e');
    if(i%9===1)spruce(X(i),y+3,Math.round((129-i)*.37)+int(3,21),'#070f29','#13295b');
  }
  for(const [x,h] of [[4,106],[14,78],[26,68],[41,59],[63,45]])spruce(X(x),180,h,dark,'#182c61');
}
// A strip of reflected moonlight and near-bank pines gives the flyover clear air.
for (let i=0;i<180;i++){
  const y=int(174,217),x=int(122,349);
  b(x,y,int(1,12),1,one(['#6098de9b','#15276e83','#0c265799','#96eef459']));
}
for(const side of [1,-1]){
  const X=x=>side===1?x:479-x;
  for(let i=0;i<168;i++){
    let y=Math.round(172+32*i/168+2*Math.cos(.068*i));
    b(X(i),y,1,206-y,'#091734');
    if(i%5===1)spruce(X(i),y+1,Math.round((1-i/168)*int(13,42))+5,'#08132f','#152958');
  }
}
c.translate(0,22);
// Pine-floored banks and a curved beach.
for(let x=0;x<480;x++){
  const y=Math.round(195-24*Math.min(1,Math.abs((x-238)/160))**1.45+1.5*Math.sin(x*.059));
  b(x,y,1,211-y,'#0a1b30');b(x,y,1,int(2,6),'#144654');
  for(let j=0;j<4;j++)b(x,int(y,209),int(1,6),1,one(['#154356','#112a41','#0d394d','#0d243c']));
  if(x>180&&x<299)continue;
  b(x,y-int(0,3),1,int(2,5),one(['#288277','#174c5b','#1d645a']));
}
// An amber ridge tent, guy ropes and folded doorway.
glow(408,169,50,'#ff993952');
poly('#050d24',353,182,397,136,438,140,467,182,401,186);
poly('#7d303d',359,180,397,138,437,142,463,180,407,183);
poly('#bf4932',400,140,436,143,462,179,423,181);
poly('#ea6432',397,139,435,142,441,151,404,148);
poly('#ffb241',362,178,397,139,420,181);
poly('#ed7434',363,178,398,140,376,178);
poly('#3c1f3a',373,180,396,146,409,182);
poly('#100f2b',380,180,395,151,398,180);
poly('#f6923d',396,147,396,178,407,182);
poly('#ffdb76',398,144,419,178,414,178);
poly('#9f3c30',416,156,440,159,456,178,442,180);
poly('#6a2836',420,168,454,177,427,179);
b(393,135,2,6,'#171326');b(361,179,60,2,'#7f3441');b(420,181,42,2,'#392139');
for(let i=0;i<36;i++){b(396-i*1.52,140+i*1.22,2,1,'#faca8499');b(437+i,144+i,2,1,'#ffb68399')}
for(let x of [342,473])b(x,178,2,6,'#604335');
glow(335,184,48,'#ff792ba3');o(335,189,25,4,'#532838');
for(let i=0;i<13;i++){
 let x=335+16*Math.sin(.5*i),y=188+4*Math.cos(.5*i);
 o(x,y,4,2,'#39243a');b(x-3,y-1,4,1,'#a65a42')
}
for(let i=0;i<17;i++){b(323+i,184+i*.3,4,3,'#682833');b(344-i,184+i*.25,4,2,'#ae4932')}
for(let i=0;i<260;i++){
 const x=int(0,480), y=int(196,209);
 b(x,y,1,int(2,4),one(['#114550','#248574','#0f3348','#15595d']));
 if(i%7===1){b(x-1,y-1,3,2,'#ff8b67');b(x,y-1,1,1,'#fff9a6')}
}
for(let [x,y] of [[66,183],[82,175],[91,191],[204,197],[300,182],[120,198],[447,190],[355,197]]){
 glow(x,y,6,'#ffbb514d');b(x-1,y-2,3,3,'#ffaf50');b(x,y-1,1,2,'#ffefd2')
}
for(let i=0;i<480;i++)b(i,208-int(0,4),1,8,'#060f24');
fs.writeFileSync(require('node:path').resolve(__dirname,'../art/night.png'),canvas.toBuffer('image/png'));

