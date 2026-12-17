// The Knight. Coordinates are logical pixels on a 40x40 grid.
// Mask and cloak are drawn from the supplied sprite.
const palette='000000 171927 303041 444965 6079ad 839ac7 aeb8d1 eeecea ffffff 91e4ff 4bb1df 226195 fff0b4 f0be64 a76844 5c3943 201933 644499 9973e7 dcb6fa ffecff 42675f 75c59a c9ffde 171e31 080d19 313e60 26344b'
const extra=['SHADE_DASH','CRYSTAL_HEART','WRAITHS']
const titles=['Windswept vigil','Soul focus','Nail on keys','Lantern bench','Lute serenade','Cartographer','Monarch wings','Cyclone slash','Bell duet','Dream lantern','Charm orbit','Courtly bow','Shade dash','Crystal heart','Howling wraiths']
const timing=[180,120,80,300,120,240,90,60,80,140,150,100,
 [120,100,100,60,60,60,80,120,100,120,140,160],
 [120,140,150,150,130,110,80,80,90,130,150,180],
 [120,120,100,90,90,120,120,120,110,120,140,160]]
// Move the entire pair of hollow sockets. No pupils or catchlights.
function gaze(dir,wide){
 const dx=dir%3-1,dy=Math.floor(dir/3)-1
 return Array.from({length:10},(_,v)=>Array.from({length:20},(_,u)=>{
  let x=u-dx*2,y=v-dy
  if(y>=2&&y<8&&((x>=4&&x<8)||(x>=12&&x<16)))return '2'
  return v<2&&u>=4&&u<16?'7':'6'
 }).join(''))
}
function draw(m,i,heads,eyes,looks){
 const p=Buffer.alloc(6400)
 function dot(x,y,c){
  if(c==='.')return
  if(x<0||x>=40||y<0||y>=40)throw Error([m,i,x,y])
  const k=160*y+2*x,v=typeof c==='string'?parseInt(c,28):c
  p[k]=p[k+1]=p[k+80]=p[k+81]=v
 }
 function stamp(x,y,rows,d=1){
  rows.forEach((row,j)=>[...row].forEach((c,k)=>dot(x+d*k,y+j,c)))
 }
 function line(x,y,a,b,c){
  let n=Math.max(Math.abs(a-x),Math.abs(b-y),1)
  for(let k=0;k<=n;k++)dot(Math.round(x+(a-x)*k/n),Math.round(y+(b-y)*k/n),c)
 }
 function star(x,y,c=9,r=1){
  line(x-r,y,x+r,y,c);line(x,y-r,x,y+r,c);dot(x,y,8)
 }
 function ring(x,y,w,h,c,from=0,to=2*Math.PI){
  for(let j=0;j<=80;j++){
   let a=from+(to-from)*j/80
   dot(x+Math.round(w*Math.cos(a)),y+Math.round(h*Math.sin(a)),c)
  }
 }
 const t=i*Math.PI/6, wind=Math.round(Math.sin(t)*2), bob=Math.round(Math.cos(t))
 const lift=[0,1,2,3,4,5,5,4,3,2,1,0][i]
 const beat=[0,1,2,1,0,0][i%6], step=[2,1,-1,-2,-1,1][i%6]
 const focus=m===1,keys=m===2,rest=m===3,lute=m===4,map=m===5,wings=m===6
 const slash=m===7,bells=m===8,dream=m===9,charm=m===10,bow=m===11
 const dash=m===12,crystal=m===13,howl=m===14
 const shade=dash&&i>=3&&i<=7, rush=crystal&&i>=6&&i<=8
 const x=rest?17:dash?[20,18,16,13,12,17,25,29,28,24,21,20][i]:crystal?[20,20,19,18,16,14,16,23,28,25,22,20][i]:20+(wings||lute?Math.sign(wind):0)
 const ground=rest?35:wings?31+bob:focus?36+bob:slash?37-lift:howl?37-lift:37
 const y=ground-21+(bow?lift:rest?1:map?1:keys||bells||lute?beat-1:howl?-Math.round(lift/2):dash||crystal?Math.min(lift,2):i>2&&i<8?-1:0)
 const hx=x-(bow?Math.floor(lift/2):0)
 const h=y+14
 heads[m].push([hx*2,y*2])
 const shut=rest||focus||shade||rush||bow&&lift>1||howl&&lift>2
 // Keep foreground spell trails intact when they cross the mask.
 eyes[m].push(shut||slash||charm&&i===4?null:18)
 // Environment, rear particles and silhouettes.
 if(rest){
  stamp(4,28,['.33333333333333333333333.','3414444444444444444444143','1313333333333333333333131','1413333333333333333333141','1311111111111111111111131','..1...................1..','1355555555555555555555531','.11111111111111111111111.','..33..................33.','.2332................2332'])
  line(33,13,33,36,1);line(34,14,34,36,3)
  stamp(29,10,['....6....','...343...','..23332..','.1111111.','..dccc d..'.replace(' ',''),'..dc8cd..','..edcde..','..13331..','...232...'])
  stamp(31,35,['.343.','23332','11111'])
  dot(31+Math.abs(bob),15,8)
  for(let j=0;j<3;j++)dot(29+((i+j*5)%9),25-(i+j*4)%12,j?13:12)
 }
 if(wings){
  const wing=['...........89','.........7899','.......788997','.....7889997.','....789997...','...78997799..','..789779997..','.78989997....','7898997799...','998979997....','7989977......','..977........']
  for(let s of [-1,1]){
   let phase=[-3,-2,0,4,7,9,8,5,2,0,-2,-3][i]
   wing.forEach((row,r)=>[...row].forEach((v,k)=>{
    let u=Math.round(k*(phase>5?.8:1))
    dot(x+(s<0?-1:0)+s*(5+u),h+r-8+Math.round(k*phase/12),v)
   }))
   for(let k=0;k<3;k++)dot(x+s*(11+(i+k*2)%7),h+4+(i+k*4)%8,k?9:8)
  }
 }
 if(focus||dream){
  const a=focus?i:lift*2
  if(focus||lift>0)for(let k=0;k<6;k++){
   const j=(a+2*k)%12,f=k%2?1:-1
   let xx=x+f*(7+(k*3)%6+Math.round(Math.sin(j/2)*2)),yy=35-2*j
   if(j===7||j===3)star(xx,yy,dream?19:9)
   else dot(xx,yy,j<6?8:dream?18:10)
  }
  if(focus){ring(x-1,34,11+bob,2,11);ring(x-1,34,10+bob,2,9,0,Math.PI)}
 }
 if(crystal&&lift>0){
  for(let d of [-1,1])for(let j=0;j<3;j++){
   let a=Math.max(4,Math.min(35,x+d*(7+3*j))),b=35-(j%2?2:0),n=Math.max(1,lift*(j===1?3:2)-j)
   for(let r=0;r<n;r++){
    let u=a+d*Math.floor(r/4)
    line(u-1,b-r,u+1,b-r,d<0?17:18)
    dot(u,b-r,r%3?19:20)
   }
   dot(a+d*Math.floor(n/4),b-n,20)
  }
 }
 if(shade||rush){
  for(let j=0;j<11;j++){
   let a=Math.max(3,x-4-((j*5+i*3)%15)),b=h-6+j
   line(a,b,x-1,b,rush?[18,19,20][j%3]:[25,2,26][j%3])
   dot(a-2,b,rush?19:5)
  }
 }
 if(howl&&lift>=2)for(let d of [-1,1]){
  for(let k=0;k<3;k++){
   let a=x+d*(9+k*3),b=27-4*lift+k*3
   for(let r=0;r<12;r++){
    let u=a-d*Math.round(r/4)+Math.round(Math.sin(r/3+t))
    line(u-1,b+r,u+1,b+r,25);dot(u+d,b+r,11)
   }
   stamp(a-2,b-3,['9...9','89998','81118','81918','.999.'])
  }
 }
 // Two feet and a forked cloak which responds to each pose.
 const foot=ground
 for(let d of [-1,1]){
  let a=x+(d<0?-4:1),b=foot-(wings?d*bob:0)
  if(rest){stamp(a,b-1,['1221','1111']);continue}
  line(a+1,foot-5,a+1,b-1,1)
  stamp(a,b-2,['222','222','222'])
 }
 const hem=ground-8
 for(let j=0;j<Math.max(0,hem-h+1);j++)line(x-4,h+j,x+3,h+j,2)
 stamp(x-6,hem,['..222222222.','.22444444422','224444444442','244444424442','244444224422','244442224222','222222222222'])
 const sweep=shade||rush?5:Math.max(0,wind)+1
 for(let j=0;j<=sweep;j++){
  let a=hem+3+Math.round(Math.sin(t+j*.7))
  stamp(x-6-j,a,['22','44','22'])
 }
 if(!keys&&!bells&&!lute&&!map&&!slash&&!charm&&!dream){
  stamp(x-9,hem+3,['.223','2666','2222'])
 }
 if(bow&&lift)stamp(x+4,hem,['.21','242','442','422','222'])
 // Bilateral mask and hooked horns from the supplied Knight.
 const half=['..444...','.4774...','47742...','47726...','47722244','46662477','24664777','22247777','.2267777','..266777','..266666','..266666','..266666','...44666','....2222']
 for(let d of [-1,1]){
  const side=d<0?hx-8:hx+7
  for(let j=0;j<half.length;j++)for(let k=0;k<8;k++){
   let v=half[j][k]
   if(v==='.')continue
   if(shade)v='467'.includes(v)?(v==='4'?'3':'p'):'1'
   else if(rush)v=v==='4'?'i':v==='2'?'h':'j'
   else if(focus&&i>=4&&i<=7&&v==='4')v='9'
   dot(side-d*k,y+j,v)
  }
 }
 if(shut){
  for(let a of [hx-3,hx+1]){
   if(shade||rush||howl)stamp(a,y+10,['88','99','99'])
   else stamp(a,y+11,['22'])
  }
 }else{
  for(let j=0;j<5;j++)for(let k=0;k<10;k++)dot(hx-5+k,y+9+j,looks[4][j*2][k*2])
 }
 if(keys||bells){
  if(keys){
   stamp(6,33,['.11111111111111111111111111.','1565656565656565656565656561','1313131313131313131313131311','1565656565999999996565656561','1111111111111111111111111111'])
  }
  for(let d of [-1,1]){
   let a=x+d*8,b=30+d*step
   if(bells){
    stamp(a-3,33,['..ddd..','.dcdcd.','.dcddd.','cddddde','..1e1..'])
    stamp(a-2,b-1,['.222.','2ddd2','.222.'])
   }else{
    line(x+d*5,31,a+d*2,b-1,2)
    stamp(a-1,b-1,['222','332'])
    line(a+d*2,b-1,a+d*4,b+1,6)
    line(a+d*2,b-2,a+d*4,b,8)
   }
   if(step*d===2){
    star(a+d*7,30,bells?13:9,2)
    if(keys)line(a+d*3,34,a+d*5,34,9)
   }
  }
 }
 if(lute){
  stamp(x-6,hem+2,['..eee..','.edcde.','edddcde','ed11dde','.edddde','..eee..'])
  line(x-2,hem+6,x+9,hem+1,14)
  line(x-2,hem+5,x+9,hem,12)
  stamp(x+8,hem-3,['.ed','ded','ee.'])
  stamp(x-4,hem+2+beat,['22','12'])
 }
 if(lute||bells)for(let k=0;k<2;k++){
  let j=(i+k*6)%12
  stamp(k?31:5,23-j,['..ddd','..d.d','..d..','ddd..','dd...'])
 }
 if(map){
  stamp(x-8,31,['.eeeeee..eeeeee.','edccccceedccccce','eccecccddeccdcce','ecceeeeddedcccce','eccccceddcceeece','12eeeeedeeeee221','......eeee......'])
  dot(x-4+i%8,34+bob,11)
 }
 if(slash){
  const angle=t-Math.PI
  ring(x,26,17,10,10,angle-1.7,angle)
  ring(x,26,16,9,8,angle-1.3,angle)
  ring(x,26,15,8,9,angle-.85,angle)
  const a=x+Math.round(16*Math.cos(angle)),b=26+Math.round(9*Math.sin(angle))
  line(x,29,a,b,6);line(x,28,a,b-1,8)
  stamp(x-2,27,['.222.','25652','.222.'])
  star(a,b,9)
 }
 if(dream){
  const a=30,b=32-2*lift
  line(25,32,a,b+1,5)
  stamp(a-2,b-4,['..c..','.ded.','ekjke','ejije','.ded.','..d..'])
  if(lift>2)star(a,b-6,19)
 }
 if(charm){
  const a=x+Math.round(13*Math.cos(t)),b=26+Math.round(7*Math.sin(t))
  ring(x,26,13,7,5,t-1,t)
  stamp(a-3,b-3,['..ddd..','.dc8cd.','dcbbbcd','d9b8b9d','dcb9bcd','.d99cd.','..ddd..'])
  star(a+3,b-3,12)
 }
 if(bow&&lift){
  line(x+3,33,x+10,33-lift,6)
  line(x+3,32,x+10,32-lift,8)
  if(lift>=4)star(x+11,32-lift,9)
 }
 if(focus){
  ring(x,32,2+Math.abs(bob),2,9)
  star(x,32,8,1+Math.abs(bob))
 }
 if(howl&&lift>=2){
  for(let d of [-1,1])line(x+3*d,32,x+9*d,25-lift,9)
  star(x-1,29,9,2)
 }
 return p
}
module.exports={palette,gaze,draw,extra,titles,timing}
