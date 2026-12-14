const dock = document.querySelector('.bottom-dock');
const footer = dock.querySelector('.site-footer');
const handle = footer.querySelector('.footer-handle');
const drawer = footer.querySelector('.drawer');
const siteMap = footer.querySelector('.sitemap');
const siteLinks = [...document.querySelectorAll('.main-nav a')].map(link=>[link.hash,link.getAttribute('aria-label')]);
siteLinks.push(['#story','我们的故事']);
for (const [hash,label] of siteLinks) {
  const link=document.createElement('a');
  link.href=hash;
  link.textContent=label;
  siteMap.append(link);
}

let leaveTimer;
function displayFooter(open, restoreFocus = false) {
  clearTimeout(leaveTimer);
  if (!open && drawer.contains(document.activeElement)) {
    if (restoreFocus) handle.focus({preventScroll:true});
    else document.activeElement.blur();
  }
  handle.setAttribute('aria-expanded', String(open));
  drawer.inert = !open;
  footer.classList.toggle('is-open', open);
}
footer.addEventListener('pointerenter', event => {
  if (event.pointerType === 'mouse') displayFooter(true);
});
dock.addEventListener('pointerenter', () => clearTimeout(leaveTimer));
dock.addEventListener('pointerleave', event => {
  if (event.pointerType === 'mouse' && !drawer.querySelector(':focus-visible')) {
    leaveTimer = setTimeout(() => displayFooter(false), 180);
  }
});
handle.addEventListener('click', () => displayFooter(drawer.inert));
footer.addEventListener('focusout', event => {
  if (!footer.contains(event.relatedTarget) && !footer.matches(':hover')) displayFooter(false);
});
document.addEventListener('pointerdown', event => {
  if (!drawer.inert && !dock.contains(event.target)) displayFooter(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !drawer.inert) {
    displayFooter(false, true);
    event.preventDefault();
  }
});
siteMap.addEventListener('click', event => {
  const link=event.target.closest('a');
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  displayFooter(false);
  // The site's normal hash handler runs on document; give keyboard users its destination.
  if (event.detail === 0 && !link.hash.includes('/')) requestAnimationFrame(() => panels.get(active.id).focus({preventScroll:true}));
});
const cubeNav=dock.querySelector('.cube-nav');
const cubeToggle=cubeNav.querySelector('.cube-toggle');
const cubeMap=cubeNav.querySelector('.mini');
let foldTimer;
function displayCubeMap(open,returnFocus=false){
  clearTimeout(foldTimer);
  if(open && !drawer.inert)displayFooter(false);
  cubeNav.classList.toggle('is-open',open);
  cubeToggle.setAttribute('aria-expanded',String(open));
  cubeToggle.setAttribute('aria-label',open?'收起立方体页面导航':'展开立方体页面导航');
  if(returnFocus)cubeToggle.focus({preventScroll:true});
  cubeMap.inert=!open;
}
cubeNav.addEventListener('pointerenter',event=>{
  clearTimeout(foldTimer);
  if(event.pointerType==='mouse' || event.pointerType==='pen')displayCubeMap(true);
});
cubeNav.addEventListener('pointerleave',event=>{
  if(event.pointerType==='touch' || cubeMap.querySelector(':focus-visible'))return;
  foldTimer=setTimeout(()=>displayCubeMap(false),240);
});
cubeToggle.addEventListener('click',event=>{
  const open=cubeMap.inert;
  displayCubeMap(open);
  if(open && event.detail===0)cubeMap.querySelector('[aria-current]')?.focus({preventScroll:true});
});
cubeMap.addEventListener('click',event=>{
  if(!event.target.closest('a') || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return;
  displayCubeMap(false);
  if(event.detail===0)requestAnimationFrame(()=>panels.get(active.id).focus({preventScroll:true}));
});
cubeNav.addEventListener('click',event=>{
  if(!cubeMap.inert && !event.target.closest('a,button'))displayCubeMap(false);
});
cubeNav.addEventListener('focusout',event=>{
  if(event.relatedTarget && !cubeNav.contains(event.relatedTarget))displayCubeMap(false);
});
document.addEventListener('pointerdown',event=>{
  if(!cubeMap.inert && !cubeNav.contains(event.target))displayCubeMap(false);
});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape' && !cubeMap.inert){
    displayCubeMap(false,cubeNav.contains(document.activeElement));event.preventDefault();
  }
});
window.addEventListener('blur',()=>displayCubeMap(false));
window.addEventListener('lifang-face',()=>{displayFooter(false);displayCubeMap(false);});
