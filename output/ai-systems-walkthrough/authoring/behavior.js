const chapterIds=new Set(chapterCatalog.map(c=>c.id));
let all=false;
function navigate(){
  const hash=decodeURIComponent(location.hash.slice(1))||'start';
  const chapterId=chapterIds.has(hash.split('--')[0])?hash.split('--')[0]:'start';
  document.querySelectorAll('.chapter').forEach(el=>el.hidden=!all&&el.id!==chapterId);
  document.querySelectorAll('[data-chapter]').forEach(a=>{if(a.dataset.chapter===chapterId)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  document.getElementById('chapter-select').value=chapterId;
  const chapter=chapterCatalog.find(c=>c.id===chapterId);
  document.getElementById('steps').innerHTML='<p>In this walkthrough</p>'+chapter.steps.map(s=>`<a href="#${s.id}">${s.label}</a>`).join('');
  document.title=chapter.title+' · AI systems walkthrough';
  requestAnimationFrame(()=>{
    const target=document.getElementById(hash);
    if(all||hash.includes('--'))(target||document.getElementById(chapterId)).scrollIntoView();
    else window.scrollTo(0,0);
  });
}
addEventListener('hashchange',navigate);
document.getElementById('chapter-select').addEventListener('change',e=>location.hash=e.target.value);
document.getElementById('read-all').onclick=()=>{
  all=!all;document.body.classList.toggle('read-all',all);
  const button=document.getElementById('read-all');button.setAttribute('aria-pressed',String(all));
  button.textContent=all?'One chapter at a time':'Read all chapters';navigate();
};
document.getElementById('print').onclick=()=>window.print();
const dialog=document.getElementById('figure-dialog'),large=document.getElementById('figure-large');
function fitFigure(){large.style.width=Math.min(large.naturalWidth,document.querySelector('.figure-viewport').clientWidth)+'px'}
document.querySelectorAll('figure img').forEach(image=>{
  image.tabIndex=0;image.setAttribute('role','button');image.setAttribute('aria-label','Enlarge: '+image.alt);
  const open=()=>{document.getElementById('figure-title').textContent=image.alt;large.alt=image.alt;large.src=image.src;dialog.showModal();if(large.complete)fitFigure();else large.onload=fitFigure};
  image.onclick=open;image.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open()}};
});
document.getElementById('figure-fit').onclick=fitFigure;
document.getElementById('figure-full').onclick=()=>large.style.width=large.naturalWidth+'px';
document.getElementById('figure-close').onclick=()=>dialog.close();
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
navigate();
