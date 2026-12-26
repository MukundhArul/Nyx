// 40-unit canvas. Each source pixel occupies a 2x2 square in the 80px atlas.
const palette='000000 000000 222222 373737 555555 787878 75fb7a ffffff ff6e66 b93850 ffa19a 99e7ff 5fc0ff ffd47b 8490a8 c3cce4 32354a 605ba6 925552 b8f6ff 76e2c2 505068 707688 132031 e4e5ef'
const double=rows=>rows.flatMap(r=>[...Array(2)].map(()=>[...r].map(v=>v+v).join('')))
function gaze(dir,wide){
 const dx=dir%3-1,dy=Math.floor(dir/3)-1
 const mask=wide?['66666','66666','66666','66666','66666']:['.666.','66666','66666','66666','.6666']
 const rows=mask.map((row,y)=>{
  let pair=Array(14).fill('2')
  for(let side of [0,1])for(let x=0;x<5;x++){
   if(row[side?4-x:x]=='.')continue
   const u=x-(side?1:2)-dx, v=y-1-dy
   const pupil=u>=0&&u<2&&v>=0&&v<3
   const shine=dy===-1?Math.min(3,Math.max(1,(side?1:3)+dx)):(side?1:3)+dx
   pair[side*9+x]=pupil?(v===0&&x===shine?'7':'1'):'6'
  }
  return pair.join('')
 })
 return double(rows)
}
function draw(m,i,heads,eyes,looks){
 const pixels=Buffer.alloc(6400)
 function dot(x,y,c){
  if(c=='.')return
  if(x<0||y<0||x>=40||y>=40)throw Error([m,i,x,y])
  const n=160*y+x*2,v=parseInt(c,25)
  pixels[n]=pixels[n+1]=pixels[n+80]=pixels[n+81]=v
 }
 function stamp(x,y,rows,mirror=false){
  rows.forEach((r,j)=>[...r].forEach((v,k)=>dot(x+(mirror?-k:k),y+j,v)))
 }
 function twins(x,y,rows){stamp(x,y,rows);stamp(39-x,y,rows,true)}
 const nap=m===3,held=m===6,stretch=m===7,type=m===2||m===8,music=m===4||m===8
 const groom=m===10,wave=m===11,yawn=m===9
 const t=i*Math.PI/6,beat=[0,1,2,2,1,0][i%6],breath=Math.round(Math.cos(t))
 const rise=[0,1,3,5,7,8,8,8,6,4,2,0][i]
 const bow=stretch?rise:0, wash=groom?Math.floor(rise/2):0
 const jaw=yawn?Math.floor(rise/2):0
 const waveX=15-rise+[0,0,0,0,-1,0,1,0,-1,0,0,0][i]
 const waveY=37-rise-Math.round(rise/4)
 const x=20-wash+(nap?-3:0)
 const y=nap?20+Math.min(0,breath):held?5:11+bow+wash-jaw+(music?beat-2:m===1?Math.max(0,breath):type?-1+Math.floor(beat/2):Math.min(0,breath))
 heads[m].push([x*2,y*2])
 // A folded wing opens into three scalloped flight membranes.
 const folded=['...11...','..1221..','.122421.','.1244411','12444421','14444112','14441212','.1412122','..1.1122','.....111']
 // Interpolate the wing edges around a fixed shoulder pivot. Rasterize
 // one side and reflect it, including the dark ribs and outer contour.
 const spread=held?(1-Math.cos(t))/2:stretch?rise/8:music?beat*.12:0
 const wingY=held?21:28
 if(!nap){
  const amount=spread
  const span=Math.round(7+7*amount)
  const wing=new Map()
  for(let u=0;u<=span;u++){
   const a=u/span
   const source=Math.round(7*(1-a))
   const ys=folded.map((r,j)=>r[source]!=='.'?j:-1).filter(v=>v>=0)
   const high=wingY+Math.round(ys[0]*(1-amount)+amount*(-7*Math.sin(a*1.95)))
   const low=wingY+Math.round(ys.at(-1)*(1-amount)+amount*(7-9*a-2*Math.abs(Math.sin(a*3*Math.PI))))
   for(let j=high;j<=low;j++){
    const rib=Math.abs(Math.sin((a+.08*(j-high)/6)*3*Math.PI))<.32&&j>high+1
    const c=amount<.05?folded[j-wingY]?.[source]:j===high||j===low||u===span?'1':j===high+1||rib?'2':'4'
    if(c&&c!=='.')wing.set((15-u)+j*40,c)
   }
  }
  for(const [n,c] of wing){
   const wx=n%40,wy=Math.floor(n/40)
   const edge=amount>=.05&&(!wing.has(n-1)||!wing.has(n+1))
   twins(wx,wy,[edge?'1':c])
  }
  if(!held)twins(12,32,['.1111','12221','12221','.1221','..111'])
  // Chest and haunches
  for(let j=21;j<=29&&!held;j++)stamp(16,j,['12222221'])
  twins(14,held?19:24,['....11','...122','..1222','.12222','.12222','112222','122222','122222','122222','122221','122211','.12211','..111.'])
  if(held){
   const lift=Math.round(Math.cos(t))
   twins(15,29+lift,['12221','12221','12221','12221','.111.'])
   twins(15,24+lift,['1221','1221','1221','1111'])
  }else{
   if(type){
    twins(7,33,['.111111111111','1eeeeeeeeeeee','1f2f2f2f2f2f2','1ef2f2f2f2f2f','12f2f2f266666','.111111111111'])
   }
   for(let side of [0,1]){
    const d=side?1:-1
    const shift=type?d*2:0
    let a=(side?20:15)+shift
    const tap=d*[1,1,0,-1,-1,0][i%6]
    const floor=type?33+tap:37
    if(!side&&(wave||groom)&&rise){
     const px=wave?waveX:15-wash
     const py=wave?waveY:37-rise
     for(let j=0;j<=8;j++)stamp(Math.round(16+(px-16)*j/8),Math.round(31+(py-32)*j/8),['12221','12221','11111'])
     stamp(px,py-4,['.111.','12221','12221','12221','.111.'])
    }else{
     for(let r=type?29:30;r<=floor;r++){
      const row=r===floor?'11111':r<34?'21222':'12221'
      stamp(a,r,[side?[...row].reverse().join(''):row])
     }
     if(type&&tap===1)stamp(a,35,['.666.'])
    }
   }
  }
 }else{
  stamp(18,26,['....1111111111...','..11222222222211.','.1222222222222221','12222222222222221','12222222222222221','12222222222222221','12222222222222221','12222222222222211','1222222222222211.','.11111111111111..'])
  stamp(24,27,['.11111111..','1222222221.','12444444221','14444414421','11444114421','..141..141.','...1....1..'])
  stamp(10,34,['.1111111111111111','122221222212222221','.1111111111111111'])
  stamp(24,33,['.......11221','11111112221.','1222222221..','.11111111...'])
 }
 // Head is mirrored around the gap between the two central columns.
 function pair(a,b,rows){stamp(x-12+a,y+b,rows);stamp(x+11-a,y+b,rows,true)}
 pair(3,5,['......111','....11222','...122222','..1222222','212222222','122222222','122222222','122222222','122222222','.12222221','..1122222','....11111'])
 for(let d of [-1,1]){
  let flick=(m===0||m===5||nap)&&(i===3||i===4)?1:0
  stamp(x+(d===-1?-8:7)+d*flick,y+flick,['..11.','.1221','12221','12221','122221','.1221.','..11..'],d===1)
 }
 pair(1,5,['.1.','121','121','1221','.112'])
 const closed=nap||jaw>=1||wash>=2||bow>4||m===0&&i===7
 const happy=m===1||m===4&&i>=4&&i<=7
 const squint=m===0&&(i===6||i===8)
 eyes[m].push(closed||happy||squint?null:18)
 if(closed)pair(5,11,['12221','21112'])
 else if(happy)pair(5,10,['21112','12221'])
 else if(squint)pair(5,11,['16116'])
 else {
  const mask=looks[m===5?13:4]
  for(let j=0;j<5;j++)for(let k=0;k<14;k++)dot(x-7+k,y+9+j,mask[j*2][k*2])
 }
 if(happy)pair(9,14,['122','211'])
 if(jaw){
  for(let j=0;j<jaw;j++)stamp(x-4,y+14+j,[j===0?'17111171':j===jaw-1?'11999911':'11111111'])
  stamp(x-3,y+14+jaw,['111111'])
 }
 if(groom&&wash>=2){
  stamp(x-3,y+14,['aa','a9'])
  stamp(x-6,y+12+Math.round(Math.cos(t*2)),['.111.','12221','12221','.111.'])
 }
 if(wave&&rise>=6){
  stamp(4,17,['..d..','..d..','ddddd','..d..','..d..'])
  stamp(waveX,waveY-4,['.111.','12421','14241','12221','.111.'])
 }
 if(music){
  pair(2,3,['.....11111','...1188888','..18811111','.181','.181','.181'])
  pair(2,8,['.11.','1881','1a91','1a91','1891','.11.'])
  stamp(i<6?2:34,10-i%6,['..bbb','..b.b','..b..','bbb..','bb...'])
 }
 if(m===1)stamp(30+Math.round(2*Math.sin(t)),12-i,['.88.88.','8a88888','8888888','.88888.','..888..','...8...'])
 if(nap)stamp(25+Math.round(i/2),17-i,['bbbbb','...b.','..b..','.b...','bbbbb'])
 return pixels
}
module.exports={palette,gaze,draw}
