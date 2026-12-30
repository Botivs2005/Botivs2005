// Resample the two provided animated sprites at their native pixel grid.
const sharp=require('sharp'), path=require('path')
async function sheet(file,key,w,h,startX,startY,step,num){
 const gif=sharp(path.join(process.argv[2],file+'.gif'),{animated:true})
 const m=await gif.metadata(), pixels=await gif.ensureAlpha().raw().toBuffer()
 const total=m.delay.reduce((a,b)=>a+b), out=Buffer.alloc(w*h*num*4)
 for(let f=0;f<num;f++){
  let frame=0,t=f*total/num
  while(frame<m.pages-1 && t>=m.delay[frame])t-=m.delay[frame++]
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const off=4*((frame*m.pageHeight+Math.floor(startY+(y+.5)*step))*m.width+Math.floor(startX+(x+.5)*step))
   const r=pixels[off],g=pixels[off+1],b=pixels[off+2]
   if(!pixels[off+3] || (key==='dex'?g>r*1.9&&g>b*1.45&&b>20&&r>22:g>r*1.15&&g>b*2.5))continue
   const dest=4*(y*w*num+f*w+x)
   out[dest]=r*.90+4;out[dest+1]=g*.91+6;out[dest+2]=Math.min(255,b*.94+18);out[dest+3]=255
  }
 }
 await sharp(out,{raw:{width:w*num,height:h,channels:4}}).png({palette:true,dither:0}).toFile(path.resolve(__dirname,'../art/'+key+'.png'))
}
;(async()=>{await sheet('download','lapras',81,75,0,0,4,43);await sheet('c4790d51144295.58e69aa3815d6','dex',90,68,324,125,8.3,120)})()
