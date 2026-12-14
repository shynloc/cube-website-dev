// Keep the salon entries as the primary image collection and append the extra carousel photo.
{
  const eventsPage=panels.get('events');
  const gallery=eventsPage.querySelector('.event-photo');
  const viewport=gallery.querySelector('.event-viewport');
  const image=viewport.querySelector('img');
  const locationLabel=gallery.querySelector('.event-photo-location');
  const dateLabel=gallery.querySelector('time');
  const count=gallery.querySelector('.event-photo-count');
  const caption=gallery.querySelector('figcaption');
  const playback=gallery.querySelector('.event-photo-playback');
  const extra=gallery.querySelector('.event-extra-photo');
  const photos=[...eventsPage.querySelectorAll('.salon-pictures img')].map(photo=>({
    photo,...photo.closest('.salon-entry').dataset
  }));
  photos.push({photo:extra.content.querySelector('img'),...extra.dataset});
  const rotationInterval=2000;
  let index=0;
  let swipeStart=null;
  let timer;
  let playing=!reduced.matches;
  let inView=false;
  let hovered=false;
  count.textContent='1 / '+photos.length;

  function movePhoto(direction){
    index=(index+direction+photos.length)%photos.length;
    const {photo,location,date}=photos[index];
    image.src=photo.getAttribute('src') || photo.dataset.pageSrc;
    image.alt=photo.alt;
    gallery.dataset.photoIndex=index;
    locationLabel.textContent=location;
    dateLabel.dateTime=date;
    dateLabel.textContent=date.replaceAll('-','.');
    count.textContent=(index+1)+' / '+photos.length;
  }

  function scheduleRotation(){
    clearTimeout(timer);
    if(!playing || !inView || hovered || eventsPage.inert || document.hidden ||
       document.getElementById('arrival'))return;
    timer=setTimeout(()=>{
      if(!document.querySelector('dialog[open]') && !swipeStart)movePhoto(1);
      scheduleRotation();
    },rotationInterval);
  }

  function setPlaying(value){
    playing=value;
    playback.textContent=playing?'暂停':'播放';
    playback.setAttribute('aria-label',playing?'暂停自动轮播':'播放自动轮播');
    caption.setAttribute('aria-live',playing?'off':'polite');
    scheduleRotation();
  }

  function manualMove(direction){
    movePhoto(direction);
    scheduleRotation();
  }

  setPlaying(playing);
  const visibilityObserver=new IntersectionObserver(([entry])=>{
    inView=entry.intersectionRatio>=.25;
    scheduleRotation();
  },{threshold:.25});
  visibilityObserver.observe(viewport);
  window.addEventListener('lifang-arrived',scheduleRotation);
  window.addEventListener('lifang-face',scheduleRotation);
  document.addEventListener('visibilitychange',scheduleRotation);
  reduced.addEventListener('change',event=>{if(event.matches)setPlaying(false);});
  gallery.addEventListener('pointerenter',event=>{
    if(event.pointerType==='mouse'){hovered=true;scheduleRotation();}
  });
  gallery.addEventListener('pointerleave',event=>{
    if(event.pointerType==='mouse'){hovered=false;scheduleRotation();}
  });
  gallery.addEventListener('focusin',event=>{
    if(event.target.matches(':focus-visible'))setPlaying(false);
  });
  playback.addEventListener('click',()=>setPlaying(!playing));
  gallery.querySelector('.event-photo-prev').addEventListener('click',()=>manualMove(-1));
  gallery.querySelector('.event-photo-next').addEventListener('click',()=>manualMove(1));
  gallery.addEventListener('keydown',event=>{
    if(event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
       (event.key!=='ArrowLeft' && event.key!=='ArrowRight'))return;
    event.preventDefault();
    manualMove(event.key==='ArrowRight'?1:-1);
  });
  viewport.addEventListener('pointerdown',event=>{
    if(event.pointerType==='mouse' || !event.isPrimary || event.target.closest('button'))return;
    swipeStart={id:event.pointerId,x:event.clientX,y:event.clientY};
  });
  viewport.addEventListener('pointerup',event=>{
    if(swipeStart?.id!==event.pointerId)return;
    const dx=event.clientX-swipeStart.x,dy=event.clientY-swipeStart.y;
    swipeStart=null;
    if(Math.abs(dx)>=35 && Math.abs(dx)>Math.abs(dy)*1.5)manualMove(dx<0?1:-1);
  });
  viewport.addEventListener('pointercancel',event=>{
    if(swipeStart?.id===event.pointerId)swipeStart=null;
  });
}
