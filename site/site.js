'use strict';
const get = s => document.querySelector(s);
const input = get('input');
const params = new URLSearchParams(location.search);
if(input) input.value = params.get('q') || '';
function later(fn) {
  let timer;
  return () => { clearTimeout(timer); timer = setTimeout(fn, 180); };
}
if (get('.filters')) {
  const grid = get('.grid'), cards = Array.from(grid.children);
  const [topic,sort] = document.querySelectorAll('select');
  topic.value = params.get('topic') || '';
  if (topic.selectedIndex === -1) topic.selectedIndex=0;
  sort.selectedIndex = [0,1,2].includes(+params.get('order')) ? +params.get('order') : 0;
  let words, pending, failed=false;
  function load() {
    if(pending) return;
    pending = fetch('search.json').then(r=>r.json()).then(data=>{words=data;filter();})
      .catch(()=>{failed=true;filter();});
  }
  function filter() {
    const q=input.value.trim().toLowerCase().replace(/\s+/g,' ');
    let count=0;
    const state=new URLSearchParams();
    if(q){state.set('q',input.value);load();}
    if(topic.value)state.set('topic',topic.value);
    if(sort.selectedIndex)state.set('order',sort.selectedIndex);
    history.replaceState(null,'',location.pathname+(state.size?'?'+state:''));
    cards.sort((a,b)=>sort.selectedIndex===2?a.dataset.name.localeCompare(b.dataset.name):
      (sort.selectedIndex===1?1:-1)*(+a.dataset.num - +b.dataset.num));
    cards.forEach(card=>{
      const d=card.dataset;
      const hit=!!(q && words && words[d.num].includes(q));
      card.hidden=!(d.tags.split('|').includes(topic.value)||!topic.value) ||
        !(hit||d.meta.includes(q)||q==='#'+d.num);
      if(!card.hidden)count++;
      card.querySelector('small').textContent=hit?'Read matching passages →':'';
      card.href='episode-'+d.num+'.html'+(hit?'?q='+encodeURIComponent(input.value.trim()):'');
      grid.append(card);
    });
    get('.result').hidden=!state.size;
    get('output').textContent=(count?count+(count===1?' episode':' episodes'):'No matches')+
      (q&&!words?(failed?' · Transcript search unavailable. Showing catalog matches.':' · Searching transcripts…'):'');
  }
  input.addEventListener('focus',load,{once:true});
  input.oninput=later(filter);
  topic.onchange=sort.onchange=filter;
  get('.result button').onclick=()=>{input.value='';topic.selectedIndex=sort.selectedIndex=0;filter();input.focus();};
  if(params.size)filter();
} else if (get('.player')) {
  const player=get('.player'), audio=get('audio'), id=player.dataset.id;
  const chapters=get('.chapters');
  if(matchMedia('(max-width:740px)').matches)chapters.open=false;
  function play(sec) {
    if(id) {
      audio.pause();
      const frame=document.createElement('iframe');
      frame.title=get('h1').textContent+' on The UIUC Talkshow';
      frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
      frame.allowFullscreen=true;
      frame.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&start='+sec;
      player.replaceChildren(frame);
    } else {
      audio.currentTime=sec;
      audio.play().catch(()=>{get('.links').scrollIntoView({block:'center'});});
    }
    player.scrollIntoView({block:'nearest'});
  }
  const poster=player.innerHTML;
  player.onclick=ev=>{if(ev.target.closest('button'))play(0);};
  audio.onplay=()=>{if(get('iframe'))player.innerHTML=poster;};
  chapters.querySelectorAll('a').forEach(a=>a.onclick=event=>{
    if(event.metaKey||event.ctrlKey||event.shiftKey)return;
    event.preventDefault();play(+a.dataset.time);
  });
  const article=get('article'), [prev,next]=document.querySelectorAll('.find button');
  const initial=article.innerHTML;
  let hits=[],current=0;
  function jump(delta) {
    if(!hits.length)return;
    hits[current].classList.remove('active');
    current=(current+delta+hits.length)%hits.length;
    hits[current].classList.add('active');
    get('output').textContent=(current+1)+' / '+hits.length;
    hits[current].scrollIntoView({block:'center'});
  }
  function search() {
    const q=input.value.trim().toLowerCase().replace(/\s+/g,' ');
    history.replaceState(null,'',location.pathname+(q?'?q='+encodeURIComponent(input.value.trim()):''));
    article.innerHTML=initial;
    hits=[];current=0;
    if(q){
      // Copy the passage URL without a search term that could scroll to a different match.
      for(const a of article.querySelectorAll('.permalink'))a.href=location.pathname+a.hash;
      for(const el of article.children){
        const text=el.textContent,low=text.toLowerCase();
        let i=low.indexOf(q),start=0;
        if(i<0)continue;
        const link=el.querySelector(".permalink");
        el.replaceChildren();
        while(i>=0){
          const mark=document.createElement('mark');
          mark.textContent=text.slice(i,i+q.length);
          el.append(text.slice(start,i),mark);hits.push(mark);
          start=i+q.length;i=low.indexOf(q,start);
        }
        el.append(text.slice(start));
        if(link)el.append(link);
      }
    }
    prev.hidden=next.hidden=!hits.length;
    get('output').textContent=q?'No matches':'';
    if(hits.length)jump(0);
  }
  prev.onclick=()=>jump(-1);next.onclick=()=>jump(1);
  input.oninput=later(search);
  input.onkeydown=e=>{if(e.key==='Enter')jump(e.shiftKey?-1:1);};
  if(input.value)search();
}
