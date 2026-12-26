// On the hosted site the model is fetched independently from the interface and photographs.
async function decodeHostedModel(){
 const aborter=new AbortController();
 $('liteLink')?.addEventListener('click',()=>aborter.abort(),{once:true,capture:true});
 const response=await fetch('assets/town.glb.gz',{signal:aborter.signal});
 if(!response.ok)throw new Error('模型资源无法加载: '+response.status);
 const buf=new Uint8Array(await response.arrayBuffer()),raw=buf[0]===31&&buf[1]===139?gunzipSync(buf):buf;
 $('modelbin')?.remove();return raw.byteOffset===0&&raw.byteLength===raw.buffer.byteLength?raw.buffer:raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength);
}
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
import * as T from 'three';import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const clockWater={value:0};const $=id=>document.getElementById(id),{cams,path}=data,V=([x,y,z])=>new T.Vector3(x,z,-y),P=path.map(V),S=new T.Scene(),C=new T.PerspectiveCamera(42,1,.52,355),R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:false,powerPreference:'high-performance'}),ctrl=new OrbitControls(C,R.domElement);
document.body.prepend(R.domElement);const smallDevice=matchMedia('(pointer: coarse)').matches||innerWidth<760;let nativeDpr=Math.min(devicePixelRatio,smallDevice?1.15:1.5),qualityDpr=nativeDpr,qualityMode=0;R.setPixelRatio(qualityDpr);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;
const sky=document.createElement('canvas');sky.width=1536;sky.height=1024;const ctx=sky.getContext('2d'),bg=ctx.createRadialGradient(755,427,40,773,425,815);
bg.addColorStop(0,'#394353');bg.addColorStop(.57,'#252f43');bg.addColorStop(1,'#101726');ctx.fillStyle=bg;ctx.fillRect(0,0,1536,1024);
for(let j=0;j<700;j++){ctx.fillStyle='rgba(211,226,255,'+Math.random()*.54+')';ctx.beginPath();ctx.arc(Math.random()*1536,Math.random()*1024,Math.random()*.98,0,7);ctx.fill()}
const nightSky=new T.CanvasTexture(sky);nightSky.colorSpace=T.SRGBColorSpace;
const dayCanvas=document.createElement('canvas');dayCanvas.width=1536;dayCanvas.height=1024;
const dc=dayCanvas.getContext('2d'),dg=dc.createLinearGradient(0,0,0,1024);dg.addColorStop(0,'#87bddf');dg.addColorStop(.58,'#c0dfef');dg.addColorStop(1,'#edf2f3');dc.fillStyle=dg;dc.fillRect(0,0,1536,1024);
const daySky=new T.CanvasTexture(dayCanvas);daySky.colorSpace=T.SRGBColorSpace;
const dayMix={value:0};let dayMode=false;
S.background=nightSky;S.fog=new T.FogExp2(0x303b50,.0041);
const hemi=new T.HemisphereLight(0xd9d2c8,0xd5ad83,1.14);S.add(hemi);let L=new T.DirectionalLight(0xe5e5f6,1.03);L.position.set(-48,62,49);L.castShadow=true;L.shadow.mapSize.set(smallDevice?1024:2048,smallDevice?1024:2048);Object.assign(L.shadow.camera,{left:-63,right:63,bottom:-63,top:63,near:1,far:220});L.shadow.normalBias=.048;L.shadow.bias=-.00016;S.add(L);const warmth=new T.DirectionalLight(0xffc994,.52);warmth.position.set(30,24,45);S.add(warmth);
const glowDpr={value:qualityDpr};const lightSites=[];for(let [x,y,z] of [[-25,-16,5],[-35,-5,7],[-29,18,9],[-5,30,13],[24,26.5,16.8],[31,-6,5],[38,-8,5.16],[46,-11,4.83],[15,-24,5],[-9,-29,5],[-20,-33,4.8],[-2,-34,5.4],[34,-24,5],[-27,25,12.4],[-18.72,27.62,11.19],[-36,-.2,6.9],[-28.8,-15,4.4],[0,-4,6],[-7,3,5],[7,3,5],[0,10,6],[27,16,9],[-18,-6,5],[12,11,8]]){
lightSites.push({pos:V([x,y,z]),intensity:x===-18.72?13:x===-28.8?7:x===-27?11:x===38?24:40})}
for(const a of data.mountainLights||[])lightSites.push({pos:V(a),intensity:24})
const streetStart=lightSites.length;for(const q of data.streetLights||[])lightSites.push({pos:V(q),intensity:18});
const countStreet=data.streetLights?.length||0;const fixedSites=[0,1,2,3,4,5,6,8,9,12,15,17,20,24,31,...Array.from({length:Math.min(4,countStreet)},(_,i)=>streetStart+Math.floor((i+.5)*countStreet/Math.min(4,countStreet)))];
const warmLights=Array.from({length:fixedSites.length},()=>{let l=new T.PointLight(0xffc184,0,17.2,1.48);S.add(l);return l});
let lightsConfigured=false;const emittingMaterials=new Map();
function refreshLights(force=false){
 if(lightsConfigured&&!force)return;lightsConfigured=true;
 for(let i=0;i<warmLights.length;i++){const l=warmLights[i],v=lightSites[fixedSites[i]];l.position.copy(v.pos);l.intensity=v.intensity*(dayMode?.15:.48)}
}
function setDayMode(value){
 dayMode=!!value;dayMix.value=dayMode?1:0;S.background=dayMode?daySky:nightSky;
 S.fog.color.setHex(dayMode?0xd6e5ef:0x303b50);hemi.color.setHex(dayMode?0xe4f3ff:0xd9d2c8);hemi.groundColor.setHex(dayMode?0xdaccb8:0xd5ad83);hemi.intensity=dayMode?1.73:1.14;
 L.color.setHex(dayMode?0xffefcf:0xe5e5f6);L.intensity=dayMode?1.86:1.03;L.position.set(dayMode?-38:-48,dayMode?79:62,dayMode?34:49);
 warmth.intensity=dayMode?.12:.52;
 for(const [m,e] of emittingMaterials)m.emissiveIntensity=e*(dayMode?.43:1);
 refreshLights(true);fireworks.visible=!dayMode;lampHalo && (lampHalo.visible=!dayMode);R.shadowMap.needsUpdate=true;lastBloom=0;dirty=true;
 document.body.classList.toggle('daylight',dayMode);$('daymode').textContent=dayMode?'夜晚模式':'白天模式';
}
ctrl.minDistance=5;ctrl.maxDistance=245;ctrl.maxPolarAngle=1.48;
ctrl.mouseButtons.LEFT=T.MOUSE.PAN;ctrl.mouseButtons.RIGHT=T.MOUSE.ROTATE;ctrl.mouseButtons.MIDDLE=T.MOUSE.DOLLY;
ctrl.touches.ONE=T.TOUCH.PAN;ctrl.touches.TWO=T.TOUCH.DOLLY_ROTATE;
const ray=new T.Raycaster(),mouse=new T.Vector2(),canvas=R.domElement;let down=null,town;
function hitZone(x,y){
 mouse.set(x/innerWidth*2-1,1-y/innerHeight*2);ray.setFromCamera(mouse,C);
 let h=ray.intersectObject(town,true)[0];if(!h)return -1;
 let n=h.object.name,u=h.point.x,v=-h.point.z;
 if(n.includes('山门石桥'))return u<0?1:4;
 let keys=[/木屋餐厅|烛窗|壁炉/,/温室|卧佛|暖翠|溪谷/,/旋转木马|过山车|碰碰|旋梦/,/索道|云岭|太舞|富龙/,/模式口|禅雪/,/银杏|运河|荷桥桥体/,/彩色码头|彩湾|东港|礁|渔船/,/摩天轮|听涛|金滩|沙滩|帆船/,/星树|星愿|圣诞/];
 let id=keys.findIndex(r=>r.test(n));if(id>=0)return id;
 if(v<-36)return u<3?7:6;if(Math.hypot(u,v)<12)return 8;
 if(u>25&&v>0&&v<10)return 5;
 if(v<-19&&u<3&&u>-38)return 7;
 if(v<-15&&u>4)return 6;
 let ds=cams.map(c=>Math.hypot(u-c.tar[0],v-c.tar[1]));return ds.indexOf(Math.min(...ds))
}
canvas.addEventListener('pointerdown',e=>{down=e.button===0&&e.isPrimary?[e.clientX,e.clientY]:null});
canvas.addEventListener('pointermove',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)down=null});
canvas.addEventListener('pointercancel',()=>down=null);
canvas.addEventListener('pointerup',e=>{if(!down||!town||e.button!==0||window.cmLight)return;down=null;if(stage==='wait'){ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),C);if(ray.intersectObject(part.NoelGift,true).length){read();return}}if(guided)return;let i=hitZone(e.clientX,e.clientY);if(i>=0)go(i)});
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.style.cursor='grab';
let idx=-1,motion,travel=false,dirty=true,last=0,route=new T.CatmullRomCurve3(P),dist=[0];for(let i=1;i<P.length;i++)dist.push(dist[i-1]+P[i].distanceTo(P[i-1]));
const loc=u=>route.getPointAt(Math.min(1,Math.max(0,u/dist.at(-1))));
let rail=new T.Mesh(new T.TubeGeometry(route,550,.094,6,false),new T.MeshBasicMaterial({color:0xffb441}));rail.position.y=.29;rail.visible=false;S.add(rail);let spur=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(data.ring.map(V)),100,.074,6,false),new T.MeshBasicMaterial({color:0xa5e4ec}));rail.add(spur)
function resize(){nativeDpr=Math.min(devicePixelRatio,(matchMedia('(pointer: coarse)').matches||innerWidth<760)?1.15:1.5);qualityDpr=qualityMode===1?nativeDpr:qualityMode===2?Math.min(nativeDpr,.82):Math.min(nativeDpr,qualityDpr);R.setPixelRatio(qualityDpr);glowDpr.value=qualityDpr;R.setSize(innerWidth,innerHeight);C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();dirty=true}
onresize=resize;resize()
cams[8].index=406;
let guided=false,stage='free',elapsed=0,page=0,opened=false,reading=false,score=0,mode=0;
const part={},legs=[],harness=[],halo=new T.PointLight(0xffaa46,4.8,3.8),shineTree=new T.PointLight(0xffc457,0,18);
shineTree.position.set(0,10,3);S.add(halo,shineTree);
const up=new T.Vector3(0,1,0),front=new T.Vector3(1,0,0),doors=(data.giftPoints||data.doors).map(V),yaw=d=>Math.atan2(-d.z,d.x);
const giftColors=[0xb6192a,0x21836b,0x8542a2,0x255eac,0xbf7c30,0x23788d,0xbc4f91,0x46684d,0xe6c6a4];let giftMaterials=[],ribbons=[];
// Four independent, continuously curved leather traces. Batch each into one dynamic tube.
const tracePoints=[],traceSegments=22,traceSides=8;
function newTrace(){
 const g=new T.BufferGeometry(),p=new Float32Array((traceSegments+1)*traceSides*3),n=new Float32Array(p.length),ix=[];
 for(let j=0;j<traceSegments;j++)for(let k=0;k<traceSides;k++){const a=j*traceSides+k,b=j*traceSides+(k+1)%traceSides,c=b+traceSides,d=a+traceSides;ix.push(a,b,d,b,c,d)}
 g.setAttribute('position',new T.BufferAttribute(p,3).setUsage(T.DynamicDrawUsage));g.setAttribute('normal',new T.BufferAttribute(n,3).setUsage(T.DynamicDrawUsage));g.setIndex(ix);
 const o=new T.Mesh(g,new T.MeshStandardMaterial({color:0x9c683f,roughness:.86}));o.frustumCulled=false;o.castShadow=false;return o;
}
function drawTrace(index,from,to,f,g){
 const o=harness[index],d=from.distanceTo(to),lead=Math.min(.39,d*.32);
 const p1=from.clone().addScaledVector(f,lead),p2=to.clone().addScaledVector(g,-lead);
 p1.y-=.13;p2.y-=.13;
 const bez=new T.CubicBezierCurve3(from,p1,p2,to),pos=o.geometry.attributes.position,norm=o.geometry.attributes.normal,pts=[];
 for(let j=0;j<=traceSegments;j++){
  const t=j/traceSegments,p=bez.getPoint(t),tangent=bez.getTangent(t),side=new T.Vector3().crossVectors(tangent,up).normalize(),vertical=new T.Vector3().crossVectors(side,tangent).normalize();pts.push(p);
  for(let k=0;k<traceSides;k++){
   const a=k*Math.PI*2/traceSides,v=side.clone().multiplyScalar(Math.cos(a)).addScaledVector(vertical,Math.sin(a)),q=p.clone().addScaledVector(v,.024),id=j*traceSides+k;pos.setXYZ(id,q.x,q.y,q.z);norm.setXYZ(id,v.x,v.y,v.z);
  }
 }
 pos.needsUpdate=norm.needsUpdate=true;tracePoints[index]=pts;
}
function install(root){
 for(let key of ['NoelSled','NoelSanta','NoelGift','NoelDeer0','NoelDeer1','NoelBoot0','NoelBoot1','NoelArm0','NoelArm1',...Array.from({length:8},(_,i)=>'Hoof'+Math.floor(i/4)+i%4)]){
 let o=root.getObjectByName(key);part[key]=o;o.traverse(m=>m.live=true);S.add(o)}
 part.NoelGift.traverse(o=>{if(o.isMesh&&['b6192a','da2936'].includes(o.material.name)){const lid=o.material.name==='da2936';o.material=o.material.clone();giftMaterials.push({m:o.material,lid})}else if(o.isMesh&&['e9ad56','ffb958'].includes(o.material.name)){o.material=o.material.clone();ribbons.push(o.material)}});
 const rest=root.getObjectByName('NoelTraces');if(rest)rest.visible=false;
 for(let i=0;i<4;i++){const h=newTrace();S.add(h);harness.push(h)}
}
function team(u,step=0,walk=0,bend=0,returnTurn=-1){
 const stop=idx<0?0:idx,spot=doors[stop],start=P[cams[stop].index],ang=yaw(spot.clone().sub(start));
 let p=loc(u),f=loc(u+1).sub(loc(u-1)).normalize(),r=new T.Vector3(-f.z,0,f.x).normalize(),a=yaw(f),sled=part.NoelSled;
 sled.position.copy(p).y+=.076;sled.rotation.set(0,a,Math.asin(f.y),'YZX');
 for(let k=0;k<2;k++){
 let offset=k?1:-1,ob=part['NoelDeer'+k],t=u+2.56,v=loc(t),g=loc(t+.65).sub(loc(t-.65)).normalize();
 if(t>dist.at(-1)){v.addScaledVector(f,t-dist.at(-1));g=f}
 const side=new T.Vector3(-g.z,0,g.x).normalize();
 ob.position.copy(v).addScaledVector(side,.47*offset);ob.position.y+=.089+step*.026*Math.sin(4.7*u+k*.55);ob.rotation.set(0,yaw(g),Math.asin(g.y),'YZX')
 for(let j=0;j<4;j++){
 let boot=part['Hoof'+k+j];boot.position.set(j<2?.314:-.32,.813,(.5-j%2)*.265).applyQuaternion(ob.quaternion).add(ob.position);boot.quaternion.copy(ob.quaternion);boot.rotateZ(step*.62*Math.sin(u*2.35+Math.PI*(j===0||j===3?1:0)+k*.55))}
 // Each deer has independent left and right traces; attach at outward-facing flank rings.
  for(let j=0;j<2;j++){
   const sign=j?1:-1;
   const from=new T.Vector3(1.16,.78,.47*offset+sign*.13).applyQuaternion(sled.quaternion).add(sled.position);
   const to=new T.Vector3(-.55,.89,sign*.29).applyQuaternion(ob.quaternion).add(ob.position);
   drawTrace(k*2+j,from,to,f,g);
  }
 }

 const santa=part.NoelSanta,dir=spot.clone().sub(start);dir.y=0;dir.normalize();
 let seat=sled.position.clone().addScaledVector(f,.21);seat.y+=.39;
 let land=start.clone().addScaledVector(dir,Math.min(1.24,spot.distanceTo(start)-.83));land.y+=.135;
 let dest=spot.clone().addScaledVector(dir,-1.07);const length=spot.clone().sub(start).setY(0).length();let edges=[1.82,1.6,2.23,1.84,1.735,1.83,1.84,2.37,.82];let edge=Math.max(.4,Math.min(edges[stop],length*.87)),N=Math.max(2,Math.round((length-edge)/([0,6,7].includes(stop)?.325:.43)));const treadAt=x=>{const profile=data.entryProfiles?.[stop];if(profile){let z=start.y+.093;for(const q of profile){if(q[0]>x+.001)break;z=q[1]}return z+.018}let u=Math.max(0,Math.min(1,(x-edge)/Math.max(.01,length-edge)));return start.y+.105+(spot.y-start.y-.105)*(Math.ceil(u*N)/N)+.018};if(stop!==8){land.y=treadAt(Math.min(1.24,Math.max(.02,length-.83)));dest.y=treadAt(Math.max(0,length-1.07));}
 let jump=Math.min(1,walk*2.45),progress=Math.max(0,(walk-.40816)/.59184);
 santa.position.lerpVectors(seat,land,jump).lerp(dest,progress);
 santa.position.y+=.36*Math.sin(jump*Math.PI)+.047*Math.abs(Math.sin(progress*10))-.12*bend;
 const angleDiff=(v,w)=>Math.atan2(Math.sin(v-w),Math.cos(v-w));
 let facing=a+jump*angleDiff(ang,a),turning=returnTurn>=0;
 if(turning){
  let reverse=ang+Math.PI;
  if(returnTurn<1)facing=ang+Math.PI*(returnTurn*returnTurn*(3-2*returnTurn));
  else facing=reverse+(1-jump)*angleDiff(a,reverse);
 }
 santa.rotation.set(0,facing,-.31*bend,'YZX');
 // Separate shoulder joints: arms support the parcel, release, then fall back into a natural walking swing.
 let hold=stage==='out'?1-T.MathUtils.smoothstep(elapsed,3.05,3.38):stage==='drive'?.42:0;
 for(let i=0;i<2;i++){let arm=part['NoelArm'+i],sgn=i?1:-1;arm.position.set(0,1.06,-sgn*.284).applyQuaternion(santa.quaternion).add(santa.position);arm.quaternion.copy(santa.quaternion);arm.rotateZ(-.59*(1-hold)+(1-hold)*.22*Math.sin(progress*4*Math.PI+i*Math.PI));}
 for(let i=0;i<2;i++){let b=part['NoelBoot'+i];b.position.set(0,.542,(i-.5)*.293).applyQuaternion(santa.quaternion).add(santa.position);b.quaternion.copy(santa.quaternion);b.rotateZ((1-jump)*1.14+(i?1:-1)*.47*Math.sin(progress*Math.PI*4)*(turning?-1:1))}
}
function parcel(at){
 const obj=part.NoelGift;obj.position.copy(at);obj.position.y+=.043;obj.rotation.y=idx===6?Math.PI:.24;obj.visible=true;
 halo.position.copy(at);halo.position.y+=1.26;halo.visible=true}
function floatGift(){
 let q=part.NoelGift.position.clone();q.y+=1.36;q.project(C);
 $('gift').hidden=stage!=='wait'||reading||!!motion||q.z>1||Math.abs(q.x)>.96||Math.abs(q.y)>.88;
 $('gift').style.left=Math.max(69,Math.min(innerWidth-69,(q.x+1)*innerWidth/2))+'px';$('gift').style.top=(1-q.y)*innerHeight/2+'px'}
function ui(){collect();
 let c=cams[idx];$('name').textContent=c?c.name:'Christmas Memories · 2026';
 $('date').textContent=c?String(idx+1).padStart(2,'0')+'　 /　 '+c.date:'A little town, a year of wonderful memories.';
 $('place').textContent=c?cmPlaces[idx]:'';
 [...$('menu').children].forEach((b,i)=>b.classList.toggle('sel',i===idx+1));
 $('menu').hidden=guided;$('free').textContent=guided?'退出跟随':idx<0?'自由漫游':'全镇俯瞰';
 $('play').textContent=stage==='done'?'再读一遍来信':stage==='wait'?(idx===8?'拆开来信':'拆开礼物'):!guided?'跟随圣诞老人':paused?'继续旅程':'暂停旅程';
 $('gift').textContent=idx===8?'✧ 拆开来信':'✧ 点击礼物';
 $('toast').textContent=stage==='drive'?'下一站　·　'+cams[idx+1].name:stage==='out'?'圣诞老人正在送礼物…':stage==='back'?'下一站见！':stage==='done'?'圣诞快乐，愿我们岁岁同行。':guided?'已收集　'+score+' / 8　份回忆':idx<0?'':'自由漫游　·　点击礼盒阅读';
}
function go(i,instant=false,guide=false){
 $('gift').hidden=true;idx=i;if(i>=0){$('gift').style.setProperty('--gift-color','#'+giftColors[i].toString(16).padStart(6,'0'));$('gift').style.setProperty('--gift-ink',i===8?'#692837':'#fff5dc')}guided=guide;travel=paused=false;elapsed=0;stage=guide?'out':i<0?'free':'wait';
 shineTree.intensity=0;part.NoelGift.visible=halo.visible=false;part.NoelGift.scale.setScalar(.74);if(i>=0)for(const {m,lid} of giftMaterials){m.color.setHex(giftColors[i]);if(lid)m.color.multiplyScalar(1.28)}for(const m of ribbons){m.color.setHex(i===8?0x9a2136:0xe9ad56);if(m.emissive)m.emissive.setHex(i===8?0x52101b:0xe9ad56)}
 for(let ob of [...Object.values(part),...harness])if(ob!==part.NoelGift)ob.visible=i>=0&&guide;
 let d=cams[i],v=d?V(d.pos):V([0,-117,104]),t=d?V(d.tar):new T.Vector3(0,1.5,0),f=d?2*Math.atan(18/d.lens/Math.min(1.777,C.aspect))*180/Math.PI:44.5;
 if(C.aspect<1){v.sub(t).multiplyScalar(d?1.25:Math.min(2.1,.88/C.aspect)).add(t);f=d?Math.min(94,2*Math.atan(15/d.lens/C.aspect)*180/Math.PI):55}
 if(guide){team(dist[d.index]);t=doors[i].clone().lerp(P[d.index],.49);t.y+=1.1;v=V([[9,-6,6],[9,-7,7],[7,-9,6],[6,-10,6],[6,-9,7],[-7,-10,7],[-7,9,6],[10,4,7],[4,-10,6]][i]).normalize().multiplyScalar(C.aspect<1?15.8:11.15).add(t);f=44}
 else if(d)parcel(doors[i]);
 motion={start:performance.now(),ms:instant?0:guide?1560:1200,a:C.position.clone(),b:v,x:ctrl.target.clone(),y:t,f0:C.fov,f};ui();dirty=true
}
function sparks(){
 $('burst').replaceChildren();for(let j=0;j<72;j++){let a=j*2.4,s=document.createElement('i');s.innerText=j%3?'✧':'❄';s.style.setProperty('--x',Math.cos(a)*(14+j%26)+'vw');s.style.setProperty('--y',Math.sin(a)*(16+j%31)+'vh');s.style.animationDelay=j*.016+'s';$('burst').append(s)}
}
function update(dt){
 if(reading||paused)return;
 if(stage==='drive'){
 time+=dt;let a=dist[cams[idx].index],b=dist[cams[idx+1].index],d=Math.min(1,time/(1.2+(b-a)/5.65)),u=a+(b-a)*d,p=loc(u),dir=loc(u+4).sub(loc(u-4)).normalize(),eye=p.clone().addScaledVector(dir,-7.6).add(new T.Vector3(dir.z*.45,7.35,-dir.x*.45));team(u,1);
 C.position.lerp(eye,1-Math.exp(-dt*4));ctrl.target.lerp(loc(u+1.75).add(new T.Vector3(0,.97,0)),1-Math.exp(-dt*4));C.fov+=(56-C.fov)*(1-Math.exp(-dt*4));dirty=true;if(d===1)go(idx+1,false,true)
 }else if((stage==='out'||stage==='back')&&!motion){
 elapsed+=dt;dirty=true;const back=stage==='back',turn=back?Math.min(1,elapsed/.64):-1,moveTime=back?Math.max(0,elapsed-.64):elapsed,u=Math.min(1,moveTime/2.33),drop=Math.max(0,Math.min(1,(elapsed-2.33)/1.05));
 team(dist[cams[idx].index],0,back?1-u:u,back?0:Math.sin(drop*Math.PI),turn);
 if(back){if(u===1){stage='drive';travel=true;time=0;ui()}}
 else{
 let pos=part.NoelSanta.position.clone().add(new T.Vector3(.70,.72,0).applyQuaternion(part.NoelSanta.quaternion));const dropEase=drop*drop*(3-2*drop);pos.lerp(doors[idx],dropEase);parcel(pos);part.NoelGift.rotation.y=part.NoelSanta.rotation.y+Math.atan2(Math.sin((idx===6?Math.PI:.24)-part.NoelSanta.rotation.y),Math.cos((idx===6?Math.PI:.24)-part.NoelSanta.rotation.y))*dropEase;part.NoelGift.scale.setScalar(.59+.15*dropEase)
 if(drop===1){stage='wait';if(idx===8){shineTree.intensity=135;sparks();let v=V(cams[8].pos),t=V(cams[8].tar);motion={start:performance.now(),ms:1800,a:C.position.clone(),b:v,x:ctrl.target.clone(),y:t,f0:C.fov,f:C.aspect<1?56:45}}ui()}
 }
 }else if(stage==='wait'&&!still){elapsed+=dt;part.NoelGift.scale.setScalar(.74+.012*Math.sin(elapsed*3));halo.intensity=5.6+1.8*Math.sin(elapsed*3);if(idx===8&&guided)shineTree.intensity=112+42*Math.sin(2*elapsed);dirty=true}
}
for(let i=-1;i<9;i++){let b=document.createElement('button');b.innerText=i<0?'全景':cams[i].name;b.onclick=()=>go(i);$('menu').append(b)}
$('rail').onclick=()=>{rail.visible=!rail.visible;$('rail').textContent=rail.visible?'隐藏路线':'显示路线';dirty=true}
let time=0,paused=false
const tokens=['M2 11L12 3L22 11M5 10V21H19V10M10 21V15H14V21','M5 20Q4 4 20 3Q21 19 5 20M4 22L16 8','M12 2L22 10H2ZM6 10V19M18 10V19M12 10V19M3 20H21','M1 19L8 7L11 11L15 4L23 19ZM11 11L7 18','M3 19H21M6 19V11H18V19M2 12Q10 9 12 5Q14 9 22 12ZM12 5V2','M2 5Q7 4 12 7Q17 4 22 5V19Q17 18 12 21Q7 18 2 19ZM12 7V21','M13 2L21 15H13ZM10 6V15H3ZM2 18H22L18 22H6Z','M2 18Q7 15 12 18T22 18M2 22Q7 19 12 22T22 22M6 15A6 6 0 1 1 18 15'];
const garland=tokens.map((path,i)=>{
 let cv=document.createElement('canvas');cv.width=cv.height=128;let context=cv.getContext('2d');context.scale(4,4);context.translate(4,4);context.fillStyle=['#9a2331','#125342','#a9342d','#264266'][i%4];context.strokeStyle='#ffe2a0';context.lineWidth=1.35;context.beginPath();context.arc(12,12,14,0,Math.PI*2);context.fill();context.stroke();context.stroke(new Path2D(path));let tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;let sp=new T.Sprite(new T.SpriteMaterial({map:tex,depthWrite:false}));sp.visible=false;S.add(sp);let h=5.9+i*1.22,r=(1-(h-4)/16)*5.12,a=[-.45,.61,-.05,-.83,.49,-.27,.71,.1][i];sp.position.set(r*Math.sin(a),h,r*Math.cos(a));sp.scale.setScalar(.83);return sp
});
function collect(){
 garland.forEach((sp,i)=>sp.visible=i<score);
 $('keeps').innerHTML=tokens.map((p,i)=>'<svg viewBox="0 0 24 24" class="'+(i<score?'earned':'')+'"><path d="'+p+'"/></svg>').join('');$('keeps').hidden=!guided&&stage!=='done'}

ctrl.addEventListener('start',()=>{if(!guided||stage==='wait')motion=null});ctrl.addEventListener('change',()=>dirty=true)
$('free').onclick=()=>{if(!guided&&idx<0){$('toast').textContent='点击建筑，或从下方选择一站';go(-1);$('toast').textContent='点击建筑，或从下方选择一站';return}go(-1)}
$('play').onclick=()=>{if(stage==='done'){read();return}if(stage==='wait'){read();return}if(!guided){score=0;if(!audioTouched)setAudio(1);go(0,false,true);return}paused=!paused;ui()}
let audioTouched=false;
function setAudio(k){mode=k;const a=$('music'),b=$('ambient');a.volume=.33;b.volume=.56;
 for(let [i,o] of [a,b].entries()){if(!document.hidden&&(k===1||i===1&&k===2))o.play().catch(()=>{$('sound').textContent='开启声音'});else o.pause()}
 $('sound').textContent=['开启声音','音乐与自然声','仅自然声'][k]}
$('sound').onclick=()=>{audioTouched=true;setAudio((mode+1)%3)}
document.addEventListener('visibilitychange',()=>setAudio(mode))
function read(){perfFrames=perfMs=perfStart=0;if((stage!=='wait'&&stage!=='done')||reading)return;reading=true;opened=false;page=0;cmResetMotion();$('envelope').hidden=true;$('book').replaceChildren();$('cover').dataset.revealToken='';$('cover').getAnimations().forEach(a=>a.cancel());$('modal').hidden=false;$('gift').hidden=true;$('cover').hidden=false;
 for(let n of ['letter','book','pager'])$(n).hidden=true;
 $('albumtitle').textContent=idx===8?'冬日来信':cams[idx].name; $('albumplace').textContent=idx===8?'':cmPlaces[idx];cmCrest(idx);$('sub').textContent=idx===8?'致　我最亲爱的你':cams[idx].date+'　·　'+albums[idx].spreads.length+' 个双页';
 $('cover').style.setProperty('--tint',['#903437','#2e5743','#862747','#33516b','#773e2e','#245663','#3b536f','#236064','#983334'][idx]);$('seal').textContent='翻开相册';if(idx===8){cmPrepareEnvelope(()=>{opened=true;$('pager').hidden=false;for(let n of ['prev','count','next'])$(n).hidden=true;$('letter').hidden=false;$('paper').scrollTop=0;$('finish').hidden=false;$('finish').textContent='珍藏这封信';sparks();return $('letter')})}else $('seal').focus()}
$('gift').onclick=read;
function spread(dir=0){
 let pair=albums[idx].spreads[page],n=albums[idx].spreads.length,turn=cmCaptureTurn(dir);$('book').replaceChildren();
 pair.forEach((src,i)=>{let leaf=document.createElement('div');leaf.className='leaf';leaf.innerHTML='<small>✦　'+(i?cams[idx].date:cams[idx].name)+'　✦</small><img><b>❦　'+String(page*2+i+1).padStart(2,'0')+'　❦</b>';let img=leaf.querySelector('img');img.alt=cams[idx].name+' 第 '+(page*2+i+1)+' 张';img.src=src;img.onclick=()=>{$('zoom').querySelector('img').src=src;$('zoom').hidden=false};$('book').append(leaf)})
 cmFinishTurn(turn);$('count').textContent=(page+1)+' / '+n;$('prev').disabled=!page;$('next').hidden=page===n-1;$('finish').hidden=page!==n-1;$('finish').textContent=guided?'收好，去下一站':'合上相册'
}
$('cover').onclick=()=>{if(opened||idx===8||cmBusy)return;opened=true;cmRevealCover(()=>{ $('pager').hidden=false;for(let n of ['prev','count','next'])$(n).hidden=idx===8;
 if(idx===8){$('letter').hidden=false;$('paper').scrollTop=0;$('finish').hidden=false;$('finish').textContent='珍藏这封信';sparks();return $('letter')}
 $('book').hidden=false;spread();return $('book')})};
$('prev').onclick=()=>{if(!cmBusy&&page>0){page--;spread(-1)}}
$('next').onclick=()=>{if(!cmBusy&&page<albums[idx].spreads.length-1){page++;spread(1)}}
$('zoom').onclick=()=>$('zoom').hidden=true;
function closeBook(finished){cmResetMotion();$('envelope').hidden=true;perfFrames=perfMs=perfStart=0;$('modal').hidden=true;$('zoom').hidden=true;reading=false;dirty=true;
 if(guided&&finished){elapsed=0;part.NoelGift.visible=halo.visible=false;if(idx===8){stage='done';guided=false;sparks();for(let ob of [...Object.values(part),...harness])ob.visible=false}else{score++;stage='back'}}ui()}
$('close').onclick=()=>closeBook(false);$('finish').onclick=()=>closeBook(true)
onkeydown=e=>{if(!reading)return;if(!$('zoom').hidden){if(e.key==='Escape')$('zoom').click();return}
 if(e.key==='Escape')closeBook(false);if(opened&&idx!==8){if(e.key==='ArrowLeft')$('prev').click();if(e.key==='ArrowRight')$('next').click()}}
const actors=[],tmpV=new T.Vector3(),tmpQ=new T.Quaternion();let still=false,flakes;
function setup(root){install(root);
 root.updateMatrixWorld(true);
 for(const [key,f] of Object.entries(data.tracks)){
 let o=root.getObjectByName(key);if(!o)throw Error(key);actors.push([o,f]);o.traverse(c=>c.live=true)}
 const forest=new Map();
 root.traverse(o=>{if(o.isMesh&&o.name.startsWith('雪林')){
 let k=o.geometry.uuid;if(!forest.has(k))forest.set(k,[]);forest.get(k).push(o)}});
 for(const list of forest.values()){let a=list[0],m=new T.InstancedMesh(a.geometry,a.material,list.length);m.name='雪松';list.forEach((o,i)=>{m.setMatrixAt(i,o.matrixWorld);o.removeFromParent()});root.add(m)}
 const snow=new T.BufferGeometry(),pts=[];for(let i=0;i<(smallDevice?5000:9000);i++)pts.push(Math.random()*118-59,Math.random()*42,Math.random()*118-59);
 snow.setAttribute('position',new T.Float32BufferAttribute(pts,3));
 flakes=new T.Points(snow,new T.ShaderMaterial({uniforms:{t:clockWater},transparent:true,depthWrite:false,vertexShader:`uniform float t;varying float a;
 void main(){vec3 p=position;p.y=mod(p.y-t*(.71+.37*sin(p.x)),42.);p.x+=1.4*sin(t*.38+p.z);p.z+=cos(t*.36+p.x);vec4 q=modelViewMatrix*vec4(p,1.);a=.70*smoothstep(1.,12.,-q.z)*smoothstep(0.,4.,p.y)*exp(-max(0.,-q.z-34.)*.009);gl_Position=projectionMatrix*q;gl_PointSize=clamp(167./-q.z,1.8,9.8);}`,fragmentShader:`varying float a;void main(){gl_FragColor=vec4(.91,.96,1.,a*(1.-smoothstep(.12,.5,length(gl_PointCoord-.5))));}`}));S.add(flakes)
}
// Independent, irregular firework schedules across the entire snowy mountain chain.
const FW=new T.BufferGeometry(),fwPos=[],fwDir=[],fwSiteId=[],fwCol=[],fwTrail=[];
const fwPalette=[[1,.69,.24],[1,.25,.32],[.61,.82,1],[1,.90,.62],[.47,.91,.78]];
const fwSites=data.fireworkSites||[[-9,40,28.6],[3,42,31.2],[14,39,28.6]],fwCycle=180;
// Each location has its own deterministic but independently randomized firing intervals.
// Normalize a long schedule to a loop so the interval across its seam remains natural.
let fwRandSeed=0x513f82d7;
function fwRandom(){fwRandSeed=(Math.imul(1664525,fwRandSeed)+1013904223)>>>0;return fwRandSeed/4294967296;}
const fwSchedule=fwSites.map((_,k)=>{const n=28+(k%3),gaps=Array.from({length:n},()=>4.6+fwRandom()*3.9),total=gaps.reduce((a,b)=>a+b,0),shift=fwRandom()*fwCycle;let t=0;return gaps.map(g=>{let v=(t/total*fwCycle+shift)%fwCycle;t+=g;return v}).sort((a,b)=>a-b)});
const fwAges=new Float32Array(7);
function fireAgesAt(time){const t=((time%fwCycle)+fwCycle)%fwCycle;return fwSchedule.map(times=>{let i=times.length-1;while(i>=0&&times[i]>t)i--;return t-(i>=0?times[i]:times[times.length-1]-fwCycle)})}
function updateFireworks(){fwAges.fill(99);fwAges.set(fireAgesAt(clockWater.value));}
updateFireworks();
for(let k=0;k<fwSites.length;k++){
 const base=V(fwSites[k]);
 for(let i=0;i<92;i++){
  const a=i*2.399963+k*.67,y=1-2*(i+.5)/92,r=Math.sqrt(1-y*y),speed=(2.4+(i%9)*.135)*([1.03,.93,1.12,1.22,1.05,1.16,.94][k%7]);
  const vel=[Math.cos(a)*r*speed,y*speed,Math.sin(a)*r*speed*.88];
  const col=fwPalette[i%6===0?(k+2)%fwPalette.length:k%fwPalette.length];
  for(let trail=0;trail<3;trail++){fwPos.push(...base.toArray());fwDir.push(...vel);fwSiteId.push(k);fwCol.push(...col);fwTrail.push(trail*.065);}
 }
}
FW.setAttribute('position',new T.Float32BufferAttribute(fwPos,3));FW.setAttribute('velocity',new T.Float32BufferAttribute(fwDir,3));FW.setAttribute('fireSiteId',new T.Float32BufferAttribute(fwSiteId,1));FW.setAttribute('sparkColor',new T.Float32BufferAttribute(fwCol,3));FW.setAttribute('trail',new T.Float32BufferAttribute(fwTrail,1));
const fwMat=new T.ShaderMaterial({uniforms:{ages:{value:fwAges},px:glowDpr},vertexShader:`uniform float ages[7];uniform float px;attribute vec3 velocity,sparkColor;attribute float fireSiteId,trail;varying vec3 col;varying float a;void main(){float age=ages[int(fireSiteId+.5)]-trail;float t=clamp(age,0.,3.05);vec3 p=position+velocity*t*.90+vec3(0.,-.73*t*t,0.);a=(1.-smoothstep(1.55,3.05,age))*smoothstep(0.,.11,age)*(1.-trail*2.0);col=sparkColor;vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=clamp(370./max(1.,-q.z),1.8,7.0)*px;}`,fragmentShader:`varying vec3 col;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;float glow=exp(-3.8*r*r)*(1.-smoothstep(.72,1.,r));gl_FragColor=vec4(col,a*glow*.85);}`,blending:T.AdditiveBlending,transparent:true,depthWrite:false,depthTest:true});
const fireworks=new T.Points(FW,fwMat);fireworks.frustumCulled=false;S.add(fireworks);
// Translucent vapor rises from the center of each real open flue. Coherent wind, soft fading edges.
const smokeGeo=new T.BufferGeometry(),smokeP=[],smokeAttr=[];
let shSeed=20261225;function smokeRandom(){shSeed=(Math.imul(shSeed,1664525)+1013904223)|0;return (shSeed>>>0)/4294967296}
for(const site of data.smokeSites||[]){
 const origin=V(site),diam=site[3]||.24;
 for(let j=0;j<15;j++){smokeP.push(...origin.toArray());smokeAttr.push(j/15,smokeRandom(),diam,smokeRandom())}
}
smokeGeo.setAttribute('position',new T.Float32BufferAttribute(smokeP,3));smokeGeo.setAttribute('puff',new T.Float32BufferAttribute(smokeAttr,4));
const smokeMat=new T.ShaderMaterial({
 uniforms:{tm:clockWater,px:glowDpr,day:dayMix,h:{value:innerHeight}},
 vertexShader:`uniform float tm,px,day,h;attribute vec4 puff;varying float alpha,seed,vAge;void main(){
 float life=4.8+puff.w*1.25,age=fract(tm/life+puff.x+puff.y*.07),t=age*life;
 float rise=t*(.49+.08*puff.y);vec3 v=position;
 v.x+=.10*t+.043*t*t+.12*sin(t*1.9+puff.y*6.28)*age;
 v.z+=.03*t+.18*sin(t*.83+puff.w*6.28)*age;
 v.y+=rise;
 float size=mix(max(.09,puff.z*.70),1.52+puff.y*.30,pow(age,.72));
 alpha=.76*(.40+.60*smoothstep(0.,.13,age))*(1.-smoothstep(.62,1.,age))*(.86+.14*day);
 seed=puff.y;vAge=age;
 vec4 mv=modelViewMatrix*vec4(v,1.);gl_Position=projectionMatrix*mv;
 gl_PointSize=clamp(size*h*.5*projectionMatrix[1][1]/max(1.,-mv.z),1.2,100.)*px;
 }`,
 fragmentShader:`uniform float day;varying float alpha,seed,vAge;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);}
 void main(){vec2 p=gl_PointCoord*2.-1.;float n=.58*noise(p*2.2+seed*19.+vAge*1.6)+.42*noise(p*5.3-seed*13.);float d=length(p)+.34*(.5-n);float a=exp(-2.8*d*d)*(1.-smoothstep(.60,1.,d))*(.52+.48*n)*alpha;
 vec3 col=mix(vec3(.90,.91,.94),vec3(.985,.97,.94),day);gl_FragColor=vec4(col,a);}
 `,transparent:true,depthWrite:false,depthTest:true});
const smokeCloud=new T.Points(smokeGeo,smokeMat);smokeCloud.name='Chimney vapor';smokeCloud.frustumCulled=false;S.add(smokeCloud);
addEventListener('resize',()=>{smokeMat.uniforms.h.value=innerHeight;});
 // Small droplets follow the sculpted fountain trajectories, with a central animated jet.
const fountainGeo=new T.BufferGeometry(),fp=[],fa=[];
if(data.fountainSite){const origin=V(data.fountainSite);for(let j=0;j<16;j++)for(let k=0;k<9;k++){fp.push(...origin.toArray());fa.push(j*Math.PI*2/16,k/9,0)}
 for(let k=0;k<21;k++){fp.push(...origin.toArray());fa.push(0,k/21,1);}}
fountainGeo.setAttribute('position',new T.Float32BufferAttribute(fp,3));fountainGeo.setAttribute('jo',new T.Float32BufferAttribute(fa,3));
const fountainMat=new T.ShaderMaterial({uniforms:{tm:clockWater,px:glowDpr,day:dayMix},vertexShader:`uniform float tm,px,day;attribute vec3 jo;varying float a;void main(){float t=fract(tm*.65+jo.y);vec3 v=position;float r=1.53*(1.-.81*t);v.x+=r*cos(jo.x)*(1.-jo.z);v.z-=r*sin(jo.x)*(1.-jo.z);v.y+=4.*t*(1.-t)*mix(.62+.48*pow(sin(jo.x*3.),2.),1.55,jo.z);a=.83*smoothstep(0.,.10,t)*(1.-smoothstep(.84,1.,t));vec4 mv=modelViewMatrix*vec4(v,1.);gl_Position=projectionMatrix*mv;gl_PointSize=clamp(100./max(1.,-mv.z),1.6,4.5)*px;}`,fragmentShader:`uniform float day;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(mix(vec3(.62,.87,1.),vec3(.92,.99,1.),day),a*(1.-smoothstep(.32,1.,d)));}`,transparent:true,depthWrite:false,depthTest:true});
const fountainDrops=new T.Points(fountainGeo,fountainMat);fountainDrops.frustumCulled=false;S.add(fountainDrops);
let lampHalo=null;
$('daymode').onclick=()=>setDayMode(!dayMode);
function animate(d){
 clockWater.value+=d;updateFireworks();
 for(const [o,f] of actors){let x=(clockWater.value*8)%(f.length-1),i=Math.floor(x),a=f[i],b=f[i+1];o.position.fromArray(a).lerp(tmpV.fromArray(b),x-i);o.quaternion.fromArray(a,3).slerp(tmpQ.fromArray(b,3),x-i)}
}
$('freeze').onclick=()=>{still=!still;$('freeze').textContent=still?'开启动画':'暂停动画'};
const qualityBtn=$('quality');if(qualityBtn)qualityBtn.onclick=()=>{qualityMode=(qualityMode+1)%3;qualityDpr=qualityMode===2?Math.min(.82,nativeDpr):nativeDpr;R.setPixelRatio(qualityDpr);glowDpr.value=qualityDpr;R.setSize(innerWidth,innerHeight);qualityBtn.textContent=['画质：自动','画质：精细','画质：流畅'][qualityMode];dirty=true};
let perfFrames=0,perfMs=0,perfStart=0,perfHold=0,frameStats={fps:0,calls:0,triangles:0,dpr:qualityDpr};window.cmPerf=frameStats;
function adapt(now,dt){if(!perfStart)perfStart=now;perfMs+=dt;perfFrames++;if(now-perfStart<2000)return;
 let fps=perfFrames/Math.max(.01,(now-perfStart)/1000);Object.assign(frameStats,{fps:Math.round(fps*10)/10,calls:sceneStats.calls,triangles:sceneStats.triangles,dpr:qualityDpr});perfFrames=perfMs=0;perfStart=now;
 if(qualityMode!==0||now<perfHold||reading||paused||still)return;
 let target=qualityDpr;if(fps<32)target=Math.max(.82,qualityDpr*.88);else if(fps>56)target=Math.min(nativeDpr,qualityDpr+.08);
 if(Math.abs(target-qualityDpr)>.05){qualityDpr=target;R.setPixelRatio(target);glowDpr.value=target;R.setSize(innerWidth,innerHeight);dirty=true;perfHold=now+3600}
}
const surfaceCache=new Map();function surface(o){
 let terrain=(o.name+o.parent?.name).match(/雪谷地形|雪脊花岗岩/),m=o.material,c=m.name;
 if(['e9ad56','c08742'].includes(c)){m.metalness=.52;m.roughness=.26}
 if(!terrain&&!/^(e5edf6|e8eff8|bbd1e2|784835|392e34|a63e36|334360|976846|855339|f5e1c2|5a9da8|86bbba|91bbc6|a0b6cd)$/.test(c))return;
 if(c==='a0b6cd')m.color.setHex(0xc1d0e0);
 let type=terrain?'land':/^(e5edf6|e8eff8|bbd1e2|a0b6cd)/.test(c)?'snow':/^(5a9da8|86bbba|91bbc6)/.test(c)?'glass':c==='334360'?'tile':'wood';
 const cacheKey=c+'|'+type;if(surfaceCache.has(cacheKey)){o.material=surfaceCache.get(cacheKey);return}o.material=m=m.clone();surfaceCache.set(cacheKey,m);m.customProgramCacheKey=()=>type;
 m.onBeforeCompile=sh=>{sh.vertexShader='varying vec3 pp,nn;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npp=position;nn=normal;');
 sh.fragmentShader=`varying vec3 pp,nn;
 float hsh(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 float n2(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hsh(a),hsh(a+vec2(1,0)),b.x),mix(hsh(a+vec2(0,1)),hsh(a+vec2(1)),b.x),b.y);}
 `+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec2 pt=pp.xz;vec2 uv=vec2(pp.x+pp.z,pp.y+.13*(pp.z-pp.x));float grain=n2((pt+pp.y*.66)*67.);
 `+({land:`
 vec2 p=mix(pt,vec2(pt.x+.33*pt.y,pp.y*.93-.12*pt.y),.69);float n=n2(p*.61)*.56+.28*n2(p*1.93)+.16*n2(p*6.5);
 float slope=abs(normalize(nn).y);
 n+=.24*(n2(p*vec2(1.76,4.67)+n*2.9)-.5)+.065*(n2(p*16.)-.5);float cover=smoothstep(.36,.93,slope+.92*(n-.47));
 vec3 stone=mix(vec3(.041,.065,.11),vec3(.253,.31,.385),smoothstep(.34,.91,n+.23*n2(vec2(uv.x*1.6,uv.y*2.)+n*5.)));
 vec3 ice=mix(vec3(.55,.67,.83),vec3(.89,.94,1.),n);
 vec3 coat=mix(stone,ice,cover);
 float mask=smoothstep(29.4,31.7,pt.y+sin(pt.x*.51)+.67*cos(pt.x*.87))*(1.-smoothstep(2.2,4.6,pt.x))*smoothstep(-31.,-27.,pt.x)*smoothstep(-.2,.25,pp.y);
 vec3 sand=mix(vec3(.41,.23,.1),vec3(1.,.685,.296),smoothstep(.18,1.51,pp.y));
 diffuseColor.rgb=mix(coat,sand,mask)*(.92+.16*grain);`,
 snow:`diffuseColor.rgb*=.92+.105*grain+.057*n2(pt*4.);`,
 wood:`vec2 w=vec2(uv.x,pp.y);float vein=n2(w*vec2(1.5,38.)+n2(w*2.));float join=smoothstep(.008,.043,abs(fract(pp.y*3.1)-.5));diffuseColor.rgb*=(.78+.38*vein+.08*grain)*mix(1.,.68+.32*join,1.-smoothstep(.025,.135,fwidth(pp.y)));`,
 tile:`float row=floor(pp.y*4.);vec2 tile=fract(vec2(uv.x*2.+row*.5,pp.y*4.));diffuseColor.rgb*=.74+.36*smoothstep(0.,.11,min(tile.x,tile.y))+.1*grain;`,
 glass:`float fres=pow(1.-abs(dot(normalize(vViewPosition),normalize(vNormal))),3.);diffuseColor.rgb+=vec3(.28,.45,.69)*(.35+fres+.13*sin(uv.x*5.+uv.y*2.));`})[type])}
}
// Render the scene normally with antialiasing, then extract and blur only bright warm pixels
// at quarter resolution. Add that glow back onto the clear scene, preserving silhouette sharpness.
const bloomCam=new T.OrthographicCamera(-1,1,1,-1,0,2),bloomScene=new T.Scene(),bloomQuad=new T.Mesh(new T.PlaneGeometry(2,2),new T.MeshBasicMaterial());bloomCam.position.z=1;bloomScene.add(bloomQuad);
const fullTexel=new T.Vector2(1,1),blurDir=new T.Vector2(1,0);
const vertex=`varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const extractBloom=new T.ShaderMaterial({uniforms:{source:{value:null},texel:{value:fullTexel}},vertexShader:vertex,fragmentShader:`varying vec2 uv0;uniform sampler2D source;uniform vec2 texel;
vec3 lit(vec3 c){float warm=smoothstep(.09,.34,c.r-c.b)*smoothstep(.76,.98,c.r)*smoothstep(.43,.76,c.g);float neutral=smoothstep(.94,1.,min(min(c.r,c.g),c.b))*.17;return vec3(1.,.66,.31)*warm+vec3(.76,.83,1.)*neutral;}
void main(){vec3 a=lit(texture2D(source,uv0+texel*vec2(-1.4,-1.4)).rgb),b=lit(texture2D(source,uv0+texel*vec2(1.4,-1.4)).rgb),c=lit(texture2D(source,uv0+texel*vec2(-1.4,1.4)).rgb),d=lit(texture2D(source,uv0+texel*vec2(1.4,1.4)).rgb),e=lit(texture2D(source,uv0).rgb);vec3 avg=(a+b+c+d+e)*.2;vec3 peak=max(max(max(a,b),max(c,d)),e);gl_FragColor=vec4(mix(avg,peak,.52),1.);}`,depthTest:false,depthWrite:false});
const blurBloom=new T.ShaderMaterial({uniforms:{source:{value:null},dir:{value:blurDir}},vertexShader:vertex,fragmentShader:`varying vec2 uv0;uniform sampler2D source;uniform vec2 dir;void main(){vec3 c=texture2D(source,uv0).rgb*.227027;c+=(texture2D(source,uv0+dir*1.384615).rgb+texture2D(source,uv0-dir*1.384615).rgb)*.316216;c+=(texture2D(source,uv0+dir*3.230769).rgb+texture2D(source,uv0-dir*3.230769).rgb)*.070270;gl_FragColor=vec4(c,1.);}`,depthTest:false,depthWrite:false});
const blendBloom=new T.ShaderMaterial({uniforms:{source:{value:null},day:dayMix},vertexShader:vertex,fragmentShader:`varying vec2 uv0;uniform sampler2D source;uniform float day;void main(){vec3 c=texture2D(source,uv0).rgb;gl_FragColor=vec4(c*mix(.41,.12,day),1.);}`,transparent:true,blending:T.AdditiveBlending,depthTest:false,depthWrite:false});
let frameCopy=null,bloomA=null,bloomB=null,bloomW=0,bloomH=0,bloomFailed=false,sceneStats={calls:0,triangles:0},lastBloom=0,bloomPos=new T.Vector3(999,999,999),bloomQ=new T.Quaternion(),bloomFov=0;
function drawWithBloom(){
 R.setRenderTarget(null);R.autoClear=true;R.render(S,C);sceneStats={calls:R.info.render.calls,triangles:R.info.render.triangles};
 if(bloomFailed)return;
 let sz=R.getDrawingBufferSize(new T.Vector2()),w=sz.x,h=sz.y,now=performance.now();
 try{
  if(w!==bloomW||h!==bloomH){frameCopy?.dispose();bloomA?.dispose();bloomB?.dispose();bloomW=w;bloomH=h;frameCopy=new T.FramebufferTexture(w,h);frameCopy.minFilter=frameCopy.magFilter=T.LinearFilter;
   let bw=Math.max(1,Math.ceil(w/4)),bh=Math.max(1,Math.ceil(h/4));bloomA=new T.WebGLRenderTarget(bw,bh,{depthBuffer:false,stencilBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter});bloomB=bloomA.clone();fullTexel.set(1/w,1/h);lastBloom=0;}
  const moving=bloomPos.distanceToSquared(C.position)>.00001||1-Math.abs(bloomQ.dot(C.quaternion))>1e-8||Math.abs(C.fov-bloomFov)>.004;
  if(!lastBloom||moving||now-lastBloom>95){lastBloom=now;bloomPos.copy(C.position);bloomQ.copy(C.quaternion);bloomFov=C.fov;R.copyFramebufferToTexture(frameCopy);
  extractBloom.uniforms.source.value=frameCopy;bloomQuad.material=extractBloom;R.setRenderTarget(bloomA);R.render(bloomScene,bloomCam);
  bloomQuad.material=blurBloom;blurBloom.uniforms.source.value=bloomA.texture;blurDir.set(qualityDpr*1.35/bloomA.width,0);R.setRenderTarget(bloomB);R.render(bloomScene,bloomCam);
  blurBloom.uniforms.source.value=bloomB.texture;blurDir.set(0,qualityDpr*1.35/bloomB.height);R.setRenderTarget(bloomA);R.render(bloomScene,bloomCam);}
  R.setRenderTarget(null);R.autoClear=false;bloomQuad.material=blendBloom;blendBloom.uniforms.source.value=bloomA.texture;R.render(bloomScene,bloomCam);R.autoClear=true;
 }catch(e){bloomFailed=true;R.setRenderTarget(null);R.autoClear=true;R.render(S,C);console.warn('Bloom fallback',e);}
}
// Export the exact live scene at a higher pixel density without permanently increasing render cost.
window.cmCaptureScene=()=>{
 if(!window.ready||window.cmLight)return null;
 const w=innerWidth,h=innerHeight,oldDpr=qualityDpr,target=smallDevice?1800:2560,exportDpr=Math.min(2.5,target/Math.max(w,h));
 const cv=document.createElement('canvas');
 try{qualityDpr=Math.max(.6,exportDpr);R.setPixelRatio(qualityDpr);glowDpr.value=qualityDpr;R.setSize(w,h,false);lastBloom=0;drawWithBloom();cv.width=R.domElement.width;cv.height=R.domElement.height;cv.getContext('2d').drawImage(R.domElement,0,0);return cv}
 finally{qualityDpr=oldDpr;R.setPixelRatio(oldDpr);glowDpr.value=oldDpr;R.setSize(w,h,false);lastBloom=0;dirty=true}
};
function frame(now){
 if(window.cmLight){R.dispose();R.forceContextLoss();return;}
 let dt=Math.max(0,Math.min(.16,(now-last)/1000));last=now;if(!document.hidden&&!paused&&!still&&!reading){animate(dt);dirty=true}
 if(!document.hidden)update(dt);ctrl.enabled=!reading&&(!guided||stage==='wait');
 if(motion){let m=motion,t=m.ms?Math.min(1,Math.max(0,(now-m.start)/m.ms)):1,k=t*t*(3-2*t);C.position.lerpVectors(m.a,m.b,k);C.position.y+=Math.sin(t*Math.PI)*Math.min(10,m.a.distanceTo(m.b)*.22);ctrl.target.lerpVectors(m.x,m.y,k);C.fov=m.f0+(m.f-m.f0)*k;if(t===1)motion=null;dirty=true}
 let fog=dayMode?(travel?.007:.0016):(travel?.018:.0041);if(!paused&&Math.abs(S.fog.density-fog)>.00008){S.fog.density+=(fog-S.fog.density)*(1-Math.exp(-dt*4));dirty=true}if(dirty&&!document.hidden){C.updateProjectionMatrix();ctrl.update();refreshLights();drawWithBloom();floatGift();adapt(now,dt);dirty=false}requestAnimationFrame(frame)}
function decodeModel(){const n=$('modelbin');let s=n.textContent.trim(),b;if(typeof Uint8Array.fromBase64==='function'){b=Uint8Array.fromBase64(s)}else {const end=s.endsWith('==')?2:s.endsWith('=')?1:0;b=new Uint8Array(s.length*3/4-end);let k=0;for(let i=0;i<s.length;i+=1048576){const c=atob(s.slice(i,i+1048576));for(let j=0;j<c.length;j++)b[k++]=c.charCodeAt(j)}}n.remove();const raw=b[0]===31&&b[1]===139?gunzipSync(b):b;return raw.byteOffset===0&&raw.byteLength===raw.buffer.byteLength?raw.buffer:raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength)}
const waterMaterial=new T.ShaderMaterial({
 uniforms:{sec:clockWater,day:dayMix},
 vertexShader:`varying vec3 wp;uniform float sec;
 void main(){vec3 p=(modelMatrix*vec4(position,1.)).xyz;float rim=1.-smoothstep(51.8,54.,length(p.xz));float a=dot(p.xz,vec2(.58,1.75))-sec*1.3,b=dot(p.xz,vec2(-1.24,2.1))+sec*.87;
 p.y+=rim*(.037*sin(a)+.024*sin(b)+.014*sin(p.x*4.1+p.z*3.3-sec*1.4));
 wp=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
 fragmentShader:`varying vec3 wp;uniform float sec,day;
 float coast(float x){return -39.8+.0057*x*x+1.05*sin(x*.26)+1.3*cos(x*.13);}
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise2(vec2 p){vec2 i=floor(p),v=fract(p);v=v*v*(3.-2.*v);return mix(mix(hash(i),hash(i+vec2(1,0)),v.x),mix(hash(i+vec2(0,1)),hash(i+1.),v.x),v.y);}
 void main(){
 vec2 p=wp.xz;float t=sec,x=p.x,y=-p.y;
 float a=dot(p,vec2(.58,1.75))-t*1.3+.50*sin(.59*p.x+.29*p.y);
 float b=dot(p,vec2(-1.24,2.1))+t*.87+.55*sin(p.x*.26-p.y*.66);
 float c=dot(p,vec2(2.8,4.4))-t*2.14,d=dot(p,vec2(-5.8,2.6))+t*1.1;
 vec2 slope=.065*vec2(.58,1.75)*cos(a)+.035*vec2(-1.24,2.1)*cos(b)+.010*vec2(2.8,4.4)*cos(c)+.005*vec2(-5.8,2.6)*cos(d);
 vec3 N=normalize(vec3(-slope.x,1.,-slope.y)),V=normalize(cameraPosition-wp);
 float fres=.028+.972*pow(1.-max(0.,dot(N,V)),4.);
 vec3 reflected=reflect(-V,N);float sk=clamp(reflected.y*.8+.2,0.,1.);
 vec3 base=mix(vec3(.012,.055,.085),vec3(.035,.095,.15),noise2(p*.22));
 vec3 sky=mix(vec3(.20,.28,.39),vec3(.057,.105,.19),sk);
 vec3 col=mix(base,sky,fres);
 // All coastline and open-water views retain the same soft crest detail.
 float crest=pow(clamp(.50+.30*sin(a)+.15*sin(b)+.05*sin(c),0.,1.),2.4);
 col+=vec3(.065,.100,.135)*crest*(.76+.24*noise2(p*.8));float fine=pow(.5+.5*sin(p.x*6.2+p.y*11.8-t*2.+.70*sin(p.x*2.3-p.y*4.)),6.);col+=vec3(.051,.083,.124)*fine*(.3+.7*crest);
 float spec=pow(max(0.,dot(N,normalize(normalize(vec3(-.37,.79,.47))+V))),54.);
 col+=vec3(.42,.55,.73)*spec*.23;
 float wr=.35*sin(c)+.18*sin(d);float refl=0.;
 for(int i=0;i<6;i++){float dx=p.x-7.5-3.75*float(i)+wr;refl+=exp(-1.6*dx*dx-.14*abs(p.y-26.));}
 refl+=exp(-.95*pow(p.x-4.4+wr,2.)-.095*abs(p.y-25.));
 col+=vec3(.73,.36,.12)*refl*(.055+.36*pow(.5+.5*sin(b*2.4+c),3.));
 float dist=coast(x)-y;float broken=.52+.48*noise2(vec2(p.x*2.5,p.y*4.5));
 float foam=exp(-pow((dist-.56-.24*sin(t*.85+p.x*.63))/.23,2.))+.46*exp(-pow((dist-1.22-.21*sin(t*.72+p.x*.89))/.18,2.));
 foam*=smoothstep(-.13,.18,dist)*broken;
 col=mix(col,vec3(.51,.66,.76),clamp(foam*.37,0.,.52));col=mix(col,col*1.36+vec3(.035,.071,.10),day);gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`,side:T.DoubleSide});
const iceMaterial=new T.ShaderMaterial({uniforms:{day:dayMix},
 vertexShader:`varying vec3 wp;void main(){wp=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
 fragmentShader:`varying vec3 wp;uniform float day;
 float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float noise2(vec2 p){vec2 i=floor(p),v=fract(p);v=v*v*(3.-2.*v);return mix(mix(hs(i),hs(i+vec2(1,0)),v.x),mix(hs(i+vec2(0,1)),hs(i+1.),v.x),v.y);}
 float sm(float x){return smoothstep(0.,1.,x);}
 float creek(float x){return 5.+7.15*sm((21.-x)/23.)-4.1*sm((-x-5.)/31.)+.52*sin(.32*x)*sm((22.-x)/9.);}
 void main(){
 vec2 p=wp.xz;float a=noise2(p*.75),b=noise2(p*2.7),c=noise2(p*9.2);
 vec3 V=normalize(cameraPosition-wp);float fres=pow(1.-max(0.,V.y),2.6);
 float border=smoothstep(.64,1.13,abs(-p.y-creek(p.x))/(1.02+1.93*sm((p.x+25.)/51.)));
 float crystals=smoothstep(.47,.79,a*.67+b*.23+c*.10+border*.21);
 vec3 col=mix(vec3(.093,.19,.27),vec3(.28,.43,.54),a*.52+fres*.30);
 col=mix(col,vec3(.61,.74,.84),crystals*.72+border*.21);
 vec2 q=p*1.22+vec2(.18*noise2(p*3.),.13*noise2(p*4.));
 vec2 cell=floor(q),f=fract(q);float d1=10.,d2=10.;
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 k=vec2(float(i),float(j));vec2 k0=cell+k;vec2 offset=vec2(hs(k0),hs(k0+vec2(15.3,8.7)));float d=length(k+offset-f);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}
 float crack=(1.-smoothstep(.011,.031,d2-d1))*smoothstep(.28,.72,noise2(p*.43))*(1.-border*.7);
 col=mix(col,vec3(.70,.83,.91),crack*.42);col+=.035*(c-.5);col=mix(col,col*1.18+vec3(.085,.11,.14),day);
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`,side:T.DoubleSide});
decodeHostedModel().then(model=>{if(window.cmLight)return;new GLTFLoader().parse(model,'',g=>{if(window.cmLight)return;setup(g.scene);g.scene.traverse(o=>{if(o.isMesh){o.receiveShadow=true;o.castShadow=!o.live;o.material.side=T.DoubleSide;if(['86bbba','91bbc6'].includes(o.material.name)){o.castShadow=false;o.material.transparent=true;o.material.opacity=.216;o.material.depthWrite=false;o.material.roughness=.16;o.material.side=T.FrontSide}
 if(o.material.name==='1e526d'){o.material=waterMaterial;o.castShadow=false;}else if(o.material.name==='97b8d0'){o.material=iceMaterial;o.castShadow=false;}
 surface(o);
 if(o.material.name==='e9ad56'&&o.name.includes('星树'))o.material.emissiveIntensity=.92;
 if(o.material.name==="ffb958"){o.material.emissive.setHex(0xffb15c);o.material.emissiveIntensity=1.12}}});town=g.scene;S.add(g.scene);g.scene.traverse(o=>{if(o.isMesh&&o.material?.emissiveIntensity>0&&o.material.emissive?.getHex()!==0)emittingMaterials.set(o.material,o.material.emissiveIntensity)});
const anchors=[],sizes=[],glowGains=[];g.scene.updateMatrixWorld(true);
g.scene.traverse(o=>{
 if(!o.isMesh||o.live||o.material.name!=='ffb958')return;
 const g=o.geometry,pos=g.attributes.position,ix=g.index,n=pos.count;
 if(!n)return;
 const parents=new Int32Array(n);for(let i=0;i<n;i++)parents[i]=i;
 const find=i=>{while(parents[i]!==i){parents[i]=parents[parents[i]];i=parents[i]}return i};
 const join=(a,b)=>{a=find(a);b=find(b);if(a!==b)parents[b]=a};
 const welded=new Map();
 for(let i=0;i<n;i++){const k=[pos.getX(i),pos.getY(i),pos.getZ(i)].map(x=>Math.round(x*1000)).join(',');if(welded.has(k))join(i,welded.get(k));else welded.set(k,i)}
 if(ix){for(let i=0;i<ix.count;i+=3){let a=ix.getX(i);join(a,ix.getX(i+1));join(a,ix.getX(i+2))}}
 else{for(let i=0;i<n;i+=3){join(i,i+1);join(i,i+2)}}
 let components=new Map();for(let i=0;i<n;i++){let root=find(i),x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i);if(!components.has(root))components.set(root,[x,y,z,x,y,z]);else{let b=components.get(root);b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.min(b[2],z);b[3]=Math.max(b[3],x);b[4]=Math.max(b[4],y);b[5]=Math.max(b[5],z)}}
 for(const b of components.values()){
  let width=Math.max(b[3]-b[0],b[4]-b[1],b[5]-b[2]);if(width<.025||width>1.45)continue;
  let v=new T.Vector3((b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2).applyMatrix4(o.matrixWorld);
  anchors.push(v);sizes.push(Math.min(.65,.22+width*.42));glowGains.push(/星树/.test(o.name)?.38:1)
 }
});
// Snap authored illumination sites to an actual emitting piece of geometry nearby.
for (const site of lightSites) {let v=site.pos,best=null,d=30;for(let i=0;i<anchors.length;i++){const q=v.distanceToSquared(anchors[i]);if(q<d&&sizes[i]>.28){d=q;best=anchors[i]}}if(best)site.pos=best.clone()}
const glowPositions=anchors.flatMap(p=>p.toArray()),gg=new T.BufferGeometry();
gg.setAttribute('position',new T.Float32BufferAttribute(glowPositions,3));gg.setAttribute('glowSize',new T.Float32BufferAttribute(sizes,1));gg.setAttribute('glowGain',new T.Float32BufferAttribute(glowGains,1));
const gm=new T.ShaderMaterial({uniforms:{tm:clockWater,px:glowDpr},vertexShader:`uniform float tm,px;attribute float glowSize,glowGain;varying float sheen;void main(){vec4 q=modelViewMatrix*vec4(position,1.);float distance=max(1.,-q.z);sheen=(.91+.09*sin(tm*1.35+position.y*4.7+position.z*3.8))*(.83+.17*exp(-distance*.007))*glowGain;q.z+=.10+glowSize*.68;gl_Position=projectionMatrix*q;gl_PointSize=clamp(1550.*glowSize/distance,mix(7.,12.,glowGain),82.)*px;}`,
fragmentShader:`varying float sheen;void main(){float d=length(gl_PointCoord-.5)*2.;float a=exp(-5.1*d*d)*(1.-smoothstep(.69,1.,d));gl_FragColor=vec4(1.,.62,.30,.36*a*sheen);}`,
blending:T.AdditiveBlending,transparent:true,depthWrite:false,depthTest:true});lampHalo=new T.Points(gg,gm);lampHalo.name='真实发光体柔晕';S.add(lampHalo);window.cmGlowCount=anchors.length;setDayMode(false);
go(-1,true);$('load').remove();frame(performance.now());window.cam=go;window.cmInspect=()=>({idx,stage,elapsed,gift:part.NoelGift.position.toArray(),giftColor:giftMaterials[0]?.m.color.getHexString(),santa:part.NoelSanta.position.toArray(),heading:part.NoelSanta.rotation.y,perf:{...frameStats},glows:window.cmGlowCount,bloom:!bloomFailed,day:dayMode,lightSignature:warmLights.map(l=>[...l.position.toArray(),l.intensity]),modelScene:town});window.cmSetDay=setDayMode;window.cmTeamView=(angle=0)=>{go(0,true,true);still=true;team(dist[cams[0].index]);motion=null;const sl=part.NoelSled,center=sl.position.clone().add(new T.Vector3(1.3,1.04,0).applyQuaternion(sl.quaternion));C.position.copy(center).add(new T.Vector3(6.0*Math.sin(angle),2.6,6.0*Math.cos(angle)).applyQuaternion(sl.quaternion));ctrl.target.copy(center);C.fov=39;C.updateProjectionMatrix();ctrl.update();dirty=true};window.cmV12Details=()=>({chimneys:smokeGeo.attributes.position.count/15,smokePoints:smokeGeo.attributes.position.count,waterPoints:fountainGeo.attributes.position.count,traces:harness.length,windTurbines:actors.filter(([o])=>o.name.startsWith('翠云风轮')).map(([o])=>({name:o.name,rotation:o.quaternion.toArray()})),fireworkSites:fwSites,fireworkVisible:fireworks.visible,tracePoints:tracePoints.map(p=>p.map(v=>v.toArray()))});window.cmTraceAudit=()=>{let min=99,hits=[],pairs=0;const ray=new T.Raycaster();for(let u=0;u<dist.at(-1);u+=1.7){team(u,1);S.updateMatrixWorld(true);for(let k=0;k<4;k++){let pts=tracePoints[k],deer=[part.NoelDeer0,part.NoelDeer1];for(let j=1;j<pts.length-2;j++){let d=pts[j].clone().sub(pts[j-1]);ray.set(pts[j-1],d.clone().normalize());ray.far=d.length();for(let ii=0;ii<2;ii++)if(ray.intersectObject(deer[ii],true).length)hits.push([u,k,j,ii]);if(j>2&&ray.intersectObject(part.NoelSled,true).length)hits.push([u,k,j,'sled']);}for(let l=k+1;l<4;l++)for(let j=2;j<pts.length-2;j++){let q=tracePoints[l][j];const d=pts[j].distanceTo(q);min=Math.min(d,min)}pairs++;}}return{hits,minSeparation:min,samples:pairs}};window.cmFirePhase=t=>{clockWater.value=t;updateFireworks();dirty=true};window.cmFireSchedule=t=>({ages:fireAgesAt(t),active:fireAgesAt(t).map((a,i)=>a>.22&&a<2.3?i:-1).filter(i=>i>=0),sites:fwSites});window.ready=true;cmIntroReady();$('startJourney').onclick=()=>{$('intro').hidden=true;$('play').click()};$('startFree').onclick=()=>{$('intro').hidden=true;$('toast').textContent='点击建筑，或从下方选择一站'};$('liteLink').onclick=e=>{e.preventDefault();window.cmStartLight()}},e=>{console.warn('3D unavailable',e);window.cmStartLight()})}).catch(e=>{if(window.cmLight)return;console.warn('3D download unavailable',e);window.cmStartLight()});



