/* APDER · ayudas de lectura en páginas largas (17-12-2026).
   «Contenido» (solo móvil, donde hay índice plegado) y «Arriba» van dentro de .lectura-barra:
   en el móvil es una barra inferior, que además marca cuánto llevas leído y se retira al llegar al pie;
   en pantallas anchas la caja no pinta nada y queda el botón «Arriba» de siempre, más una línea de progreso
   en las guías con índice. Los estilos están en tierra.css. La cabecera la lleva menu.js. */
(function(){
  var main=document.querySelector('main'); if(!main)return;
  var reduce=window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var en=/^en/.test(document.documentElement.lang);
  var toc=document.querySelector('.s-toc-movil');
  var cuerpo=document.querySelector('.s-toc')&&!document.querySelector('main.tg')?document.querySelector('.s-cuerpo'):null;

  var barra=document.createElement('div'); barra.className='lectura-barra';
  var linea=null;
  if(cuerpo){linea=document.createElement('span');linea.className='lectura-linea';linea.setAttribute('aria-hidden','true');barra.appendChild(linea)}

  var cont=null;
  if(toc){
    cont=document.createElement('button');cont.type='button';cont.className='contenido-flotante';cont.hidden=true;
    cont.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10"/></svg><span>'+(en?'Contents':'Contenido')+'</span>';
    cont.addEventListener('click',function(){toc.open=true;toc.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});var s=toc.querySelector('summary');if(s)s.focus({preventScroll:true})});
    barra.appendChild(cont);
  }

  var up=document.createElement('a');
  up.className='subir';up.href='#';up.setAttribute('aria-label',en?'Back to top':'Volver arriba');up.hidden=true;
  up.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg><span>'+(en?'Top':'Arriba')+'</span>';
  up.addEventListener('click',function(e){e.preventDefault();window.scrollTo({top:0,behavior:reduce?'auto':'smooth'});var s=document.querySelector('.saltar,header a');if(s)s.focus({preventScroll:true})});
  barra.appendChild(up);
  document.body.appendChild(barra);

  /* el apartado en curso del índice lateral, por posición: vale también al llegar a media página */
  var enlaces=[].slice.call(document.querySelectorAll('.s-toc a[href^="#"]')),dest=enlaces.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))});
  function espia(){var i,act=-1;for(i=0;i<dest.length;i++){if(dest[i]&&dest[i].getBoundingClientRect().top<=170)act=i}
    enlaces.forEach(function(a,k){a.classList.toggle('activo',k===act);if(k===act)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})}
  var pie=document.querySelector('body>footer,footer'),t=false;
  function v(){
    t=false;var y=window.scrollY,alto=window.innerHeight;
    up.hidden=y<1200;
    if(cont){cont.hidden=!(toc.getBoundingClientRect().bottom<0)}
    var enPie=pie?pie.getBoundingClientRect().top<alto-40:false;
    barra.classList.toggle('visible',(!up.hidden||(cont&&!cont.hidden))&&!enPie);
    if(enlaces.length)espia();
    if(linea){var r=cuerpo.getBoundingClientRect(),total=r.height-alto*.6;linea.style.transform='scaleX('+Math.max(0,Math.min(1,total>0?-r.top/total:0)).toFixed(4)+')'}
  }
  window.addEventListener('scroll',function(){if(!t){t=true;requestAnimationFrame(v)}},{passive:true});
  window.addEventListener('resize',function(){if(!t){t=true;requestAnimationFrame(v)}},{passive:true});v();
})();
