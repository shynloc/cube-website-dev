async function mountHomeCube() {
  const bench = document.querySelector('.cube-bench');
  const input = bench.querySelector('.cube-input');
  const canvas = input.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const topics = [...document.querySelectorAll('.home-copy .topic-picks button')];
  const tau = Math.PI * 2;
  const startPitch = -Math.atan(1 / Math.sqrt(2)), startYaw = -Math.PI / 4;
  const neutral = [startPitch, startYaw];
  const angles = [neutral, [-.33, -1.15], [-.92, -.44]];
  const notes = [document.querySelector('.home-copy .topic-note').textContent, '一起做视频、写文章，交流账号运营和商单经验，让更多人看见你的作品。', '从企业 AI 落地到项目报价与交付，和有实战经验的人一起梳理客户需求。'];
  const logo = new Image();
  logo.src = document.querySelector('#brand-icon').href;
  await logo.decode().catch(() => {});
  const textureSize = 384;
  function layer(size = 1) {
    const c = document.createElement('canvas');
    c.width = c.height = size;
    return c;
  }
  const inkLayer = layer(), glassLayer = layer();
  // The first three textures are unprojected directly from the supplied logo.
  const sides = [
    {o:[-1,-1,1], u:[2,0,0], v:[0,2,0], n:[0,0,1], label:'立', art:[191,442,732,754,191,1067]},
    {o:[1,-1,1], u:[0,0,-2], v:[0,2,0], n:[1,0,0], label:'方', art:[740,754,1281,442,740,1379]},
    {o:[-1,-1,-1], u:[2,0,0], v:[0,0,2], n:[0,-1,0], label:'AI³', art:[736,123,1280,437,192,437]},
    {o:[-1,-1,-1], u:[0,0,2], v:[0,2,0], n:[-1,0,0], label:'AI³', repeat:2},
    {o:[1,-1,-1], u:[-2,0,0], v:[0,2,0], n:[0,0,-1], label:'立', repeat:0},
    {o:[-1,1,1], u:[2,0,0], v:[0,0,-2], n:[0,1,0], label:'方', repeat:1}
  ];
  for (const side of sides) {
    if(side.repeat!==undefined){side.etch=sides[side.repeat].etch;continue;}
    const s = textureSize, image = layer(s), p = image.getContext('2d');
    p.fillStyle = '#111'; p.fillRect(0, 0, s, s);
    if (side.art && logo.naturalWidth) {
      const [ox,oy,ex,ey,fx,fy] = side.art, ax=ex-ox, ay=ey-oy, bx=fx-ox, by=fy-oy;
      const det = ax*by-ay*bx;
      p.setTransform(s*by/det,-s*ay/det,-s*bx/det,s*ax/det,s*(bx*oy-by*ox)/det,s*(ay*ox-ax*oy)/det);
      p.drawImage(logo,0,0);
      p.resetTransform();
    } else {
      p.fillStyle = '#faf9f6'; p.textBaseline='middle'; p.textAlign='center';
      p.font = '800 300px "Microsoft YaHei", sans-serif';
      p.fillText(side.label,s/2,s/2,s*.87);
    }
    const etching = layer(s), ep = etching.getContext('2d');
    const pixels = p.getImageData(0,0,s,s), data = pixels.data;
    for (let i=0;i<data.length;i+=4) {
      data[i+3] = Math.min(255, Math.max(0, (data[i]-28)*1.23));
      data[i]=data[i+1]=data[i+2]=255;
    }
    ep.putImageData(pixels,0,0);
    side.etch = etching;
  }
  // A fixed grain tile keeps the frosted shell steady while light moves behind it.
  const grain = layer(96), gc = grain.getContext('2d'), noise=gc.createImageData(96,96);
  let seed=17;
  for (let i=0;i<noise.data.length;i+=4) {
    seed = (Math.imul(seed,1664525)+1013904223)>>>0;
    const c=(seed&0x10000)?255:23;
    noise.data[i]=noise.data[i+1]=noise.data[i+2]=c;
    noise.data[i+3]=(seed>>>26)*.58;
  }
  gc.putImageData(noise,0,0);
  const frost = ctx.createPattern(grain,'repeat');
  const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const at = (f,u,v) => f.o.map((x,i)=>x+u*f.u[i]+v*f.v[i]);
  const radius=.18, core=1-radius;
  const corners=[],edges=[];
  for(const x of [-core,core])for(const y of [-core,core])for(const z of [-core,core])corners.push([x,y,z]);
  for(let axis=0;axis<3;axis++)for(const s of [-1,1])for(const t of [-1,1]){
    const j=(axis+1)%3,k=(axis+2)%3,base=[0,0,0];
    base[j]=core*s;base[k]=core*t;
    edges.push({axis,j,k,s,t,base});
  }
  function lightLevel([x,y,z]){
    const diffuse=Math.max(0,-.49*x-.72*y+.48*z);
    const softbox=Math.exp(-((x+.55)**2/.19+(y+.67)**2/.12));
    const rim=(1-Math.max(0,z))**2;
    return Math.min(1,.11+.24*diffuse+.48*softbox+.12*rim);
  }
  function colorAt(n,pearl){
    const l=lightLevel(n);
    return pearl?[143+112*l,183+72*l,211+44*l]:[9+101*l,10+102*l,12+103*l];
  }
  const color=(n,pearl)=>'rgb('+colorAt(n,pearl).map(Math.round).join(',')+')';
  function sphereSprite(pearl){
    const size=128,bitmap=layer(size),c=bitmap.getContext('2d'),im=c.createImageData(size,size);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const nx=(x+.5)*2/size-1,ny=(y+.5)*2/size-1,r2=nx*nx+ny*ny;
      if(r2>=1)continue;
      const i=(y*size+x)*4;
      im.data.set(colorAt([nx,ny,Math.sqrt(1-r2)],pearl),i);
      im.data[i+3]=Math.min(255,(1-Math.sqrt(r2))*size*128);
    }
    c.putImageData(im,0,0);return bitmap;
  }
  const spheres=[sphereSprite(false),sphereSprite(true)],shell=layer();
  let silhouette,projectedCorners=[],curves=[],cachedPose='',inkValid=false,shellValid=false;
  let pitch=startPitch, yaw=startYaw, width=1, height=1, unit=1, dpr=1;
  let cp=1,sp=0,cy=1,sy=0, visible=[],back=[];
  let lit=false, wave=null, aim=null, drag=null, previousTap=null, vx=0,vy=0, raf=0, lastTime=0;
  let paused=document.hidden || active.id!=='home';
  const spin = ([x,y,z]) => {
    const xx=cy*x+sy*z, zz=-sy*x+cy*z;
    return [xx,cp*y-sp*zz,sp*y+cp*zz];
  };
  function project(pos) {
    const [x,y,z]=spin(pos);
    return [width*.5+x*unit,height*.48+y*unit,z];
  }
  function updateGeometry() {
    const pose=[width,height,dpr,pitch,yaw].join('/');
    if(pose===cachedPose)return;
    cachedPose=pose;inkValid=shellValid=false;
    cp=Math.cos(pitch);sp=Math.sin(pitch);cy=Math.cos(yaw);sy=Math.sin(yaw);
    visible=[];back=[];
    for (const face of sides) {
      const q=[project(face.o),project(at(face,1,0)),project(at(face,1,1)),project(at(face,0,1))];
      const [o,a,,b]=q, ax=a[0]-o[0], ay=a[1]-o[1], bx=b[0]-o[0], by=b[1]-o[1];
      const nz=spin(face.n)[2];
      if(Math.abs(nz)<.00001)continue;
      (nz>0?visible:back).push({face,q,ax,ay,bx,by,nz});
    }
    projectedCorners=corners.map(project).sort((a,b)=>a[2]-b[2]);
    silhouette=outline(projectedCorners,radius*unit);
    curves=edges.map(bevel).filter(Boolean);
  }
  // Project the inner cube, then offset its convex outline by the radius of a sphere.
  // This gives a continuous round silhouette even when a face is viewed edge-on.
  function outline(points,r){
    const ordered=points.slice().sort((a,b)=>a[0]-b[0] || a[1]-b[1]);
    function chain(list){
      const out=[];
      for(const q of list){
        while(out.length>=2){
          const a=out[out.length-2],b=out[out.length-1];
          if((b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])>.000001)break;
          out.pop();
        }
        out.push(q);
      }
      return out.slice(0,-1);
    }
    const hull=chain(ordered).concat(chain([...ordered].reverse())),p=new Path2D();
    const normalAngle=(a,b)=>Math.atan2(a[0]-b[0],b[1]-a[1]);
    hull.forEach((v,i)=>{
      const a=normalAngle(hull[(i+hull.length-1)%hull.length],v),b=normalAngle(v,hull[(i+1)%hull.length]);
      p.arc(v[0],v[1],r,a,b);
    });
    p.closePath();return p;
  }
  // Each edge is a quarter cylinder. Its lighting varies across the arc and
  // stays constant along its length, so a single gradient shades the whole strip.
  function bevel({axis,j,k,s,t,base}){
    function normal(a){const n=[0,0,0];n[j]=s*Math.cos(a);n[k]=t*Math.sin(a);return n;}
    const end=Math.PI/2,z0=spin(normal(0))[2],z1=spin(normal(end))[2];
    if(Math.max(z0,z1)<.000001)return null;
    const cut=Math.atan(-z0/z1),lo=z0<0?cut:0,hi=z1<0?cut:end;
    const first=[],last=[],normals=[];
    for(let i=0;i<=12;i++){
      const n=normal(lo+(hi-lo)*i/12);
      const point=base.map((x,k)=>x+radius*n[k]);
      point[axis]=-core;first.push(project(point));point[axis]=core;last.push(project(point));
      normals.push(spin(n));
    }
    const p=first[0],a=last[0],length=Math.hypot(a[0]-p[0],a[1]-p[1]);
    if(length<.001)return null;
    const x=(p[1]-a[1])/length,y=(a[0]-p[0])/length;
    const offsets=first.map(q=>(q[0]-p[0])*x+(q[1]-p[1])*y);
    const span=offsets.at(-1);
    if(Math.abs(span)<.001)return null;
    return {polygon:first.concat(last.reverse()),line:[p[0],p[1],p[0]+x*span,p[1]+y*span],
      stops:offsets.map((d,i)=>[Math.max(0,Math.min(1,d/span)),normals[i]])};
  }
  function path(c,q) {
    c.beginPath(); c.moveTo(q[0][0],q[0][1]);
    for(let i=1;i<q.length;i++)c.lineTo(q[i][0],q[i][1]);
    c.closePath();
  }
  function surface(c,f) { c.transform(f.ax,f.ay,f.bx,f.by,f.q[0][0],f.q[0][1]); }
  function reset(c) {
    c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,width,height); c.lineJoin='round';
  }
  function lettering(c,f,opacity){
    c.save();surface(c,f);c.globalAlpha=opacity;c.beginPath();
    c.rect(radius/2,radius/2,core,core);c.clip();
    c.drawImage(f.face.etch,4,4,textureSize-8,textureSize-8,radius/2,radius/2,core,core);c.restore();
  }
  function renderShell(pearl){
    if(pearl?shellValid:inkValid)return;
    const c=(pearl?shell:inkLayer).getContext('2d');reset(c);
    c.save();c.clip(silhouette);c.fillStyle=pearl?'#c9e7f3':'#24262a';c.fill(silhouette);
    const r=radius*unit,sprite=spheres[Number(pearl)];
    for(const [x,y] of projectedCorners)c.drawImage(sprite,x-r,y-r,2*r,2*r);
    for(const strip of curves){
      const g=c.createLinearGradient(...strip.line);
      for(const [offset,n] of strip.stops)g.addColorStop(offset,color(n,pearl));
      path(c,strip.polygon);c.fillStyle=g;c.fill();
    }
    for(const f of visible){
      c.save();surface(c,f);c.fillStyle=color(spin(f.face.n),pearl);
      c.fillRect(radius/2-.001,radius/2-.001,core+.002,core+.002);c.restore();
      if(!pearl)lettering(c,f,.96);
    }
    c.restore();
    if(pearl)shellValid=true;else inkValid=true;
  }
  function bloom(c,p,r,rgb,strength) {
    const g=c.createRadialGradient(p[0],p[1],0,p[0],p[1],r);
    const rgba=a=>'rgba('+rgb+','+a+')';
    g.addColorStop(0,rgba(strength));g.addColorStop(.44,rgba(strength*.51));g.addColorStop(1,rgba(0));
    c.fillStyle=g;c.fillRect(p[0]-r,p[1]-r,r*2,r*2);
  }
  const emitters=[
    [34,218,255],[65,255,181],[255,184,55],[255,82,171],[151,98,255]
  ];
  function glass(time) {
    const c=glassLayer.getContext('2d');reset(c);
    const t=time*.00055;
    c.save();c.clip(silhouette);
    const cx=width*.5,cy=height*.48;
    const g=c.createLinearGradient(cx-unit,cy-unit,cx+unit,cy+1.2*unit);
    g.addColorStop(0,'#f6ffff');g.addColorStop(.30,'#caf5ff');
    g.addColorStop(.67,'#e8deff');g.addColorStop(1,'#fff1d7');
    c.fillStyle=g;c.fill(silhouette);
    // Lightly etched back panels remain visible through the frosted shell.
    for(const f of back) {
      c.save();surface(c,f);c.strokeStyle='rgba(255,255,255,.25)';c.lineWidth=.008;
      c.strokeRect(radius/2,radius/2,core,core);c.restore();
    }
    // Three-dimensional orbits project differently at every viewing angle.
    function lightPosition(j,a) {
      const phase=j*tau/5, w=a*1.35+phase+t*.35;
      return [Math.cos(a+phase+t*.42)*(.47+.17*Math.cos(w)),
        Math.sin(a*1.25+phase+t*.75)*.46 + .16*Math.sin(w+t),
        Math.sin(a+phase+t*.42)*(.54+.15*Math.sin(w-t))];
    }
    for(let j=0;j<5;j++) {
      const drift=lightPosition(j,.6+t*.19);
      const phi=j*tau/5+t*.17;
      const source=project([drift[0]*.45+.67*Math.cos(phi),drift[1]*.55+.45*Math.sin(phi),drift[2]*.72]);
      bloom(c,source,unit*(1.04+.08*Math.sin(t+j)),emitters[j],.85);
    }
    c.save();c.globalCompositeOperation='screen';
    for(let j=0;j<emitters.length;j++) {
      const spark=project(lightPosition(j,Math.sin(t*.7+j)*1.45));
      bloom(c,spark,unit*.38,emitters[j],.64);
      bloom(c,spark,unit*.19,[255,253,243],.94);
    }
    const heart=project([.28*Math.cos(t*.7),.25*Math.sin(t*.83),.34*Math.sin(t*.55)]);
    bloom(c,heart,unit*1.06,[255,250,226],.48+.07*Math.sin(t*1.2));c.restore();
    renderShell(true);c.globalAlpha=.18;c.drawImage(shell,0,0,width,height);
    c.globalAlpha=.23;c.fillStyle=frost;c.fillRect(0,0,width,height);c.globalAlpha=1;
    c.save();c.shadowColor='rgba(61,99,147,.52)';c.shadowOffsetY=unit*dpr*.009;c.shadowBlur=unit*dpr*.012;
    for(const f of visible)lettering(c,f,.57+.13*f.nz);
    c.restore();
    const rim=c.createLinearGradient(cx-unit,cy-unit,cx+unit,cy+unit);
    rim.addColorStop(0,'#fff');rim.addColorStop(.32,'#82eaff');rim.addColorStop(.6,'#fffaff');rim.addColorStop(.83,'#d1b4ef');rim.addColorStop(1,'#fff6dd');
    c.lineWidth=unit*.038;c.strokeStyle=rim;c.stroke(silhouette);
    c.lineWidth=unit*.012;c.strokeStyle='rgba(255,255,255,.9)';c.stroke(silhouette);
    c.restore();
  }
  function rippleRadius(progress) {return -.09+3.75*(progress*progress*(3-2*progress));}
  function waveFrame(p,layerToReveal) {
    const r=rippleRadius(p);
    ctx.save();ctx.clip(silhouette);
    for(const f of visible) {
      const delta=wave.point.map((x,i)=>x-f.face.o[i]);
      const u=dot(delta,f.face.u)/4,v=dot(delta,f.face.v)/4,dist=Math.abs(dot(delta,f.face.n));
      if(r+.14<dist)continue;
      if(r>dist) {
        ctx.save();path(ctx,f.q);ctx.clip();surface(ctx,f);
        ctx.beginPath();ctx.arc(u,v,Math.sqrt(r*r-dist*dist)*.5,0,tau);ctx.clip();
        ctx.setTransform(dpr,0,0,dpr,0,0);ctx.drawImage(layerToReveal,0,0,width,height);ctx.restore();
      }
      ctx.save();path(ctx,f.q);ctx.clip();surface(ctx,f);
      const count=32;
      for(let j=0;j<count;j++)for(let i=0;i<count;i++) {
        const x=(i+.5)/count,y=(j+.5)/count;
        const d=Math.hypot((x-u)*2,(y-v)*2,dist), offset=r-d;
        if(offset<-.13 || offset>.65)continue;
        const primary=Math.exp(-Math.pow((offset+.002)/.092,2));
        const echo=.75*Math.exp(-Math.pow((offset-.235)/.057,2))+.42*Math.exp(-Math.pow((offset-.46)/.058,2));
        const power=Math.min(1,primary+echo)*(1-Math.max(0,(p-.79)/.21));
        if(power<.055)continue;
        const hue=(180+offset*480+44*Math.sin(d*5+p*3))%360;
        ctx.fillStyle='hsla('+hue+',100%,'+(57+31*primary)+'%,'+power+')';
        ctx.beginPath();ctx.arc(x,y,(.12+.31*power)/count,0,tau);ctx.fill();
      }
      ctx.restore();
    }
    ctx.restore();
  }
  const phase=Math.random()*tau;
  const satellites=[...bench.querySelectorAll('.cube-satellite')].map((node,i)=>({
    node,phase:phase+i*Math.PI+(i?(Math.random()-.5)*.62:0),sway:Math.random()*tau
  }));
  const orbitDuration=16500+Math.random()*3600;
  function placeSatellites(){
    const rx=Math.min(width*.40,unit*2.48),ry=Math.min(height*.347,unit*1.52),side=unit*.81;
    for(const orb of satellites){
      const elapsed=orb.motion?.currentTime || 0;
      orb.motion?.cancel();orb.node.style.width=orb.node.style.height=side+'px';
      const poses=Array.from({length:73},(_,i)=>{
        const a=orb.phase+tau*i/72,depth=Math.sin(a);
        const x=rx*Math.cos(a),y=ry*depth+height*.057*Math.sin(2*a+orb.sway)-height*.042*Math.cos(a);
        const rock=15*Math.sin(2*a+orb.sway)+7*Math.sin(a);
        return {transform:'translate(-50%,-50%) translate('+x+'px,'+y+'px) rotate('+rock+'deg) scale('+(1+depth*.11)+')',zIndex:depth>0?2:0};
      });
      orb.motion=orb.node.animate(poses,{duration:orbitDuration,iterations:Infinity});
      orb.motion.currentTime=reduced.matches?0:elapsed;
      if(paused || reduced.matches)orb.motion.pause();
    }
  }
  function copyDie(from,to){
    const extent=3.55*unit,c=to.getContext('2d');
    c.clearRect(0,0,to.width,to.height);
    c.drawImage(from,(width*.5-extent/2)*dpr,(height*.48-extent/2)*dpr,extent*dpr,extent*dpr,0,0,to.width,to.height);
  }
  function draw(now) {
    updateGeometry();
    if(!lit || wave)renderShell(false);
    if(lit || wave)glass(reduced.matches?0:now);
    reset(ctx);
    if(wave && now-wave.start>=1390){wave=null;bench.removeAttribute('data-transition');}
    if(wave) {
      const p=Math.max(0,(now-wave.start)/1390);
      ctx.drawImage(lit?inkLayer:glassLayer,0,0,width,height);
      waveFrame(p,lit?glassLayer:inkLayer);
    } else ctx.drawImage(lit?glassLayer:inkLayer,0,0,width,height);
    for(const orb of satellites)copyDie(canvas,orb.node);
  }
  function request() { if(!raf && !paused)raf=requestAnimationFrame(frame); }
  function frame(now) {
    raf=0;
    if(paused)return;
    const dt=Math.min(45,now-(lastTime || now));lastTime=now;
    if(aim) {
      const p=reduced.matches?1:Math.min(1,(now-aim.start)/470), k=1-(1-p)**3;
      pitch=aim.pitch+aim.dp*k;yaw=aim.yaw+aim.dy*k;
      if(p===1)aim=null;
    } else if(!drag && (Math.abs(vx)+Math.abs(vy)>.000028)) {
      pitch+=vy*dt;yaw+=vx*dt;const damp=Math.exp(-dt/103);vx*=damp;vy*=damp;
    } else if(!drag)vx=vy=0;
    draw(now);
    if(aim || wave || vx || vy || (lit && !reduced.matches))request();
  }
  function resize() {
    width=Math.max(1,input.clientWidth);height=Math.max(1,input.clientHeight);
    dpr=Math.min(devicePixelRatio || 1,2);unit=Math.min(width*.204,height*.236);
    for(const c of [canvas,inkLayer,glassLayer,shell]) {
      c.width=Math.round(width*dpr);c.height=Math.round(height*dpr);
    }
    cachedPose='';updateGeometry();placeSatellites();request();
  }
  function coords(e) {
    const b=input.getBoundingClientRect();
    return [(e.clientX-b.left)*width/b.width,(e.clientY-b.top)*height/b.height];
  }
  function hit(e) {
    const [x,y]=coords(e);
    if(!ctx.isPointInPath(silhouette,x*dpr,y*dpr))return null;
    for(const f of visible) {
      const dx=x-f.q[0][0],dy=y-f.q[0][1],det=f.ax*f.by-f.ay*f.bx;
      const u=(dx*f.by-dy*f.bx)/det,v=(f.ax*dy-f.ay*dx)/det;
      if(u>=-.002 && u<=1.002 && v>=-.002 && v<=1.002)return at(f.face,u,v);
    }
    return null;
  }
  function toggle(point) {
    if(wave)return;
    lit=!lit;bench.dataset.material=lit?'glass':'ink';
    if(!reduced.matches){wave={point:point || at(visible[0].face,.5,.5),start:performance.now()};bench.dataset.transition='ripple';}
    request();
  }
  function orient(p,y) {
    const shortest=a=>Math.atan2(Math.sin(a),Math.cos(a));
    vx=vy=0;aim={pitch,yaw,dp:shortest(p-pitch),dy:shortest(y-yaw),start:performance.now()};request();
  }
  input.addEventListener('pointerdown',e=>{
    if(!e.isPrimary || e.button!==0 || drag)return;
    const point=hit(e);
    if(!point){previousTap=null;return;}
    e.stopPropagation();input.classList.add('pointer-focus');input.focus({preventScroll:true});input.setPointerCapture(e.pointerId);
    vx=vy=0;aim=null;drag={id:e.pointerId,x:e.clientX,y:e.clientY,time:performance.now(),lx:e.clientX,ly:e.clientY,moved:false};
  });
  input.addEventListener('pointermove',e=>{
    if(!drag){
      if(e.pointerType==='mouse')input.style.setProperty('--cube-cursor',hit(e)?'grab':'default');
      return;
    }
    if(e.pointerId!==drag.id)return;
    if(!drag.moved && Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<5)return;
    const now=performance.now(),dx=e.clientX-drag.lx,dy=e.clientY-drag.ly,dt=Math.max(10,now-(drag.prev || drag.time));
    drag.moved=true;previousTap=null;
    const gain=1.65/Math.max(64,unit);
    yaw+=dx*gain;pitch-=dy*gain;
    vx=Math.max(-.009,Math.min(.009,dx*gain/dt));vy=Math.max(-.009,Math.min(.009,-dy*gain/dt));
    drag.lx=e.clientX;drag.ly=e.clientY;drag.prev=now;request();
  });
  function endDrag(e,cancel) {
    if(!drag || e.pointerId!==drag.id)return;
    const held=drag;drag=null;
    if(input.hasPointerCapture(e.pointerId))input.releasePointerCapture(e.pointerId);
    const now=performance.now();
    if(cancel || reduced.matches || now-held.prev>90)vx=vy=0;
    if(cancel || held.moved || now-held.time>330){previousTap=null;request();return;}
    const pt=hit(e);
    if(!pt){previousTap=null;return;}
    tap(now,e.clientX,e.clientY,pt,e.pointerType);
  }
  function tap(now,x,y,point,source){
    if(previousTap && previousTap.source===source && now-previousTap.time<=400 &&
       Math.hypot(x-previousTap.x,y-previousTap.y)<=20){
      previousTap=null;
      toggle(point);
    }else{
      previousTap={time:now,x,y,source};
    }
  }
  input.addEventListener('pointerup',e=>endDrag(e,false));
  input.addEventListener('pointercancel',e=>endDrag(e,true));
  input.addEventListener('lostpointercapture',e=>endDrag(e,true));
  input.addEventListener('dblclick',e=>e.preventDefault());
  input.addEventListener('blur',()=>{previousTap=null;input.classList.remove('pointer-focus');});
  input.addEventListener('keydown',e=>{
    input.classList.remove('pointer-focus');
    if(e.altKey || e.ctrlKey || e.metaKey)return;
    if(e.key==='Enter' || e.key===' '){
      e.preventDefault();
      if(!e.repeat)tap(performance.now(),0,0,null,'keyboard');
      return;
    }
    const delta={ArrowLeft:[0,-.28],ArrowRight:[0,.28],ArrowUp:[.28,0],ArrowDown:[-.28,0]}[e.key];
    if(delta){e.preventDefault();e.stopPropagation();orient(pitch+delta[0],yaw+delta[1]);}
  });
  topics.forEach((button,i)=>button.addEventListener('click',()=>{
    topics.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
    document.querySelector('.home-copy .topic-note').textContent=notes[i];orient(...angles[i]);
  }));
  function visibility() {
    paused=document.hidden || active.id!=='home';
    for(const orb of satellites)if(orb.motion){
      if(paused || reduced.matches)orb.motion.pause();else orb.motion.play();
    }
    if(paused){previousTap=null;vx=vy=0;if(raf)cancelAnimationFrame(raf);raf=0;}
    else {lastTime=0;request();}
  }
  window.addEventListener('lifang-face',visibility);
  document.addEventListener('visibilitychange',visibility);
  reduced.addEventListener('change',()=>{if(reduced.matches){wave=null;bench.removeAttribute('data-transition');vx=vy=0;}visibility();});
  new ResizeObserver(resize).observe(input);
  resize();draw(performance.now());
  const arrival=document.querySelector('#arrival');
  if(arrival){copyDie(inkLayer,arrival.querySelector('.intro-round'));arrival.classList.add('round-ready');}
}
mountHomeCube().catch(error=>{
  console.error('立方体初始化失败',error);
  const field=document.querySelector('.cube-input');
  field.style.background='var(--brand-photo) center/contain no-repeat';
}).finally(()=>window.dispatchEvent(new Event('lifang-ready')));
