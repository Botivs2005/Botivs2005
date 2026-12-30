// Two independent loops. Heat travels up through the flame faster than its edges drift.
const sharp=require('sharp'), path=require('path')
const {sin,cos,abs,round,exp,PI,max,min,hypot}=Math
async function draw(camp){
 const w=32,h=32,N=32,buf=Buffer.alloc(w*N*h*4)
 const colors=(camp?['d83524','ff5422','ff9220','ffcd35','fff68a','fffed2']:
 ['a12740','ec3542','ff7025','ffae25','ffdf54','fff6b4']).map(c=>Buffer.from(c+'ff','hex'))
 for(let f=0;f<N;f++){
  const t=2*PI*f/N+(camp?1.9:0)
  function put(x,y,i){
   if(x>=0&&x<w&&y>=0&&y<h)colors[i].copy(buf,4*(y*w*N+f*w+x))
  }
  for(let y=0;y<30;y++)for(let x=0;x<w;x++){
   const z=29-y,u=x-15.5,q=max(0,(z-3)/25)
   const wind=q*(3.8*sin(2*t-z*.24)+2.6*sin(3*t-.42*z)+1.2*sin(5*t-.53*z))
   const root=1-hypot(u/11.6,(z-7)/7.6)
   let heat=root+.045*sin(t*4+u*.48-z*.7)
   for(let j=-1;j<=1;j++){
    const a=abs(j),phase=t*(3+j)+j*2.7
    const height=25-8*a+3.1*sin(phase)+1.6*cos(5*t+j*4)
    if(z<5||z>height)continue
    const v=(z-5)/(height-5)
    const center=wind+j*(6.8+3.1*v)+1.8*v*sin(phase*2-v*6)
    const radius=(8.1-3.1*a)*(1-v)**.8*(1+.24*sin(4*t-z*.62+j*2)+.13*sin(6*t-z*.91))
    const b=(radius-abs(u-center))/(6.4-1.6*a)
    heat=max(heat,b*(1-.46*v)-.09*a)
   }
   if(heat<0)continue
   const core=1-hypot((u-wind*.55-sin(t*4-z*.8))/(5.6+.8*sin(4*t)),(z-6)/(6.1+1.6*sin(5*t)))
   const shade=core>.28?5:core>0?4:heat>.70?3:heat>.39?2:heat>.15?1:0
   put(x,y,shade)
  }
  for(let i=0;i<5;i++){
   const v=(f*(i%2+1)/N+.213*i)%1
   const x=round(15.5+(i%2?1:-1)*(7+i*.65)+2*sin(t*2+i+v*4))
   const y=round(17-v*16)
   if(v<.87){put(x,y,v>.65?1:3);if(v<.53)put(x,y+1,1)}
  }
 }
 await sharp(buf,{raw:{width:w*N,height:h,channels:4}}).png({palette:true,dither:0}).toFile(path.resolve(__dirname,'../art/'+(camp?'campfire':'streak')+'.png'))
}
Promise.all([draw(false),draw(true)])
