// Draw Nyx with Node 22+.
const fs=require('node:fs'),z=require('node:zlib')
process.chdir(__dirname)
// Ink, charcoal ramp, inner ears, jade eyes, accessories, preview background.
const name='nyx'
const colors=('000000 08080c 0f0f14 19191f 24242e 31313c 454450 555360 '+
 '42363d 634f51 896d6d 987c77 407050 79b879 b3e69c efffe4 '+
 '862d49 e15362 ff8c83 ffd18c 7edbd1 939bb9 c7d2e3 182231 e4e5ef').split(' ').map(s=>Buffer.from(s,'hex'))
const size=80,count=24
const states=['IDLE','PURRING','TYPING','SLEEPING','VIBING','WATCHING','DRAGGED','STRETCHING',
 'TYPING_MUSIC','YAWN','GROOM','WAVE','SETTLE','LAND','KEYS_OUT',
 'EAR_FLICK','TILT','BLINK','SNEEZE','LOAF','DREAM','CUDDLE','RUB','CHIN','BOOP','PERCH']
// One tick is 20 ms. Hold the apex of a gesture, spend fewer ticks in transit.
const timing=[
 [240,200,160,120,100,80,80,80,100,120,160,160,60,40,60,40,60,100,160,180,200,200,200,240],
 80,40,180,60,120,40,
 [100,80,60,40,40,40,40,40,60,80,120,200,200,120,80,60,40,40,40,40,40,60,80,100],
 60,
 [100,80,60,60,60,60,60,60,80,100,120,160,140,100,80,60,60,60,60,60,60,80,100,120],
 [100,80,60,40,40,40,60,60,80,100,80,60,60,80,100,80,60,60,40,40,40,60,80,100],
 [80,60,40,40,40,40,40,40,60,60,60,60,60,60,60,60,40,40,40,40,40,40,60,80],
 40,20,20,
 40,60,60,
 [80,80,80,80,60,60,80,80,100,120,60,40,40,40,40,60,60,60,60,60,60,80,80,100],
 [80,60,60,60,60,60,60,80,120,180,200,220,220,200,180,120,80,60,60,60,60,60,60,80],
 160,100,60,60,40,120]
const lengths=states.map((name,m)=>m===13?12:m===14?8:count)
const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
const mix=(a,b,t)=>Math.round(a+(b-a)*t)
function curve(keys,u){
 const pos=u*(keys.length-1),k=Math.floor(pos)
 return mix(keys[k],keys[Math.min(k+1,keys.length-1)],pos-k)
}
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
const looks=Array.from({length:18},(_,i)=>gaze(i%9,i>=9))
function draw(m,i){
 const p=Buffer.alloc(size*size)
 let ox=0,oy=0,lower=0,keyboard=false
 const action=states[m],dream=action==='DREAM',sneeze=action==='SNEEZE'
 const blink=action==='BLINK',flick=action==='EAR_FLICK'
 const hold=ease(i/8)*ease((23-i)/8)
 const slope=action==='TILT'?Math.round(3*hold):0
 const loaf=action==='LOAF'?hold:0,curl=action==='CUDDLE'?ease(i/10)*ease((23-i)/10):0
 const tilted=slope?Buffer.alloc(size*size):null
 let layer=p
 function bar(x,y,w,h,c){
  x+=ox;y+=oy
  if(lower)y+=Math.round(lower*(74-y)/45)
  if(keyboard){if(y>=76)return;h=Math.min(h,76-y)}
  if(x<0||y<0||x+w>size||y+h>size)throw Error([m,i,x,y,w,h])
  for(let j=y;j<y+h;j++)layer.fill(c,j*size+x,j*size+x+w)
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
  if(curl&&c[0]<b[0]-20){
   for(let [x,y] of pts.slice(24))bar(x,y-3,2,1,5)
  }else for(let [x,y] of pts.slice(30))bar(x+2,y-1,1,2,5)
  let [x,y]=c;bar(x,y-2,3,1,6)
 }
 const settle=m===12,land=m===13,keysOut=m===14
 const u=i/(lengths[m]-1),fold=settle?ease((u-.04)/.96):0
 const nap=m==3||dream,drag=m==6,stretch=m==7,music=m==4||m==8,type=m==2||m==8||keysOut
 const perch=action==='PERCH'
 const peek=perch?ease(i/8)*ease((23-i)/8):0
 const rub=action==='RUB',chin=action==='CHIN',boop=action==='BOOP'
 const stroke=hold*Math.sin(i*Math.PI/4)
 const t=i*2*Math.PI/count,phase=rub||chin?stroke*.8:m>=9?u*Math.PI*2:t
 const s=Math.round(3*Math.sin(phase)),b=Math.round(Math.cos(phase))
 const reach=stretch?ease((1-Math.cos(t))*.5):0
 const bend=Math.round(5*reach)
 const yawn=m==9,wash=m==10,wave=m==11
 const lift=curve([0,1,6,13,21,26,27,27,27,26,22,14,6,1,0],u)
 const gape=yawn?curve([0,0,1,2,3,4,4,4,3,2,1,0,0],u):0
 const lean=wash?curve([0,1,3,5,5,4,3,4,5,4,2,1,0],u):0
 let hx=31+(music?s:m==1?Math.sign(s):0)-(nap?5:mix(0,5,fold)+mix(0,10,reach))-lean+(wave?Math.round(lift/10):0)
 let hy=5+b+lean*2-gape
 // Let the back lead the breath, with just a pixel of follow-through at the chin.
 const breath=nap?(1-Math.cos(phase))*.5:0
 const doze=nap?1:fold
 if(nap)hy=40-Math.round(breath)
 if(settle)hy=mix(6,40,fold)
 if(land)hy=[3,4,6,9,11,10,8,6,5,5,6,6][i]
 if(drag)hy=2+Math.round(Math.sin(t))
 if(stretch)hy=mix(6,36,reach)
 if(music)hy=6+Math.round(2*Math.cos(2*t))
 if(m===2)hy=6+Math.round(Math.cos(2*t))
 if(m===1)hy=5+Math.round(Math.cos(t*2))
 if(keysOut)hy=6
 if(slope){hx+=slope;hy+=Math.round(hold*2)}
 if(loaf){hy=mix(6,25,loaf)+Math.round(loaf*Math.sin(phase));hx-=Math.round(2*loaf)}
 if(curl){hy+=Math.round(5*curl);hx+=Math.round(2*curl)}
 if(blink)hy+=Math.round(4*hold)
 if(sneeze){
  hy=[6,6,5,4,4,5,5,4,3,2,2,4,9,14,16,14,11,8,6,5,5,6,6,6][i]
  hx-=curve([0,0,0,0,0,0,2,4,2,0,0,0],u)
 }
 if(rub){
  hx+=Math.round(3*stroke)
  hy=6+Math.round(hold*(2+Math.cos(i*Math.PI/2)))
 }
 if(chin){
  hx+=Math.round(stroke)
  hy=6-Math.round(hold*4+stroke)
 }
 if(boop){
  hy=curve([6,3,2,4,8,9,8,6,5,5,6,6],u)
  hx+=curve([0,1,2,2,1,0,0,0,0],u)
 }
 if(perch){
  hx+=Math.round(2*Math.sin(phase)*peek)
  hy=6+Math.round(peek*(7+Math.cos(phase*2)))
 }
 heads[m].push([hx,hy])
 function paw(x,y){
  tile(x-5,y-5,['...11111...','..1455541..','.145334441.','14334222431','13252414231','12242313221','.111111111.'])
 }
 // Grow one continuous round haunch behind the lowering shoulders.
 if(doze){
  const x=mix(37,46,doze),w=mix(19,26,doze),h=mix(14,18,doze)+Math.round(2*breath)
  const y=73-h
  oval(x,y,w,h,1);oval(x,y,w-2,h-1,4);oval(x-2,y+2,w-3,h-3,3)
  if(doze>.55){
   ox=x;oy=y-h
   poly(5,-9,3,-3,1,5,1,14,4,19,9,12,6,8,6,10,5,3,3)
   tile(0,1,['66665..','...5556','......5'])
   poly(2,-10,11,4,8,0,11,9,10,13,15,8,13,2,16,8,16,3,23,12,20,10,26,-6,31,-14,29)
   poly(4,11,8,16,9,21,15,22,20,18,16,18,18,15,12)
   ox=oy=0
  }
 }
 if(doze===1){
  oval(23,68,10,6,2)
  paw(18,73-(dream?curve([0,0,0,2,0,3,0,0,0,0,0,0],u):0));paw(29,74)
 }else if(drag){
  arc([39,60],[64+b,74],[58+Math.round(4*Math.sin(t-.6)),47+b],4)
  oval(32,43,13,21,1);oval(32,43,12,20,3);oval(30,43,10,19,2)
  poly(4,39,30,44,39,41,48,39,45,40,38,34,42)
  poly(3,21,34,31,41,27,40,31,45,25,41)
  for(let d of [-1,1]){
   let x=32+7*d+Math.round(2*Math.sin(t-.3)),y=70+s*d
   bar(x-4,53,9,y-53,1);bar(x-3,53,7,y-53,3);bar(x-3,53,5,y-53,2)
   paw(x,y);paw(32+d*10+Math.round(Math.sin(t+.6)),48-d*s)
  }
 }else{
  const tuck=settle?ease((u-.32)/.68):0
  const tailX=settle?59:s+59+Math.round(5*peek)+(wave?Math.round(lift/9):0)
  const tailY=settle?42:45-3*b-Math.round(reach*15+peek*12)+(music?2*s:0)-gape
  if(!tuck&&!curl)arc([47,69],[73+b,59+(music?s:0)],[tailX,tailY],5)
  lower=mix(0,24,fold)+mix(0,18,loaf)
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
  if(!lower)paw(43,72)
  // Breast and throat tufts.
  poly(1,20,29+bend,28,28+bend,39,29+bend,41,30+bend,46,39,43,50,38,57,24,56,18,49,16,41)
  poly(2,21,30+bend,36,29+bend,39,30+bend,45,39,40,49,32,56,23,53,17,42)
  poly(4,21,31+bend,24,33,21,34,22,35,19,38,20,39,17,42,18,37)
  poly(3,18,42,25,49,23,52,19,48)
  poly(4,42,32,45,36,43,46,41,44,38,47,39,45,33,48,36,43,40,38)
  poly(5,43,34,45,37,44,41,42,44,43,39)
  poly(3,22,34,28,35,32,38,38,34,33,40,27,37,28,39)
  tile(26,42,['....33','...33.','.33...','..3...'])
  lower=0
  const release=keysOut?ease(u):0
  if(type&&release<1){
   keyboard=true
   oy=Math.round(12*release)
   poly(1,11,64,51,64,56,72,55,76,7,76,6,72)
   poly(5,11,65,51,65,55,73,7,73)
   for(let j=0;j<3;j++)for(let k=0;k<10;k++){
    let x=11-j+k*4,y=65+j*3
    bar(x,y,3,2,3);bar(x,y,3,1,k==0?17:21)
   }
   bar(23,71,16,2,22)
   // Key travel and a short mint flash at contact.
   for(let d of [-1,1])if(!keysOut&&d*Math.cos(2*t)>.6){
    let x=d<0?22:38
    bar(x,68,3,2,1);bar(x,69,3,1,20)
    if(i%3===0)bar(x,73,3,1,20)
   }
   oy=0;keyboard=false
  }
  for(let d of [-1,1]){
   let x=mix(31+d*4-Math.round(10*reach),d<0?18:29,fold)
   let y=type?mix(62+(keysOut?0:Math.round(4*d*Math.cos(t*2))),74,release):74
   if(type)x+=mix(d*2,0,release)
   if(perch){
    x+=Math.round(3*d*peek)
    y-=Math.round(peek*Math.max(0,d*Math.sin(phase*2))*3)
   }
   if(rub)y-=Math.round(hold*2+2*d*stroke)
   if(m==1)y-=Math.max(0,d*s)
   if((wave||wash)&&d<0&&lift){
    // A bent elbow supports the raised paw as it swings across the cheek.
    let px=wave?27-Math.round(lift*.5)+curve([0,0,0,0,-3,2,4,-2,-4,0,0,0],u):27-lean
    let py=74-lift-(wash?Math.round(lift*.45):0)
    arc([24,47],[19,69-lift/4],[px,py-2],5)
    paw(px,py)
    if(wave&&lift>=21)tile(px-4,py-6,['.88.8.88.','.99.9.99.','...888...','..89998..','..89998..','...888...'])
    continue
   }
   if(loaf){
    const a=mix(d<0?24:37,31,loaf)
    arc([a,mix(47,64,loaf)],[a,62],[mix(x,31,loaf),70],4)
    paw(mix(x,31,loaf),74)
    continue
   }
   if(fold>0){
    const a=mix(d<0?24:37,x,fold)
    arc([a,47+Math.round(fold*17)],[a,62],[x,70],4)
    paw(x,d<0&&fold>.7?73:74)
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
 if(loaf){
  const r=mix(1,22,loaf)
  oval(35,68,r,7,1);oval(35,68,r-1,6,3)
  oval(32,66,Math.max(0,r-5),5,2)
  if(loaf>.7)tile(45,66,['...4554','..454..','.44....','4......'])
 }
 ox=hx;oy=hy;if(slope)layer=tilted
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
 if((m===0||nap||m===5||perch)&&i>=4&&i<=8){
  const n=nap?[0,1,2,1,0][i-4]:[1,2,3,2,1][i-4]
  for(let y=0;y<8;y++){
   let k=(hy+y)*size+hx-14,delta=Math.round(n*(8-y)/8)
   const edge=k+4+y
   p.copyWithin(k-delta,k,edge)
   p.fill(y<6?1:2,edge-delta,edge)
  }
 }
 if(flick){
  // A quick double swivel, led by the ear nearest the sound.
  for(const d of [-1,1]){
   const n=curve(d<0?[0,1,4,2,0,0,0,0,2,0,0,0]:[0,0,0,0,1,3,1,0,0,1,0,0],u)
   for(let y=0;y<10&&n;y++){
    const delta=Math.round(n*(10-y)/10)
    for(let x=14;x>=6;x--){
     const k=(hy+y)*size+hx+d*x
     p[k+d*delta]=p[k]
     if(x<6+delta)p[k]=y<7?0:2
    }
   }
  }
 }
 const soft=blink||loaf>0||curl>0
 const affection=(rub||chin)&&i>=4&&i<=19
 const shut=perch&&i===16||boop&&i>=2&&i<=6||soft&&i>=8&&i<=15||sneeze&&i>=10&&i<=16||nap||fold>.18||bend>2||gape>0||lean>=3||m===0&&i===14||m===5&&i===19
 const smile=affection||boop&&i>=15&&i<=19||m===1||music&&i>=9&&i<=13
 const half=perch&&(i===15||i===17)||(rub||chin)&&i>=2&&i<=21||soft&&i>=5&&i<=18||sneeze&&i>=7&&i<=18||m===0&&i>=12&&i<=16||m===5&&(i===18||i===20)||
            yawn&&(i===2||i===21)||settle&&i>=2||land&&i>=3&&i<=5
 const top=16+(type?1:0)+Math.round(peek)
 eyes[m].push(shut||smile||half||slope?null:top)
 for(let d of [-1,1]){
  let a=d*6-3
  if(doze>.18)tile(a,19,['11...11','.66666.','..444..'])
  else if(shut)tile(a,19,['11...11','.11111.','..555..'])
  else if(smile)tile(a,18,['..555..','.11111.','11...11','3.....3'])
  else if(half)tile(a,19,['1111111','.cdddc.','..111..'])
  else tile(a,top,looks[(m===5?9:0)+4])
 }
 if(affection){
  for(const x of [-10,7])tile(x,23,['898','999'])
  if(chin){
   tile(-4,26,['..11.11..','.1..1..1.','...ggg...','...hhh...','....i....'])
   tile(-5,32,['..54..45..','...4544...','....44....'])
  }
 }
 if(boop&&i>=2&&i<=14){
  tile(-1,24,['ihi','.h.'])
  if(i>=8&&i<=13)tile(-2,27,['.111.','1...1','.111.'])
 }
 if(gape){
  oval(0,26+gape,4,gape+2,2)
  oval(0,27+gape,3,gape,1)
  oval(0,27+gape,2,Math.max(0,gape-1),8)
  bar(-1,26+2*gape,3,1,17)
  if(gape>=3){bar(-2,27,1,2,22);bar(2,27,1,2,22)}
 }
 if(wash&&(i===7||i===16))tile(-3,28,['hhh','hih','.h.'])
 if(wash&&lift>=22)paw(-4,curve([29,24,20,23,28,30,24,21,25,29],(i-7)/10))
 if(music)for(let a of [-18,12])tile(a,13,['..111..','.1ihi1.','1ihhhg1','1ihggg1','1ihg1g1','1ihg1g1','1ihg1g1','1ihggg1','1hhggg1','.1ggg1.','..111..'])
 // Two integer shears keep every source pixel connected, with no filtering.
 if(slope){
  layer=p
  for(let y=0;y<=32;y++)for(let x=-15;x<=15;x++){
   const color=tilted[(hy+y)*size+hx+x]
   if(color){
    const dx=x+Math.round(slope*(21-y)/15)
    bar(dx,y+Math.round(slope*dx/14),1,1,color)
   }
  }
 }
 ox=oy=0
 if(curl){
  arc([47,69],[mix(73+b,74,curl),mix(59,75,curl)],
      [curve([59+s,65,68,66,59,47,34,22,17],curl),mix(45-3*b,69,ease(curl*2))],5)
 }
 if(sneeze&&i>=12&&i<=17){
  const k=i-12
  for(const [x,y] of [[19-2*k,38+k],[22-2*k,43+2*k],[24-k,44+3*k]])
   tile(x,y,k<4?['.m','m.']:['l'])
 }
 // The tail sweeps down the outside first. Only the tip stirs during dreams.
 if(nap||settle&&u>.32){
  const wrap=nap?1:ease((u-.32)/.68)
  const tip=dream?curve([0,0,0,1,4,0,2,0,0,0,0],u):Math.round(breath)
  arc([mix(47,65,wrap),mix(69,54,wrap)],[mix(74,76,wrap),mix(59,76,wrap)],
      [curve([59,63,67,69,68,65,60,53,46,41,38],wrap),mix(42,66,ease(wrap*1.45))-tip],5)
 }
 if(nap){
  if(dream&&i>0&&i<23){
   const h=ease(i/5)*ease((23-i)/5),x=52+s,y=20+b
   oval(38,34,1,1,22)
   if(h>.25)oval(42,29,2,2,22)
   oval(x,y,mix(1,13,h),mix(1,10,h),22)
   oval(x,y,mix(0,12,h),mix(0,9,h),23)
   if(h>.8){
    tile(x-6,y-5,['...jj....','..jj.....','.jjj.....','jjj......','jjj......','jjjj....j','.jjjjjjj.','..jjjjj..','....jj...'])
    tile(x+3,y-5,['..k..','..k..','kkkkk','..k..','..k..'])
    if(i%6<3)bar(x+5,y+3,1,1,15)
   }
  }
  if(!dream&&i>=2&&i<=21)tile(47+Math.round(i/4+2*Math.sin(t)),34-i,i<5||i>18?['kkk','..k','.k.','k..','kkk']:['kkkkk','...k.','..k..','.k...','kkkkk'])
 }
 if(wave&&i>=8&&i<=15)tile(5,32-Math.floor(i/2),['..j..','..j..','jjjjj','..j..','..j..'])
 if(music&&i>=6&&i<=18)tile(5,34-i,['..jjj','..j.j','..j..','jjj..','jj...'])
 if(m==1&&i>=8&&i<=18)tile(9,33-i,['h.h','hhh','.h.'])
 if(m==1&&i>=1&&i<=22)tile(49+Math.round(i/8),27-i,i<4||i>19?['h.h','hhh','.h.']:['.hh.hh.','hihhhhh','hhhhhhh','.hhhhh.','..hhh..','...h...'])
 if(music&&i>=1&&i<=22)tile(55+s,26-i,['..kkk','..k.k','..k..','..k..','kkk..','kk...'])
 if(affection){
  const y=15+Math.round(stroke*2)
  tile(chin?8:50,y,['.hh.hh.','hihhhhh','hhhhhhh','.hhhhh.','..hhh..','...h...'])
  if(rub&&stroke>0)tile(8,24-Math.round(3*stroke),['h.h','hhh','.h.'])
 }
 if(boop&&i>=2&&i<=12){
  const k=i-2
  tile(11-k,26-k,k<7?['..j..','..j..','jjmjj','..j..','..j..']:['.j.','jjj','.j.'])
  tile(47+k,31-k,['.k.','kmk','.k.'])
 }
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
const rows=states.map((_,m)=>Array.from({length:lengths[m]},(_,i)=>draw(m,i)))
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
const poses=[rows.slice(0,3).map(r=>r[0]),rows.slice(3,6).map(r=>r[4]),rows.slice(6,9).map(r=>r[8]),rows.slice(9,12).map(r=>r[12])]
png('poses.png',...montage(poses,4,24))
fs.writeFileSync(name+'.json',JSON.stringify({image:name+'.png',frameWidth:80,frameHeight:80,anchor:[40,76],gaze:looks.map(mask=>png(null,mask[0].length,mask.length,Buffer.from([...mask.join('')].map(v=>parseInt(v,16)))).toString('base64')),animations:Object.fromEntries(states.map((name,m)=>[name,{row:m,head:heads[m],eyes:eyes[m],loop:m<9||name==="PERCH",durationsMs:rows[m].map((_,i)=>timing[m][i]||timing[m])}]))},null,2))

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

const columns=5
let gif=[Buffer.from('GIF89a'),Buffer.from([...word(columns*160),...word(160),244,0,0]),...colors,Buffer.alloc((32-colors.length)*3),Buffer.from('21ff0b4e45545343415045322e300301000000','hex')]
// Show the same native-size eye tiles used by the live renderer.
function sample(m,i,dir){
 const frame=Buffer.from(rows[m][i]),top=eyes[m][i]
 if(top!==null){
  const [x,y]=heads[m][i]
  for(const d of [-6,6])looks[dir+(m===5?9:0)].forEach((row,j)=>{
   for(let k=0;k<row.length;k++)if(row[k]!=='.')frame[(y+top+j)*size+x+d-3+k]=parseInt(row[k],16)
  })
 }
 return frame
}
const featured=[0,9,10,11,4]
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
fs.writeFileSync('preview.gif',Buffer.concat([...gif,Buffer.from([59])]))
