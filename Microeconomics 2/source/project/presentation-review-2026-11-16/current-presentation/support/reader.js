(() => {
'use strict';
const data=JSON.parse(document.getElementById('editionData').textContent);
const $=id=>document.getElementById(id), key='a6-current-'+data.version;
let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){}
let current=1, includeBackups=false, query='', read=new Set(Array.isArray(saved.read)?saved.read:[]);
function save(){try{localStorage.setItem(key,JSON.stringify({reviewOpen:!$('reviewPanel').hidden,read:[...read]}))}catch(e){}}
function reviewOpen(on){$('reviewPanel').hidden=!on;$('reviewToggle').setAttribute('aria-expanded',String(on));save()}
function updateReview(){const remaining=data.review.filter(r=>!read.has(r.id)).length;$('reviewCount').textContent=remaining;$('reviewToggle').setAttribute('aria-label',`Review points: ${remaining} not yet reviewed locally`);document.querySelectorAll('[data-reviewed]').forEach(x=>x.checked=read.has(x.dataset.reviewed));save()}
$('reviewToggle').addEventListener('click',()=>{reviewOpen($('reviewPanel').hidden);if(!$('reviewPanel').hidden)$('reviewPanel').scrollIntoView({block:'start'})});
$('reviewPanel').addEventListener('change',e=>{if(e.target.matches('[data-reviewed]')){e.target.checked?read.add(e.target.dataset.reviewed):read.delete(e.target.dataset.reviewed);updateReview()}});
$('backups').addEventListener('change',e=>{includeBackups=e.target.checked;updateFilter()});
$('resetReview').addEventListener('click',()=>{read.clear();updateReview()});
function scope(){return data.slides.filter(s=>includeBackups||s.visible)}
function filtered(){return scope().filter(s=>!query||[s.title,s.text.join(' '),s.message].join(' ').toLocaleLowerCase().includes(query))}
function row(n){return data.slides.find(s=>s.physical===n)}
function positionText(s){return s.visible?`Presentation ${s.show_position} of ${data.visible} · File slide ${s.physical}`:`Hidden backup · File slide ${s.physical}`}
function show(n,hash=true){const s=row(n);if(!s)return;current=n;
 $('slideImage').src=s.image;$('slideImage').alt=`File slide ${s.physical}: ${s.title}. ${s.visible?'Presentation slide '+s.show_position:'Hidden backup'}. Searchable source text follows the image.`;
 $('slideImage').width=s.image_size[0];$('slideImage').height=s.image_size[1];$('position').textContent=positionText(s);$('slideSelect').value=String(n);$('slideTitle').textContent=s.title;$('slideSection').textContent=s.section;$('slideMessage').textContent=s.message;
 $('slideCaption').textContent=`${positionText(s)}${s.printed_label?' · Printed counter '+s.printed_label:''}. Preview from the supplied file; the reading note is separate.`;
 $('transcription').innerHTML=s.transcription;
 if($('speakerScript')){$('speakerScript').hidden=!s.speech;$('speechText').textContent=s.speech||'';$('speechHeading').textContent=`Siheon’s script · File slide ${s.physical}`}
 const flags=data.review.filter(r=>r.slides.includes(n));$('selectedFlags').hidden=!flags.length;$('selectedFlagsText').textContent=flags.length?`${flags.length} source wording ${flags.length===1?'point':'points'} to check on this slide.`:'';
 document.querySelectorAll('[data-thumb]').forEach(b=>b.setAttribute('aria-current',String(Number(b.dataset.thumb)===n)));
 const list=filtered(),at=list.findIndex(r=>r.physical===n);$('prevSlide').disabled=at<=0;$('nextSlide').disabled=at<0||at>=list.length-1;
 $('saveSlide').href=s.image;$('saveSlide').download=`A6-file-slide-${String(n).padStart(2,'0')}.webp`;
 if(hash){try{history.replaceState(null,'','#slide-'+n)}catch(e){}}
}
function updateFilter(){const list=filtered();$('slideSelect').replaceChildren(...list.map(s=>{const o=document.createElement('option');o.value=s.physical;o.textContent=`File ${String(s.physical).padStart(2,'0')} · ${s.visible?'':'Backup · '}${s.title}`;return o}));
 document.querySelectorAll('[data-thumb]').forEach(b=>b.closest('li').hidden=!list.some(s=>s.physical===Number(b.dataset.thumb)));
 $('searchCount').textContent=query?`${list.length} matches in ${scope().length} ${includeBackups?'file':'presentation'} slides`:`${scope().length} ${includeBackups?'file slides, including six hidden backups':'presentation slides'}`;
 $('noMatches').hidden=Boolean(list.length);$('stage').hidden=!list.length;$('slideInfo').hidden=!list.length;$('transcriptDetails').hidden=!list.length;$('slideSelect').disabled=!list.length;
 if(list.length){show(list.some(s=>s.physical===current)?current:list[0].physical,false)}else{$('prevSlide').disabled=true;$('nextSlide').disabled=true;$('position').textContent='No matching slides'}
}
function jump(n){const s=row(n);if(!s)return;if(!s.visible){includeBackups=true;$('backups').checked=true;reviewOpen(true)}query='';$('slideSearch').value='';updateFilter();show(n);$('slides').scrollIntoView({block:'start'});$('stage').focus({preventScroll:true})}
function step(delta){const list=filtered(),at=list.findIndex(s=>s.physical===current),next=list[at+delta];if(next)show(next.physical)}
$('prevSlide').addEventListener('click',()=>step(-1));$('nextSlide').addEventListener('click',()=>step(1));$('slideSelect').addEventListener('change',e=>show(Number(e.target.value)));
$('slideSearch').addEventListener('input',e=>{query=e.target.value.trim().toLocaleLowerCase();updateFilter()});
$('stage').addEventListener('keydown',e=>{if(e.key==='ArrowLeft'){e.preventDefault();step(-1)}if(e.key==='ArrowRight'){e.preventDefault();step(1)}if(e.key==='Home'){e.preventDefault();const s=filtered()[0];if(s)show(s.physical)}if(e.key==='End'){e.preventDefault();const a=filtered(),s=a[a.length-1];if(s)show(s.physical)}});
$('fullScreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else{await $('stage').requestFullscreen();$('stage').focus()}}catch(e){$('zoomSlide').click()}});
$('zoomSlide').addEventListener('click',()=>{$('zoomImage').src=row(current).image;$('zoomImage').alt=$('slideImage').alt;$('zoomLabel').textContent=`File slide ${current} · Full-resolution preview`;$('zoomDialog').showModal()});
$('closeZoom').addEventListener('click',()=>$('zoomDialog').close());
$('selectedFlagsButton').addEventListener('click',()=>{reviewOpen(true);const first=data.review.find(r=>r.slides.includes(current));if(first)$(first.id).scrollIntoView({block:'start'})});
 document.addEventListener('click',e=>{const a=e.target.closest('[data-jump]');if(a){jump(Number(a.dataset.jump));return}const b=e.target.closest('[data-review-jump]');if(b){reviewOpen(true);$(b.dataset.reviewJump).scrollIntoView({block:'start'})}});
const thumbs=$('thumbnails');
for(const s of data.slides){const li=document.createElement('li'),b=document.createElement('button'),img=document.createElement('img'),num=document.createElement('span'),title=document.createElement('span');b.type='button';b.dataset.thumb=s.physical;b.setAttribute('aria-label',`Open file slide ${s.physical}: ${s.title}`);img.src=s.image;img.alt='';img.loading='lazy';img.width=144;img.height=81;num.className='thumb-number';num.textContent=`File ${s.physical}${s.visible?'':' · backup'}`;title.textContent=s.title;b.append(img,num,title);b.addEventListener('click',()=>show(s.physical));li.append(b);thumbs.append(li)}
function selectPanel(group,panel,items,value){const obj=items.find(x=>String(x.key)===String(value))||items[0];$(panel).innerHTML=obj.html;$(group).querySelectorAll('[data-value]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.value===String(obj.key))))}
for(const [group,panel,items] of [['offerButtons','offerPanel',data.offers],['retailButtons','retailPanel',data.retail],['feeButtons','feePanel',data.fee]]){$(group).addEventListener('click',e=>{const b=e.target.closest('[data-value]');if(b)selectPanel(group,panel,items,b.dataset.value)});selectPanel(group,panel,items,items[0].key)}
reviewOpen(Boolean(saved.reviewOpen));updateReview();updateFilter();const requested=Number((location.hash.match(/^#slide-(\d+)$/)||[])[1]);if(requested&&row(requested))jump(requested);else show(1,false);
window.a6Reader={get current(){return current},get scopeCount(){return scope().length},get matchCount(){return filtered().length},get sourceSlides(){return data.slides.length},jump,step,version:data.version};
})();
