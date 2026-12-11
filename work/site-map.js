// Coordinates describe the unfolded canvas. Array order is the reading tour.
const faces = [
  {id:'home',     x: 0,y: 0,name:'首页',short:'首页',art:'home'},
  {id:'team',     x: 0,y: 1,name:'团队',short:'团队'},
  {id:'events',   x: 0,y: 2,name:'活动',short:'活动'},
  {id:'join',     x: 0,y: 3,name:'加入',short:'加入'},
  {id:'story',    x: 0,y: 4,name:'故事',short:'故事'},
  {id:'services', x:-1,y: 0,name:'商业',short:'商业'},
  {id:'content',  x: 0,y:-1,name:'内容',short:'内容',art:'story'},
  {id:'tech',     x: 1,y: 0,name:'技术',short:'技术',art:'team'}
];
const byId = new Map(faces.map(face=>[face.id,face]));
const wheelOrder=faces;

function loadPageMedia(root){
  for(const image of root.querySelectorAll('img[data-page-src]')){
    image.src=image.dataset.pageSrc;
    image.removeAttribute('data-page-src');
  }
  const film=root.querySelector('video[data-page-poster]');
  if(film){
    film.poster=film.dataset.pagePoster;
    film.removeAttribute('data-page-poster');
    const rim=document.querySelector('#vp31147-rim [data-page-href]');
    if(rim){
      rim.setAttribute('href',rim.getAttribute('data-page-href'));
      rim.removeAttribute('data-page-href');
    }
    root.classList.add('team-media-ready');
  }
}
