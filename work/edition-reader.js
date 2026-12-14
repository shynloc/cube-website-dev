const reader=document.querySelector('.folio-reader');
const readerBody=reader.querySelector('.reader-scroll');
const readTemplates=new Map([...document.querySelectorAll('template[data-owner]')].map(el=>[el.id.slice(5),el]));
const siteBack=document.querySelector('.site-back');
const imagePreview=document.querySelector('.image-preview');
const previewImage=imagePreview.querySelector('img');
document.addEventListener('click',event=>{
  const trigger=event.target.closest('button[data-image-preview]');
  if(!trigger)return;
  const image=trigger.querySelector('img');
  previewImage.src=image.src;
  previewImage.alt=image.alt;
  imagePreview.setAttribute('aria-label',image.alt);
  imagePreview.showModal();
});
let openedKey='',returnFocus=null,positionFrame=0;
function pushSiteHistory(hash,state={}){
  history.pushState({...state,siteDepth:(history.state?.siteDepth || 0)+1},'',hash);
}
siteBack.addEventListener('click',()=>{
  if(history.state?.siteDepth>0){history.back();return;}
  const destination=location.hash.includes('/')?'#'+active.id:'#home';
  history.replaceState(null,'',destination);
  restore();
  panels.get(active.id).scrollTop=0;
});
function reflectMainNavigation(){
  const standalone=active.id==='events' && location.hash==='#events/space';
  const destination=standalone?'#events/space':'#'+active.id;
  const eventsPanel=panels.get('events');
  const returningToEvents=active.id==='events' && !standalone && eventsPanel.hasAttribute('data-standalone-reading');
  eventsPanel.toggleAttribute('data-standalone-reading',standalone);
  eventsPanel.setAttribute('aria-labelledby',standalone?'read-space-heading':'title-events');
  if(returningToEvents)loadPageMedia(eventsPanel);
  document.title=(standalone?'Space 回放':active.name)+' · AI立方';
  const layout=readTemplates.get(location.hash.split('/')[1]);
  siteBack.parentElement.hidden=standalone || layout?.dataset.owner!==active.id || !layout.hasAttribute('data-page-reading');
  for(const link of document.querySelectorAll('.main-nav a,.cube-menu a,.drawer a[href^="#"]')){
    if(link.hash===destination)link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
}
function locateEntry(id){
  const target=id && document.getElementById(id);
  readerBody.scrollTop=target && readerBody.contains(target)
    ? readerBody.scrollTop+target.getBoundingClientRect().top-readerBody.getBoundingClientRect().top-16 : 0;
}
function showReading(key,trigger=null){
  const layout=readTemplates.get(key);
  if(!layout || layout.dataset.owner!==active.id)return;
  if(trigger)returnFocus=trigger;
  if(!returnFocus || (!returnFocus.closest('.main-nav') && !panels.get(active.id).contains(returnFocus))){
    returnFocus=[...panels.get(active.id).querySelectorAll('a')].find(a=>a.hash==='#'+active.id+'/'+key);
  }
  if(openedKey!==key){
    reader.querySelector('#read-title').textContent=layout.dataset.title;
    reader.querySelector('#read-section').textContent=active.name;
    reader.querySelector('.reader-contents').replaceChildren(layout.content.cloneNode(true));
    loadPageMedia(reader);
    reader.dataset.owner=active.id;openedKey=key;
  }
  if(!reader.open)reader.showModal();
  reflectMainNavigation();
  const section=trigger?.dataset.person?'person-'+trigger.dataset.person:trigger?.dataset.directory?'directory-'+trigger.dataset.directory:'';
  cancelAnimationFrame(positionFrame);
  positionFrame=requestAnimationFrame(()=>locateEntry(section));
}
function dismissReading(){
  if(!reader.open)return;
  cancelAnimationFrame(positionFrame);
  reader.close();openedKey='';
  reflectMainNavigation();
  if(returnFocus?.isConnected && !returnFocus.closest('[inert]'))returnFocus.focus({preventScroll:true});
  returnFocus=null;
  // Momentum from a reader must settle before the next tour step can start.
  readerQuietUntil=performance.now()+190;
}
let readerQuietUntil=0;
document.querySelector('.skip-link').addEventListener('click',event=>{
  event.preventDefault();
  panels.get(active.id).focus({preventScroll:true});
});
function returnToFace(){
  if(history.state?.folioReader){history.back();return;}
  history.replaceState(null,'','#'+active.id);dismissReading();
}
reader.querySelector('.reader-close').addEventListener('click',returnToFace);
reader.addEventListener('cancel',e=>{e.preventDefault();returnToFace();});
reader.addEventListener('click',e=>{
  if(e.target===reader){
    const r=reader.getBoundingClientRect();
    if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom)returnToFace();
  }
  const jump=e.target.closest('[data-jump]');if(jump)locateEntry(jump.dataset.jump);
});
function revealChapter(key){
  reflectMainNavigation();
  const panel=panels.get(active.id);
  const chapter=panel.querySelector('.edition-chapter[data-chapter="'+key+'"]');
  chapter.focus({preventScroll:true});
  panel.scrollTop=chapter.offsetTop;
}
document.addEventListener('click',e=>{
  if(performance.now()<cleanupClick && e.detail && stage.contains(e.target)){e.preventDefault();return;}
  const a=e.target.closest('a[href^="#"]');
  if(!a || e.button!==0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)return;
  const [id,key]=a.hash.slice(1).split('/'),face=byId.get(id);
  if(!face)return;
  e.preventDefault();
  const layout=readTemplates.get(key);
  if(layout?.dataset.owner===id && layout.hasAttribute('data-page-reading')){
    if(location.hash!==a.hash){
      const chapterReturn={face:active.id,scrollTop:panels.get(active.id).scrollTop,destination:a.hash};
      history.replaceState({...history.state,chapterReturn},'');
      pushSiteHistory(a.hash);
    }
    if(active!==face || gesture)navigate(face,false);
    revealChapter(key);
    return;
  }
  if(active!==face || gesture)navigate(face);
  else if(!key && readTemplates.get(location.hash.split('/')[1])?.hasAttribute('data-page-reading')){
    pushSiteHistory(a.hash);
    reflectMainNavigation();
    panels.get(active.id).scrollTop=0;
  }
  if(!key && id==='home')panels.get('home').scrollTop=0;
  if(layout?.dataset.owner===id){
    pushSiteHistory(a.hash,{folioReader:true});showReading(key,a);
  }
});
function restore(){
  const to=initial(),key=location.hash.slice(1).split('/')[1];
  if(reader.open && (key!==openedKey || to!==active))dismissReading();
  if(active!==to || gesture)navigate(to,false);
  reflectMainNavigation();
  if(document.querySelector('#arrival'))return;
  const layout=readTemplates.get(key);
  const chapterReturn=history.state?.chapterReturn;
  if(chapterReturn?.face===active.id){
    const panel=panels.get(active.id);
    panel.scrollTop=chapterReturn.scrollTop;
    [...panel.querySelectorAll('a')].find(link=>link.hash===chapterReturn.destination)?.focus({preventScroll:true});
    if(!key || layout?.hasAttribute('data-page-reading'))return;
  }
  if(layout?.dataset.owner!==active.id)return;
  if(layout.hasAttribute('data-page-reading'))revealChapter(key);
  else if(key!==openedKey)showReading(key);
}
window.addEventListener('lifang-arrived',restore);
window.addEventListener('popstate',restore);window.addEventListener('hashchange',restore);
