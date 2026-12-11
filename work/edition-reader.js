const reader=document.querySelector('.folio-reader');
const readerBody=reader.querySelector('.reader-scroll');
const readTemplates=new Map([...document.querySelectorAll('template[data-owner]')].map(el=>[el.id.slice(5),el]));
let openedKey='',returnFocus=null,positionFrame=0;
function locateEntry(id){
  const target=id && document.getElementById(id);
  readerBody.scrollTop=target && readerBody.contains(target)
    ? readerBody.scrollTop+target.getBoundingClientRect().top-readerBody.getBoundingClientRect().top-16 : 0;
}
function showReading(key,trigger=null){
  const layout=readTemplates.get(key);
  if(!layout || layout.dataset.owner!==active.id)return;
  if(trigger)returnFocus=trigger;
  if(!returnFocus || !panels.get(active.id).contains(returnFocus)){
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
  const section=trigger?.dataset.person?'person-'+trigger.dataset.person:trigger?.dataset.directory?'directory-'+trigger.dataset.directory:'';
  cancelAnimationFrame(positionFrame);
  positionFrame=requestAnimationFrame(()=>locateEntry(section));
}
function dismissReading(){
  if(!reader.open)return;
  cancelAnimationFrame(positionFrame);
  reader.close();openedKey='';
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
document.addEventListener('change',e=>{
  if(!e.target.matches('.brand-filter select'))return;
  for(const group of e.target.closest('.chapter-body,.reader-contents').querySelectorAll('.brand-group'))group.hidden=e.target.value!=='all' && group.dataset.category!==e.target.value;
});
document.addEventListener('click',e=>{
  if(performance.now()<cleanupClick && e.detail && stage.contains(e.target)){e.preventDefault();return;}
  const a=e.target.closest('a[href^="#"]');
  if(!a || e.button!==0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)return;
  const [id,key]=a.hash.slice(1).split('/'),face=byId.get(id);
  if(!face)return;
  e.preventDefault();
  if(active!==face || gesture)navigate(face);
  if(key && readTemplates.get(key)?.dataset.owner===id){
    history.pushState({folioReader:true},'',a.hash);showReading(key,a);
  }
});
function restore(){
  const to=initial(),key=location.hash.slice(1).split('/')[1];
  if(reader.open && (key!==openedKey || to!==active))dismissReading();
  if(active!==to || gesture)navigate(to,false);
  if(key && !document.querySelector('#arrival') && key!==openedKey)showReading(key);
}
window.addEventListener('lifang-arrived',restore);
window.addEventListener('popstate',restore);window.addEventListener('hashchange',restore);
