// Pixel contour poses based on the supplied lavender sprite. The contact points stay fixed.
const sharp=require('sharp'), path=require('path')
const {sin,cos,round,max,min,exp}=Math
const W=64,H=52,N=32, data=Buffer.alloc(W*N*H*4)
const palette=['00000000','241633ff','764294ff','9a51beff','be71e0ff','ce81ecff','edb4faff','ffe0faff','ffafe1ff','ffd69aff'].map(c=>Buffer.from(c,'hex'))
for(let f=0;f<N;f++){
 const t=2*Math.PI*f/N, sway=2.3*sin(t), lift=1.6*cos(2*t+.45)
 const left=5*((1+sin(t-.9))/2)**3,right=5*((1-sin(t+.5))/2)**3
 const knots=[[6,39],[5,35],[6,31],[10,27],[12,21],[9-left*.5,16-left],[9-left*.5,12-left],[12,9-left],[19+sway,10-lift],[25+sway,5-lift],[29+sway,5-lift],[33+sway,8-lift],[39+sway,6+sin(t)],[43+sway,7+sin(t)],[47,13-right*.5],[53+right*.5,15-right],[54+right*.5,19-right],[51,24],[53,29],[58,35],[58,40],[55,43],[50,44],[45,42],[41,43],[36,47],[25,47],[19,43],[16,42],[12,44],[8,43]]
 const grid=Array.from({length:H},()=>Array(W).fill(0))
 const curve=[]
 for(let i=0;i<knots.length;i++){
   const a=knots[i],b=knots[(i+1)%knots.length],c=knots[(i+2)%knots.length]
   for(let j=0;j<10;j++){let v=j/10,u=1-v;curve.push([0,1].map(k=>.5*u*u*a[k]+(.5+v*u)*b[k]+.5*v*v*c[k]))}
 }
 for(let y=0;y<H;y++){
   let hits=[]
   curve.forEach(([x1,y1],i)=>{let [x2,y2]=curve[(i+1)%curve.length];if((y1>y)!=(y2>y))hits.push(x1+(x2-x1)*(y-y1)/(y2-y1))})
   hits.sort((a,b)=>a-b)
   for(let j=0;j<hits.length;j+=2)for(let x=round(hits[j]);x<round(hits[j+1]);x++)grid[y][x]=4
 }
 const inside=(x,y)=>grid[y]?.[x]>0
 const put=(x,y,c)=>palette[c].copy(data,4*(y*N*W+f*W+x))
 for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(inside(x,y)){
   let shade=y<18+2*cos(x*.3-t)?5:4
   if(!inside(x-2,y-3))shade=6
   if(y>37+2*sin(.19*x+t)||!inside(x+3,y+4))shade=3
   if(!inside(x,y+2))shade=2
   if(!inside(x-2,y)&&y>20&&y<36)shade=8
   if(!inside(x-1,y)||!inside(x+1,y)||!inside(x,y+1)||!inside(x,y-1))shade=1
   put(x,y,shade)
 }
 function box(x,y,w,h,c){for(let i=0;i<w;i++)for(let j=0;j<h;j++)put(round(x)+i,round(y)+j,c)}
 let x=20+1.6*sin(t-.4),y=18-1.6*cos(2*t-.2)
 for(let i of [0,11])box(x+i,y+(i?1:0),f===24||f===25?3:2,f===24||f===25?1:2,1)
 box(x+1,y+5,2,1,1);box(x+3,y+6,7,1,1);box(x+10,y+5,2,1,1)
 box(13-left*.35,12-left,3,2,7);box(12-left*.35,13-left,2,2,7)
 box(26+sway,8-lift,4,2,7);box(24+sway,9-lift,2,2,6)
 box(39+sway,9+sin(t),3,2,6)
}
sharp(data,{raw:{width:W*N,height:H,channels:4}}).png({palette:true,dither:0}).toFile(path.resolve(__dirname,'../art/ditto.png'))
