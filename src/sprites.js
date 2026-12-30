// Pixel maps from the supplied Snorlax meadow illustration.
// One cell in the artwork is one unit in each rig. Build once using Node and sharp.
const sharp=require('sharp');
const path=require('node:path');
const sleep=require('./snorlax.json');
const {sin,cos,round,floor,PI,max,min}=Math;
const smooth=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
function turn(x,y,x0,y0,angle){
  const u=x-x0,v=y-y0;
  return [x0+u*cos(angle)-v*sin(angle),y0+v*cos(angle)+u*sin(angle)];
}
function sleeper(t,put){
  const rise=(1-cos(t+.21*sin(t)))*.5;
  const twitch=max(0,cos(t-4.9))**22;
  const armLift=max(0,sin(t+.7))**4;
  // Let the air out a little more slowly than the inhale. Both feet stay planted.
  for(let y=0;y<55;y++)for(let x=0;x<81;x++){
    const sx=x-37,sy=y-23;
    const foot=(x<14&&y>26)||(x>=34&&x<50&&y>=34);
    const head=y<25 && x>=44;
    const paw=x>64&&y>23;
    const amount=smooth((33-y)/9)*smooth((x-8)/17)*smooth((45-x)/18);
    let u=x,v=y;
    if(head){
      // Keep the jaw and both cheeks fixed against the bank.
      v+=1.2*twitch*smooth((6-y)/3);
    }else if(paw){
      [u,v]=turn(x,y,61,28,.085*armLift);
    }else if(!foot){
      v+=(4.3-2.7*smooth((x-40)/16))*rise*amount;
      u-=sx*.052*amount*rise*smooth((44-x)/10);
    }else if(x<14){
      [u,v]=turn(x,y,8,43,.062*twitch);
    }
    put(x+3,y+7,round(u),round(v));
  }
}
async function sheet(name,w,h,source,pose){
  const n=32;
  const data=Buffer.alloc(w*n*h*4);
  const colors=Object.fromEntries(Object.entries(source.pal).map(([id,color])=>[id,Buffer.from(color+'ff','hex')]));
  for(let i=0;i<n;i++){
    pose(2*PI*i/n,(x,y,u,v,key)=>{
      const rgba=colors[key||source.rows[v]?.[u]];
      if(rgba)rgba.copy(data,((y*n+i)*w+x)*4);
    });
  }
  await sharp(data,{raw:{width:w*n,height:h,channels:4}}).png({palette:true,dither:0}).toFile(path.resolve(__dirname,'../art/'+name+'.png'));
}
(async()=>{await sheet('sleep',88,64,sleep,sleeper)})()

