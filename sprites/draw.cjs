// Nyx companions. Run with Node 22+ and optionally --toothless or --knight.
const fs=require('node:fs'),z=require('node:zlib')
process.chdir(__dirname)
// Ink, charcoal ramp, inner ears, jade eyes, accessories, preview background.
const knight=process.argv.includes('--knight')?require('./knight.cjs'):null
const name=knight?'knight':process.argv.includes('--toothless')?'toothless':'nyx'
const companion=knight||(name==='toothless'?require('./toothless.cjs'):null)
const prefix=companion?name+'-':''
const colors=(companion?.palette||'000000 08080c 0f0f14 19191f 24242e 31313c 454450 555360 '+
 '42363d 634f51 896d6d 987c77 407050 79b879 b3e69c efffe4 '+
 '862d49 e15362 ff8c83 ffd18c 7edbd1 939bb9 c7d2e3 182231 e4e5ef').split(' ').map(s=>Buffer.from(s,'hex'))
const size=80,count=12
const states=['IDLE','PURRING','TYPING','SLEEPING','VIBING','WATCHING','DRAGGED','STRETCHING','TYPING_MUSIC','YAWN','GROOM','WAVE']
if(knight)states.push(...knight.extra)
const timing=knight?.timing||[[440,260,240,260,260,220,90,110,80,240,280,400],160,80,360,120,240,100,60,80,
 [140,120,110,100,110,160,230,150,120,110,150,190],
 [160,120,110,130,160,120,130,150,110,120,140,160],
 [90,80,80,100,100,110,100,110,90,90,90,100]]
const heads=states.map(()=>[])
const eyes=states.map(()=>[])
// Nine matching pupil tiles, indexed top-left to bottom-right. Each eye
// uses the same rounded green mask, even at the extremes of its gaze.
function gaze(direction,wide){
 const dx=direction%3-1,dy=Math.floor(direction/3)-1
 const mask=wide?['.11111.','1cdddc1','1deeed1','1eeeee1','1deeed1','.1ddd1.','..111..']:
 ['..111..','.1cdc1.','1deeed1','1eeeee1','1deeed1','.1ded1.','..111..']
 return mask.map((row,y)=>[...row].map((c,x)=>{
  if(!'cde'.includes(c))return c
  const u=x-3-dx,v=y-3-dy
  if(u===0&&v===-1)return 'f'
  if(Math.abs(v)<=1&&Math.abs(u)<=1&&(wide||v!==1||!u))return '1'
  return c
 }).join(''))
}
const looks=Array.from({length:18},(_,i)=>(companion?companion.gaze:gaze)(i%9,i>=9))
function draw(m,i){
 if(companion)return companion.draw(m,i,heads,eyes,looks)
 const p=Buffer.alloc(size*size)
 let ox=0,oy=0
 function bar(x,y,w,h,c){
  x+=ox;y+=oy
  if(x<0||y<0||x+w>size||y+h>size)throw Error([m,i,x,y,w,h])
  for(let j=y;j<y+h;j++)p.fill(c,j*size+x,j*size+x+w)
 }
 function tile(x,y,rows){
  for(let [r,row] of rows.entries())for(let [k,a] of [...row].entries())
   if(a!='.')bar(x+k,y+r,1,1,parseInt(a,25))
 }
 function poly(c,...a){
  let pts=[]
  for(let j=0;j<a.length;j+=2)pts.push([a[j],a[j+1]])
  let ys=pts.map(q=>q[1])
  for(let y=Math.min(...ys);y<Math.max(...ys);y++){
   let xs=[]
   pts.forEach(([x1,y1],k)=>{
    let [x2,y2]=pts[(k+1)%pts.length]
    if((y1<=y)!=(y2<=y))xs.push(Math.round(x1+(x2-x1)*(y+.5-y1)/(y2-y1)))
   })
   xs.sort((a,b)=>a-b)
   for(let k=0;k<xs.length;k+=2)bar(xs[k],y,xs[k+1]-xs[k],1,c)
  }
 }
 function oval(x,y,w,h,c){
  for(let j=-h;j<=h;j++){
   const a=Math.round(w*Math.sqrt(1-(j/(h+.25))**2))
   bar(x-a,y+j,a*2+1,1,c)
  }
 }
 // Quadratic arcs with a shaded spine, from root to tip.
 function arc(a,b,c,r){
  let pts=[]
  for(let j=0;j<=48;j++){
   let t=j/48
   pts.push(a.map((v,k)=>Math.round(v*(1-t)**2+2*t*(1-t)*b[k]+t*t*c[k])))
  }
  for(let [d,l,col] of [[0,0,1],[0,1,3],[1,2,4],[-1,2,2]])
   for(let [x,y] of pts)oval(x+d,y,r-l,r-l,col)
  for(let [x,y] of pts.slice(30))bar(x+2,y-1,1,2,5)
  let [x,y]=c;bar(x,y-2,3,1,6)
 }
 const nap=m==3,drag=m==6,stretch=m==7,music=m==4||m==8,type=m==2||m==8
 const t=i*Math.PI/6,s=Math.round(3*Math.sin(t)),b=Math.round(Math.cos(t))
 const bend=stretch?Math.min(5,i,11-i):0
 const yawn=m==9,wash=m==10,wave=m==11
 const lift=[0,3,9,17,24,27,27,26,21,13,5,0][i]
 const gape=yawn?[0,0,1,2,3,4,4,3,2,1,0,0][i]:0
 const lean=wash?[0,1,3,5,5,4,5,5,4,2,1,0][i]:0
 const hx=31+(m==4?s:m==1?Math.sign(s):0)-(nap?5:2*bend)-lean+(wave?Math.floor(lift/9):0)
 const hy=nap?38+b:drag?2:stretch?6+6*bend:music?6+2*Math.round(Math.cos(2*t)):5+(m==1?i%2:b)+lean*2-gape+(type?i%3===0?2:0:0)
 heads[m].push([hx,hy])
 function paw(x,y){
  tile(x-5,y-5,['...11111...','..1455541..','.145334441.','14334222431','13252414231','12242313221','.111111111.'])
 }
 if(nap){
  oval(44,57,28,16-b,1);oval(44,57,26,15-b,4);oval(43,59,26,13-b,3)
  poly(5,39,43,52,42,62,46,67,51,57,46,48,45)
  poly(2,34,52,51,48,60,54,50,54,45,63,62,62,60,69,36,71)
  oval(23,68,10,6,2);paw(18,73);paw(29,74)
 }else if(drag){
  arc([39,60],[64,74],[58+s,47+b],4)
  oval(32,43,13,21,1);oval(32,43,12,20,3);oval(30,43,10,19,2)
  poly(4,39,30,44,39,41,48,39,45,40,38,34,42)
  poly(3,21,34,31,41,27,40,31,45,25,41)
  for(let d of [-1,1]){
   let x=32+7*d,y=70+s*d
   bar(x-4,53,9,y-53,1);bar(x-3,53,7,y-53,3);bar(x-3,53,5,y-53,2)
   paw(x,y);paw(32+d*10,48-d*s)
  }
 }else{
  arc([47,69],[73+b,59+(music?s:0)],[59+s+(wave?3:0),45-3*b-bend*3+(music?2*s:0)-gape],5)
  // Haunches and side light along the back.
  poly(1,19,33,40,30,48,37,53,44,56,53,57,65,54,72,50,74,21,74,16,64,16,57,20,49)
  poly(3,33,32,42,34,49,40,54,51,56,59,53,71,47,72,40,65)
  poly(4,42,35,49,40,53,49,56,60,53,70,51,66,50,62,48,60,50,58,50,52,48,52,48,46)
  poly(5,46,38,50,42,52,49,55,55,55,63,53,60,51,60,54,57,51,51,50,45)
  poly(6,45,37,49,40,50,45,48,43)
  poly(2,41,45,46,52,43,59,46,65,52,73,36,73)
  poly(1,42,53,46,49,43,57,44,65,41,67,39,61)
  poly(2,21,50,26,56,29,73,21,72,17,64,17,58)
  poly(4,21,53,19,61,20,66,17,63,18,57)
  tile(49,52,['.34...','..45..','...56.','....5.'])
  paw(43,72)
  // Breast and throat tufts.
  poly(1,20,29+bend,28,28+bend,39,29+bend,41,30+bend,46,39,43,50,38,57,24,56,18,49,16,41)
  poly(2,21,30+bend,36,29+bend,39,30+bend,45,39,40,49,32,56,23,53,17,42)
  poly(4,21,31+bend,24,33,21,34,22,35,19,38,20,39,17,42,18,37)
  poly(3,18,42,25,49,23,52,19,48)
  poly(4,42,32,45,36,43,46,41,44,38,47,39,45,33,48,36,43,40,38)
  poly(5,43,34,45,37,44,41,42,44,43,39)
  poly(3,22,34,28,35,32,38,38,34,33,40,27,37,28,39)
  tile(26,42,['....33','...33.','.33...','..3...'])
  if(type){
   poly(1,11,64,51,64,56,72,55,76,7,76,6,72)
   poly(5,11,65,51,65,55,73,7,73)
   for(let j=0;j<3;j++)for(let k=0;k<10;k++){
    let x=11-j+k*4,y=65+j*3
    bar(x,y,3,2,3);bar(x,y,3,1,k==0?17:21)
   }
   bar(23,71,16,2,22)
   // Key travel and a short mint flash at contact.
   for(let d of [-1,1])if(d*Math.cos(2*t)>.4){
    let x=d<0?22:38
    bar(x,68,3,2,1);bar(x,69,3,1,20)
    if(i%3===0)bar(x,73,3,1,20)
   }
  }
  for(let d of [-1,1]){
   let x=31+d*4-(bend*2),y=type?62+4*d*Math.round(Math.cos(t*2)):74
   if(type)x+=d*2+Math.sign(s)
   if(m==1)y-=Math.max(0,d*s)
   if((wave||wash)&&d<0&&lift){
    // A bent elbow supports the raised paw as it swings across the cheek.
    let px=wave?27-Math.round(lift*.5)+[0,0,0,0,-3,2,4,-2,-4,0,0,0][i]:27-lean
    let py=74-lift-(wash?Math.round(lift*.45):0)
    arc([24,47],[19,69-lift/4],[px,py-2],5)
    paw(px,py)
    if(wave&&lift>=21)tile(px-4,py-6,['.88.8.88.','.99.9.99.','...888...','..89998..','..89998..','...888...'])
    continue
   }
   let a=d<0?24:37
   poly(1,a-4,47,a+5,48,x+5,y,x-5,y)
   poly(d<0?3:4,a-3,47,a+4,47,x+4,y-3,x-4,y-3)
   poly(2,a-3,47,a+2,45,a+1,53,x+2,y-11,x,y-13,x-3,y-4)
   poly(d<0?4:5,a+3,48,a+5,45,x+3,y-7,x+1,y-10,x+3,y-15)
   if(d>0)tile(a+2,49,['.56','..5','.45','54.','.5.'])
   paw(x,y)
  }
 }
 ox=hx;oy=hy
 if(music){
  for(let y=-4;y<=13;y++)for(let x=-17;x<=17;x++){
   let r=Math.round(Math.hypot(x,y-13))
   if(r>=14&&r<=17)bar(x,y,1,1,[1,18,17,1][r-14])
  }
 }
 // Ear tips, brow and cheek ruffs.
 poly(1,-14,1,-13,0,-10,0,-4,7,4,7,10,0,14,0,14,10,12,14,15,20,11,26,3,30,0,32,-3,30,-11,27,-15,20,-12,13)
 poly(2,-13,2,-10,1,-4,8,4,8,11,1,13,2,12,16,14,20,10,25,2,29,0,31,-3,29,-11,26,-14,20,-11,13)
 for(let d of [-1,1]){
  let q=(c,...a)=>poly(c,...a.map((v,j)=>j%2?v:v*d))
  q(3,13,2,10,2,3,12,8,10,12,14)
  q(8,13,2,10,3,7,8,10,9,9,10,12,12)
  q(9,12,2,10,3,8,6,11,6,8,8,11,9,12,7)
  q(10,12,3,10,3,9,5,11,5,10,6,12,6)
  q(2,12,9,8,9,6,10,10,10,10,12)
  q(4,14,16,11,13,8,13,11,15,10,17,13,19,15,19)
  q(4,14,20,10,20,13,21,11,22,10,25,13,23)
  q(3,4,22,7,23,11,22,8,25,11,25,6,27,3,27)
  q(5,10,16,8,14,5,15,7,16,10,18)
  q(3,1,14,5,10,3,14,2,17)
  q(3,2,27,5,28,9,26,3,30,0,31)
 }
 tile(-4,6,['..34443..','345666543','..3333...'])
 tile(-7,13,['...3.......3..','..45......345.','.3465.....4653','..43...3...43.','.......3......'])
 tile(-3,22,['..3..3.','...3...','..5665.','..345..','...4...','..313..','.33.33.'])
 // A quick ear flick, local to the ear so hats stay registered.
 if((m===0||nap||m===5)&&i>=2&&i<=4){
  const n=i===3?3:1
  for(let y=0;y<8;y++){
   let k=(hy+y)*size+hx-14,delta=Math.round(n*(8-y)/8)
   const edge=k+4+y
   p.copyWithin(k-delta,k,edge)
   p.fill(y<6?1:2,edge-delta,edge)
  }
 }
 const shut=nap||bend>2||gape>0||lean>=3||m===0&&i===7
 const smile=m===1||m===4&&i>=4&&i<=7
 const half=m===0&&(i===6||i===8)||yawn&&(i===1||i===10)
 const top=16+(type?1:0)
 eyes[m].push(shut||smile||half?null:top)
 for(let d of [-1,1]){
  let a=d*6-3
  if(shut)tile(a,19,['11...11','.11111.','..555..'])
  else if(smile)tile(a,18,['..555..','.11111.','11...11','3.....3'])
  else if(half)tile(a,19,['1111111','.cdddc.','..111..'])
  else tile(a,top,looks[(m===5?9:0)+4])
 }
 if(gape){
  oval(0,26+gape,4,gape+2,2)
  oval(0,27+gape,3,gape,1)
  oval(0,27+gape,2,Math.max(0,gape-1),8)
  bar(-1,26+2*gape,3,1,17)
  if(gape>=3){bar(-2,27,1,2,22);bar(2,27,1,2,22)}
 }
 if(wash&&lean>=4){
  if(i===4||i===7)tile(-3,28,['hhh','hih','.h.'])
  else if(i===5||i===6) paw(-6,24+(i-5)*3)
 }
 if(music)for(let a of [-18,12])tile(a,13,['..111..','.1ihi1.','1ihhhg1','1ihggg1','1ihg1g1','1ihg1g1','1ihg1g1','1ihggg1','1hhggg1','.1ggg1.','..111..'])
 ox=oy=0
 if(nap){
  arc([65,56],[72,74],[34+s,69+b],5)
  tile(45+Math.floor(i/2),27-2*i,['kkkkk','...k.','..k..','.k...','kkkkk'])
 }
 if(wave&&i>=4&&i<=7)tile(6,32-i,['..j..','..j..','jjjjj','..j..','..j..'])
 if(music&&i>=3&&i<=9)tile(5,34-2*i,['..jjj','..j.j','..j..','jjj..','jj...'])
 if(m==1&&i>=4&&i<=9)tile(9,33-2*i,['h.h','hhh','.h.'])
 if(m==1)tile(48+Math.round(i/4),26-2*i,['.hh.hh.','hihhhhh','hhhhhhh','.hhhhh.','..hhh..','...h...'])
 if(music)tile(55+s,26-2*i,['..kkk','..k.k','..k..','..k..','kkk..','kk...'])
 return p
}
function chunk(name,data){
 let d=Buffer.concat([Buffer.from(name),data]),out=Buffer.alloc(d.length+8)
 out.writeUInt32BE(data.length);d.copy(out,4);out.writeUInt32BE(z.crc32(d),out.length-4);return out
}
function png(name,w,h,data){
 let header=Buffer.alloc(13);header.writeUInt32BE(w);header.writeUInt32BE(h,4);header.set([8,6],8)
 let raw=Buffer.alloc((w*4+1)*h)
 for(let i=0;i<data.length;i++)if(data[i]){
  let a=i*4+Math.floor(i/w)+1;colors[data[i]].copy(raw,a);raw[a+3]=255
 }
 const encoded=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',z.deflateSync(raw)),chunk('IEND',Buffer.alloc(0))])
 if(name)fs.writeFileSync(name,encoded)
 return encoded
}
const rows=states.map((_,m)=>Array.from({length:count},(_,i)=>draw(m,i)))
function montage(grid,scale,bg=0){
 const w=grid[0].length*80*scale,h=grid.length*80*scale,out=Buffer.alloc(w*h,bg)
 grid.forEach((row,r)=>row.forEach((frame,c)=>frame.forEach((v,i)=>{
  if(!v)return
  for(let j=0;j<scale;j++){
   let p=((r*80+Math.floor(i/80))*scale+j)*w+(c*80+i%80)*scale
   out.fill(v,p,p+scale)
  }
 })))
 return [w,h,out]
}
png(name+'.png',...montage(rows,1))
const poses=knight?[0,5,10].map(n=>rows.slice(n,n+5).map((r,k)=>r[[0,5,0,2,3,2,0,8,3,5,7,6,6,7,5][n+k]])):[rows.slice(0,3).map(r=>r[0]),rows.slice(3,6).map(r=>r[2]),rows.slice(6,9).map(r=>r[4]),rows.slice(9).map(r=>r[6])]
png(prefix+'poses.png',...montage(poses,4,24))
fs.writeFileSync(name+'.json',JSON.stringify({image:name+'.png',frameWidth:80,frameHeight:80,anchor:[40,76],gaze:looks.map(mask=>png(null,mask[0].length,mask.length,Buffer.from([...mask.join('')].map(v=>parseInt(v,16)))).toString('base64')),animations:Object.fromEntries(states.map((name,m)=>[name,{row:m,title:knight?.titles[m],head:heads[m],eyes:eyes[m],loop:m<9,durationsMs:rows[m].map((_,i)=>timing[m][i]||timing[m])}]))},null,2))

// Animated proof on a lavender background. GIF delay units are hundredths.
function word(v){return [v&255,v>>8]}
function compress(data){
 let table=new Map(),next=34,bits=6,buffer=0,n=0,out=[]
 function emit(v){
  buffer|=v<<n;n+=bits
  while(n>=8){out.push(buffer&255);buffer>>>=8;n-=8}
 }
 emit(32)
 let p=data[0]
 for(let j=1;j<data.length;j++){
  let c=data[j],key=p*32+c
  if(table.has(key)){p=table.get(key);continue}
  emit(p)
  if(bits<12 && next===1<<bits)bits++
  if(next<4096)table.set(key,next++)
  else{emit(32);table.clear();next=34;bits=6}
  p=c
 }
 emit(p);emit(33)
 if(n)out.push(buffer&255)
 let packed=[5]
 for(let j=0;j<out.length;j+=255)packed.push(Math.min(255,out.length-j),...out.slice(j,j+255))
 return [...packed,0]
}

const columns=knight?5:companion?4:5
let gif=[Buffer.from('GIF89a'),Buffer.from([...word(columns*160),...word(companion?480:160),244,0,0]),...colors,Buffer.alloc((32-colors.length)*3),Buffer.from('21ff0b4e45545343415045322e300301000000','hex')]
// Show the same native-size eye tiles used by the live renderer.
function sample(m,i,dir){
 const frame=Buffer.from(rows[m][i]),top=eyes[m][i]
 if(top!==null){
  const [x,y]=heads[m][i]
  for(const d of (knight?[-7]:companion?[-11]:[-6,6]))looks[dir+(m===5?9:0)].forEach((row,j)=>{
   for(let k=0;k<row.length;k++)if(row[k]!=='.')frame[(y+top+j)*size+x+d-3+k]=parseInt(row[k],16)
  })
 }
 return frame
}
const featured=companion?states.map((_,m)=>m):[0,9,10,11,4]
let indices=featured.map(()=>0),remaining=indices.slice()
for(let ms=0;ms<5760;){
 const frames=featured.map((m,j)=>sample(m,indices[j],[4,5,2,1,0,3,6,7,8,4][Math.floor(ms/480)%10]))
 const grid=Array.from({length:frames.length/columns},(_,r)=>frames.slice(r*columns,(r+1)*columns))
 let [w,h,data]=montage(grid,2,24)
 remaining=remaining.map((r,m)=>r||timing[featured[m]][indices[m]]||timing[featured[m]])
 let delay=Math.min(...remaining,5760-ms)
 gif.push(Buffer.from([33,249,4,4,...word(delay/10),0,0,44,0,0,0,0,...word(w),...word(h),0,...compress(data)]))
 ms+=delay
 remaining.forEach((r,m)=>{if(!(remaining[m]-=delay))indices[m]=(indices[m]+1)%count})
}
fs.writeFileSync(prefix+'preview.gif',Buffer.concat([...gif,Buffer.from([59])]))
