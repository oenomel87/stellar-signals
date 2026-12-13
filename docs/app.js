'use strict'
const $=id=>document.getElementById(id)
const dialog=document.querySelector('dialog')
let ko=(localStorage.getItem('lang')||navigator.language).startsWith('ko')
let folded=false,signal=[],stars=[],page=0,active=null,bins=null
const tr=(en,kr)=>ko?kr:en
const num=(v,n)=>v===''?'—':Number(v).toFixed(n)
function graph(id,points,lo,hi,band=false){
 const el=$(id),w=el.clientWidth,h=el.clientHeight,r=window.devicePixelRatio||1
 if(!w||!points.length)return
 el.width=w*r;el.height=h*r
 const ctx=el.getContext('2d')
 ctx.scale(r,r)
 const low=band?Math.min(...points.map(a=>a[1])):-18
 const high=band?Math.max(...points.map(a=>a[2])):9
 const x=v=>46+(w-70)*(v-lo)/(hi-lo)
 const y=v=>15+(h-50)*(high-v)/(high-low||1)
 ctx.font='11px monospace'
 ctx.fillStyle=band?'#405675':'#aac2d6'
 ctx.strokeStyle=band?'#dde4eb':'#294158'
 ctx.textAlign='right'
 for(let i=0;i<=3;i++){
  const v=low+(high-low)*i/3
  ctx.fillText(v.toFixed(band?2:0)+'%',43,y(v)+4)
  ctx.beginPath();ctx.moveTo(46,y(v));ctx.lineTo(w-24,y(v));ctx.stroke()
 }
 ctx.textAlign='center'
 const ticks=w<410?3:5
 for(let i=0;i<=ticks;i++){
  const t=lo+(hi-lo)*i/ticks
  ctx.fillText(t.toFixed(hi<2?2:0),x(t),h-10)
 }
 for(const [t,v,b] of points){
  ctx.fillStyle=band?'#116779':v<-7?'#ffc47e':'#81dcdac2'
  if(band)ctx.fillRect(x(t),y(b),Math.max(1,(w-70)/190),Math.max(1,y(v)-y(b)))
  else{ctx.beginPath();ctx.arc(x(t),y(v),v<-7?2.2:1.2,0,Math.PI*2);ctx.fill()}
 }
}
function draw(){
 if(!signal.length)return
 const pts=folded?signal.map(([t,v])=>[(((t-1327.769084)/11.7752966+1.15)%1)-.15,v]):signal
 graph('hero',pts,folded?-.15:1325,folded?.85:1354)
 $('caption').textContent=tr('Flux change · 10 min means · ','밝기 변화 · 10분 평균 · ')+(folded?tr('Orbital phase','공전 위상'):'BTJD')
 for(const id of ['time','phase'])$(id).setAttribute('aria-pressed',String(folded===(id==='phase')))
 if(dialog.open&&bins)graph('detail',bins,1325,1354,true)
}
function list(){
 const q=$('query').value.toLowerCase().replace(/^\s*tic\s*/,'').trim()
 const mode=$('filter').value,sort=$('sort').value
 const matches=stars.filter(s=>(s.tic.includes(q)||(s.tic==='300013489'&&q==='300013485'))&&(!mode||s[mode]))
 if(sort)matches.sort((a,b)=>sort==='mag'?Number(a.mag||99)-Number(b.mag||99):b.spread-a.spread)
 const start=page*10
 $('list').innerHTML='<div class="row labels"><span>TIC</span><span>Tmag</span><span>'+tr('Spread','변화 폭')+' %</span><span>LS ('+tr('d','일')+')</span></div>'
 for(const s of matches.slice(start,start+10)){
   const button=document.createElement('button')
   button.className='row'
   button.innerHTML='<b>'+s.tic+' <em>'+s.group+'</em></b><span>'+num(s.mag,2)+'</span><span>'+num(s.spread,3)+'</span><span>'+num(s.period,4)+'</span>'
   button.onclick=()=>openCurve(s)
   $('list').append(button)
 }
 $('count').textContent=matches.length?(start+1)+'–'+Math.min(matches.length,start+10)+' / '+matches.length.toLocaleString():tr('No matches','검색 결과 없음')
 $('prev').disabled=!page;$('next').disabled=start+10>=matches.length
}
async function get(path){
 const response=await fetch(path)
 if(!response.ok)throw Error(path)
 return response.json()
}
async function openCurve(s){
 active=s;bins=null
 $('title').textContent='TIC '+s.tic
 $('mast').href='https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20'+s.tic
 $('info').textContent='Tmag '+num(s.mag,2)+' · LS '+num(s.period,5)+' d'+(s.tic==='300013489'?tr(' · Possible source TIC 300013485',' · 변광원 후보 TIC 300013485'):'')
 $('note').textContent=tr('Loading…','불러오는 중…')
 $('detail').width=1
 dialog.showModal()
 try{
  const data=await get('curves/'+s.batch+'.json')
  if(active!==s)return
  bins=data[s.tic].flatMap((v,i)=>v?[[1325+(i+.5)/6,...v]]:[])
  $('note').textContent=tr('BTJD · Range of ten-minute means in each four-hour interval.','BTJD · 4시간 구간별 10분 평균 밝기의 최솟값과 최댓값')
  draw()
 }catch{if(active===s)$('note').textContent=tr('Preview unavailable','미리보기를 불러오지 못했습니다.')}
}
function render(){
 document.documentElement.lang=ko?'ko':'en'
 for(const e of document.querySelectorAll('[data-ko]')){
  e.dataset.en??=e.textContent
  e.textContent=tr(e.dataset.en,e.dataset.ko)
 }
 $('lang').textContent=tr('한국어','English')
 $('query').placeholder=tr('Search TIC ID','TIC 번호 검색')
 draw();list()
}
$('lang').onclick=()=>{ko=!ko;localStorage.setItem('lang',tr('en','ko'));render()}
for(const id of ['time','phase'])$(id).onclick=()=>{folded=id==='phase';draw()}
for(const id of ['filter','sort','query'])$(id).oninput=()=>{page=0;list()}
$('prev').onclick=()=>{page--;list()}
$('next').onclick=()=>{page++;list()}
window.addEventListener('resize',draw)
render()
Promise.all([get('index.json'),get('signal.json')]).then(data=>{[stars,signal]=data;render()}).catch(()=>{$('count').textContent=tr('Reload to retry','페이지를 다시 불러오세요')})
