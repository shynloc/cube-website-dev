// The camera moves between viewports. Each viewport has its own full-length article.
function canReadFurther(panel,direction){
  return direction>0 ? panel.scrollHeight-panel.clientHeight-panel.scrollTop>1 : panel.scrollTop>1;
}
function nextReadingRoute(direction){
  const current=panels.get(active.id).hasAttribute('data-standalone-reading')?'#events/space':'#'+active.id;
  return wheelOrder[wheelOrder.findIndex(route=>route.hash===current)+direction];
}
function openReadingRoute(route,direction,from=null){
  const sameFace=route.face===active;
  pushSiteHistory(route.hash);
  navigate(route.face,false,from);
  if(sameFace)reflect();
  const panel=panels.get(active.id);
  panel.scrollTop=direction<0?panel.scrollHeight:0;
}
function turnPage(direction){
  const next=nextReadingRoute(direction);
  if(next)openReadingRoute(next,direction);
}
const wheelBurst={lastAt:-Infinity,direction:0,pixels:0,reading:false,turned:false};
window.addEventListener('wheel',event=>{
  if(reader.open || document.getElementById('arrival') || event.defaultPrevented ||
     event.ctrlKey || event.metaKey || event.altKey || event.shiftKey ||
     event.target.closest?.('.site-footer,.image-preview,input,select,textarea,[contenteditable="true"]'))return;
  const mode=event.deltaMode,dy=event.deltaY;
  if(!dy || Math.abs(event.deltaX)>=Math.abs(dy))return;
  const now=performance.now(),direction=Math.sign(dy);
  if(now-wheelBurst.lastAt>180 || direction!==wheelBurst.direction){
    Object.assign(wheelBurst,{direction,pixels:0,reading:false,turned:false});
  }
  wheelBurst.lastAt=now;
  if(now<readerQuietUntil || wheelBurst.turned){event.preventDefault();return;}
  const panel=panels.get(active.id);
  const distance=dy*(mode===1?20:mode===2?panel.clientHeight:1);
  if(canReadFurther(panel,direction)){
    wheelBurst.reading=true;
    if(!panel.contains(event.target)){
      event.preventDefault();
      panel.scrollBy(0,distance);
    }
    return;
  }
  event.preventDefault();
  // A trackpad's tail may continue long after the last line comes into view.
  // Require a new gesture at the edge before starting the camera.
  if(wheelBurst.reading)return;
  wheelBurst.pixels+=distance;
  if(Math.abs(wheelBurst.pixels)<10)return;
  wheelBurst.turned=true;
  turnPage(direction);
},{passive:false});

document.addEventListener('keydown',event=>{
  if(reader.open || document.getElementById('arrival') || event.defaultPrevented ||
     event.altKey || event.metaKey || event.ctrlKey ||
     event.target.closest('.bottom-dock,.cube-input,.image-preview,input,textarea,select,[contenteditable="true"]'))return;
  const key=event.key;
  if(event.shiftKey && key!==' ')return;
  if(key===' ' && event.target.closest('button,a,summary'))return;
  const panel=panels.get(active.id);
  if(key==='Home' || key==='End'){
    event.preventDefault();panel.scrollTop=key==='Home'?0:panel.scrollHeight;return;
  }
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','PageUp','PageDown',' '].includes(key))return;
  const direction=key==='ArrowUp'||key==='ArrowLeft'||key==='PageUp'||event.shiftKey?-1:1;
  event.preventDefault();
  if(canReadFurther(panel,direction)){
    panel.scrollBy(0,direction*(key.startsWith('Arrow')?56:Math.max(56,panel.clientHeight-64)));
  }else if(!event.repeat)turnPage(direction);
});

let edgeTouch=null;
stage.addEventListener('touchstart',event=>{
  edgeTouch=null;
  if(event.touches.length!==1 || event.target.closest('.cube-input,input,select,textarea,label'))return;
  const panel=panels.get(active.id),touch=event.touches[0];
  edgeTouch={id:active.id,x:touch.clientX,y:touch.clientY,
    top:!canReadFurther(panel,-1),bottom:!canReadFurther(panel,1)};
},{passive:true});
stage.addEventListener('touchend',event=>{
  const start=edgeTouch;edgeTouch=null;
  if(!start || start.id!==active.id || event.touches.length || !event.changedTouches.length)return;
  const touch=event.changedTouches[0],dy=touch.clientY-start.y,dx=touch.clientX-start.x;
  if(Math.abs(dy)<56 || Math.abs(dy)<1.5*Math.abs(dx))return;
  const direction=dy<0?1:-1;
  if((direction>0?start.bottom:start.top) && !canReadFurther(panels.get(active.id),direction)){
    cleanupClick=performance.now()+350;turnPage(direction);
  }
},{passive:true});
stage.addEventListener('touchcancel',()=>{edgeTouch=null;},{passive:true});

// Horizontal touch or pen drags preview the next page in the reading tour.
// The camera follows the actual grid coordinates, including across a diagonal.
stage.addEventListener('pointerdown',e=>{
  if(e.pointerType==='mouse' || !e.isPrimary || gesture ||
     e.target.closest('.cube-input,.event-viewport,input,select,textarea,label,button,summary'))return;
  const panel=panels.get(active.id);
  gesture={id:e.pointerId,x:e.clientX,y:e.clientY,from:active,dragging:false,
    atTop:!canReadFurther(panel,-1),atBottom:!canReadFurther(panel,1)};
});
stage.addEventListener('pointermove',e=>{
  const g=gesture;
  if(!g || e.pointerId!==g.id)return;
  const dx=e.clientX-g.x,dy=e.clientY-g.y;
  if(!g.dragging){
    if(Math.max(Math.abs(dx),Math.abs(dy))<10)return;
    if(Math.abs(dx)<Math.abs(dy)*1.5 || animation){gesture=null;return;}
    g.direction=dx<0?1:-1;
    g.target=nextReadingRoute(g.direction);
    if(!g.target || !(g.direction>0?g.atBottom:g.atTop)){gesture=null;return;}
    g.dragging=true;stage.setPointerCapture(e.pointerId);
  }
  const t=Math.min(.84,Math.max(0,-dx*g.direction/stage.clientWidth));
  camera.style.transform=transform({x:mix(g.from.x,g.target.face.x,t),y:mix(g.from.y,g.target.face.y,t)});
});
function finishSwipe(e,cancel){
  const g=gesture;
  if(!g || g.id!==e.pointerId)return;
  gesture=null;
  if(!g.dragging)return;
  cleanupClick=performance.now()+350;
  const commit=!cancel && (g.x-e.clientX)*g.direction>=Math.min(64,stage.clientWidth*.18);
  const from=freeze();
  if(commit)openReadingRoute(g.target,g.direction,from);
  else navigate(g.from,false,from);
}
stage.addEventListener('pointerup',e=>finishSwipe(e,false));
stage.addEventListener('pointercancel',e=>finishSwipe(e,true));
stage.addEventListener('lostpointercapture',e=>{
  // Touch targets release their implicit capture when the stage takes over.
  if(e.target===stage)finishSwipe(e,true);
});
