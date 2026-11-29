/* learn.ankerl.com: the learning parts of an explainer, and the review page.
   Load this file in <head> after theme.js. theme.js calls LearnStudy.init() when the page is ready.

   What an author writes in a page (references/components.md, "Learning parts"):
     <div class="guess"><p>question</p></div>      in <header>, after the lead. The reader writes a guess before reading.
     <div class="ask" id="a-x" data-right="2">     a question with one right answer: <p>, <ol> of answers, <p class="why">.
                                                   In a <figure> it hides the figure until the reader answers.
     <details class="q" id="q-x">                  a question to answer from memory: <summary> is the question, the rest the answer.
     <div class="study">                           the block of the section "Test yourself": holds <details class="q">,
                                                   <div class="ask"> and <div class="debate"><p>... <q>claim</q></p></div>.
   Without this script the page shows every question together with its answer.

   What this file adds:
     the form for the guess, and the guess again in the section "Test yourself"
     buttons for the answers of an .ask, the question "How sure are you?", and the result
     "Did you know it?" under the answer of a .q
     in .study: a box to explain the page from memory, prompts for an AI model to copy, and the record of the reader
     a link in the site bar with the number of questions that are due again
     the review page (templates/review.html): all due questions of all pages

   Repetition: each of the three answers to "Did you know it?" gives a different date.
     "Yes" (or the right answer of an .ask): due after STEPS[step] days, and the question moves one step on.
     "Partly": due after the days of the step before (2 days on the first step), and the question keeps its step.
     "No" (or a wrong answer of an .ask): due on the next day, and the question starts again at the first step.
   A question in a figure is asked one time and is not repeated.

   Storage: localStorage, one key "learn-study". Nothing goes to a server.
     {v:1, guess:{slug:{t:text}|{skip:1}}, recap:{slug:text},
      items:{"slug#id":{s:step, due:day, last:day, n:count, p:picked answer, fig:1 for a question in a figure}},
      conf:{guess|fair|sure:[asked, right]}}
   Pictures for review (?review, ?only) and the command "try" (?study=open) hide nothing and store nothing. */
(function(){
'use strict';
var L=window.Learn;
if(!L||window.LearnStudy)return;
var root=document.documentElement;
var KEY='learn-study';
var STEPS=[3,7,30,90,180];
var FREE=/[?&](review|only)=|[?&]study=open/.test(location.search||'');
var LEVELS=['guess','fair','sure'];

var TXT={
  save:{en:'Save my guess',de:'Tipp speichern'},
  skip:{en:'Skip',de:'Überspringen'},
  guessPh:{en:'Two or three sentences are enough. A wrong guess helps too.',de:'Zwei oder drei Sätze reichen. Auch ein falscher Tipp hilft.'},
  guessMine:{en:'Your guess:',de:'Ihr Tipp:'},
  guessBack:{en:'Your guess before you read',de:'Ihr Tipp vor dem Lesen'},
  guessCmp:{en:'Compare it with the page. What was right, and what did you not expect?',de:'Vergleichen Sie ihn mit der Seite. Was war richtig, und was haben Sie nicht erwartet?'},
  sure:{en:'How sure are you?',de:'Wie sicher sind Sie?'},
  l_guess:{en:'A guess',de:'Geraten'},
  l_fair:{en:'Fairly sure',de:'Ziemlich sicher'},
  l_sure:{en:'Sure',de:'Sicher'},
  noGuess:{en:'Show it without an answer',de:'Ohne Antwort zeigen'},
  right:{en:'Right.',de:'Richtig.'},
  wrong:{en:'Not right. The right answer is marked.',de:'Nicht richtig. Die richtige Antwort ist markiert.'},
  shown:{en:'The right answer is marked.',de:'Die richtige Antwort ist markiert.'},
  knew:{en:'Did you know it?',de:'Haben Sie es gewusst?'},
  k2:{en:'Yes',de:'Ja'},
  k1:{en:'Partly',de:'Teilweise'},
  k0:{en:'No',de:'Nein'},
  again:{en:'This question comes again in {n} days, on {d}.',de:'Diese Frage kommt in {n} Tagen wieder, am {d}.'},
  again1:{en:'This question comes again tomorrow, on {d}.',de:'Diese Frage kommt morgen wieder, am {d}.'},
  intro:{en:'Answer each question from memory before you open it. Then say if you knew it. After “Yes”, the question comes back on the review page in 3 days, and later after 7, 30, 90 and 180 days. After “Partly” it comes back sooner, and after “No” on the next day.',de:'Beantworten Sie jede Frage aus dem Gedächtnis, bevor Sie sie öffnen. Sagen Sie dann, ob Sie es gewusst haben. Nach „Ja“ kommt die Frage auf der Seite „Wiederholen“ in 3 Tagen wieder, später nach 7, 30, 90 und 180 Tagen. Nach „Teilweise“ kommt sie früher wieder, nach „Nein“ am nächsten Tag.'},
  recapH:{en:'Explain it back',de:'Zurück erklären'},
  recapP:{en:'Write the main points of this page from memory, in about five sentences. Do not scroll up.',de:'Schreiben Sie die Hauptpunkte dieser Seite aus dem Gedächtnis auf, in etwa fünf Sätzen. Scrollen Sie nicht nach oben.'},
  recapPh:{en:'Your explanation',de:'Ihre Erklärung'},
  compare:{en:'Compare with the main points',de:'Mit den Hauptpunkten vergleichen'},
  points:{en:'The main points of the page:',de:'Die Hauptpunkte der Seite:'},
  aiCopy:{en:'Copy as a prompt for an AI',de:'Als Prompt für eine KI kopieren'},
  aiHint:{en:'The prompt asks an AI model to name what is wrong or missing in your text. It does not rewrite your text.',de:'Der Prompt bittet ein KI-Modell, zu nennen, was in Ihrem Text falsch ist oder fehlt. Es schreibt Ihren Text nicht um.'},
  debateCopy:{en:'Copy the debate prompt',de:'Prompt für das Streitgespräch kopieren'},
  debateHint:{en:'An AI model then defends this position, and you argue against it.',de:'Ein KI-Modell verteidigt dann diese Position, und Sie argumentieren dagegen.'},
  copied:{en:'Copied. Paste the prompt into a chat with an AI model.',de:'Kopiert. Fügen Sie den Prompt in einen Chat mit einem KI-Modell ein.'},
  copyFail:{en:'The browser did not allow the copy. Copy the text from this box:',de:'Der Browser hat das Kopieren nicht erlaubt. Kopieren Sie den Text aus diesem Feld:'},
  record:{en:'Your record for questions with one right answer, on all pages:',de:'Ihre Bilanz bei Fragen mit einer richtigen Antwort, auf allen Seiten:'},
  of:{en:'{r} of {n} right',de:'{r} von {n} richtig'},
  toReview:{en:'Questions that are due again',de:'Fragen, die wieder fällig sind'},
  dueLabel:{en:'Questions that are due again: {n}. Open the review page.',de:'Fragen, die wieder fällig sind: {n}. Zur Wiederholung.'},
  revNone:{en:'No question is due today.',de:'Heute ist keine Frage fällig.'},
  revNext:{en:'The next question is due on {d}. Questions on your list: {n}.',de:'Die nächste Frage ist am {d} fällig. Fragen auf Ihrer Liste: {n}.'},
  revEmpty:{en:'Your list is empty. Each explainer has questions in its section “Test yourself”. A question that you answer there comes back on this page after some days.',de:'Ihre Liste ist leer. Jedes Erklärstück hat Fragen im Abschnitt „Test yourself“. Eine Frage, die Sie dort beantworten, kommt nach einigen Tagen auf dieser Seite wieder.'},
  revDue:{en:'Questions that are due: {n}.',de:'Fällige Fragen: {n}.'},
  revDone:{en:'All questions for today are answered.',de:'Alle Fragen für heute sind beantwortet.'},
  from:{en:'From:',de:'Aus:'},
  wipe:{en:'Delete my learning data',de:'Meine Lerndaten löschen'},
  wipeAsk:{en:'Delete all guesses, answers and dates of this site from this browser?',de:'Alle Tipps, Antworten und Termine dieser Website aus diesem Browser löschen?'},
  wiped:{en:'Deleted.',de:'Gelöscht.'}
};
function t(k,v){var s=L.t(TXT[k]);if(v)for(var n in v)s=s.replace('{'+n+'}',v[n]);return s;}

/* ---------- storage ---------- */
var data;
function blank(){return {v:1,guess:{},recap:{},items:{},conf:{}};}
function load(){
  var d=null;
  if(!FREE){try{d=JSON.parse(L.store.get(KEY)||'null');}catch(e){d=null;}}
  if(!d||d.v!==1||typeof d!=='object')d=data&&FREE?data:blank();
  ['guess','recap','items','conf'].forEach(function(k){if(!d[k]||typeof d[k]!=='object')d[k]={};});
  data=d;
}
/* Another tab can have written since this page loaded. So read again before each change. */
function change(fn){if(!FREE)load();fn();if(!FREE)L.store.set(KEY,JSON.stringify(data));}
function today(){var d=new Date();return Math.floor((d.getTime()-d.getTimezoneOffset()*6e4)/864e5);}
function dayText(day){return new Date(day*864e5).toLocaleDateString(L.lang()==='de'?'de-AT':'en-GB',{day:'numeric',month:'long',timeZone:'UTC'});}
function againText(it){var n=it.due-today();return n>1?t('again',{n:n,d:dayText(it.due)}):t('again1',{d:dayText(it.due)});}
function isDue(it){return it&&!it.fig&&it.due<=today();}
function dueCount(){var n=0;for(var k in data.items)if(isDue(data.items[k]))n++;return n;}
/* g: 2 known, 1 partly, 0 not known. An answer before the due date moves no date, except a wrong one. */
function grade(key,g,pick){
  var it;
  change(function(){
    var now=today();
    it=data.items[key]||{s:0,n:0};
    var early=it.due>now,s=Math.min(it.s||0,STEPS.length-1);
    it.n=(it.n||0)+1;it.last=now;
    if(pick!=null)it.p=pick;
    if(g===0){it.s=0;it.due=now+1;}
    else if(!early){
      if(g===2){it.due=now+STEPS[s];it.s=Math.min(s+1,STEPS.length-1);}
      else it.due=now+(s?STEPS[s-1]:2);
    }
    data.items[key]=it;
  });
  refresh();
  return it;
}

/* ---------- small DOM helpers ---------- */
function el(tag,cls,parent,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e;}
function btn(cls,parent,text,fn){var b=el('button',cls,parent,text);b.type='button';if(fn)b.addEventListener('click',fn);return b;}
function copy(text,note){
  function fail(){
    note.textContent=t('copyFail');
    var ta=el('textarea','st-text',null);ta.readOnly=true;ta.rows=8;ta.value=text;
    note.parentNode.insertBefore(ta,note.nextSibling);ta.select();
  }
  note.hidden=false;
  var next=note.nextSibling;if(next&&next.readOnly)next.parentNode.removeChild(next);
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(text).then(function(){note.textContent=t('copied');},fail);
  else fail();
}

/* ---------- parts that follow the stored data: the link in the site bar and the record ---------- */
var watchers=[];
function refresh(){watchers.forEach(function(f){f();});}
function initDue(){
  var a=document.querySelector('.site-bar a.due');
  if(!a||FREE)return;
  watchers.push(function(){
    var n=dueCount();
    a.hidden=!n||!!document.getElementById('study-data');
    a.querySelector('b').textContent=n;
    a.setAttribute('aria-label',t('dueLabel',{n:n}));a.title=t('dueLabel',{n:n});
  });
}
function recordLine(parent){
  var p=el('p','st-record small',parent);
  watchers.push(function(){
    var parts=[];
    LEVELS.forEach(function(k){var c=data.conf[k];if(c&&c[0])parts.push(t('l_'+k)+': '+t('of',{r:c[1],n:c[0]}));});
    p.hidden=!parts.length;
    p.textContent=t('record')+' '+parts.join(' · ');
  });
  return p;
}

/* ---------- .ask: a question with one right answer ---------- */
function initAsk(box,key){
  var ol=box.querySelector('ol'),why=box.querySelector('.why'),right=(+box.getAttribute('data-right'))-1;
  if(!ol||!why||box.querySelector('.ask-opts'))return;
  var fig=box.closest('figure');
  var opts=el('div','ask-opts');opts.setAttribute('role','group');
  var pick=-1,done=false;
  var btns=[].map.call(ol.children,function(li,i){
    var b=btn('ask-opt',opts,null,function(){if(done)return;pick=i;btns.forEach(function(x,k){x.setAttribute('aria-pressed',k===i?'true':'false');});sure.hidden=false;});
    /* One <span> for the text: the button is a flex row, and a formula in the text would become a column of its own.
       On a page with German text, the span keeps the key, and theme.js changes its text with the language. */
    var s=el('span',null,b);s.innerHTML=li.innerHTML;b.setAttribute('aria-pressed','false');
    if(li.hasAttribute('data-i18n'))s.setAttribute('data-i18n',li.getAttribute('data-i18n'));
    return b;
  });
  ol.parentNode.replaceChild(opts,ol);
  var sure=el('div','ask-sure');sure.hidden=true;
  el('span',null,sure,t('sure'));
  var row=el('span','ask-row',sure);
  LEVELS.forEach(function(k){btn('ask-level',row,t('l_'+k),function(){if(pick>=0)finish(k,false);});});
  box.insertBefore(sure,why);
  var res=el('p','ask-res');res.setAttribute('role','status');res.hidden=true;
  box.insertBefore(res,why);
  var none=fig?btn('ask-none',null,t('noGuess'),function(){pick=-1;finish(null,false);}):null;
  if(none)box.insertBefore(none,why);
  why.hidden=true;
  if(fig&&!FREE)fig.classList.add('ask-wait');

  function finish(level,stored){
    done=true;
    var ok=pick===right;
    btns.forEach(function(b,k){b.disabled=true;b.setAttribute('aria-pressed',k===pick?'true':'false');b.classList.toggle('is-right',k===right);b.classList.toggle('is-wrong',k===pick&&!ok);});
    sure.hidden=true;if(none)none.hidden=true;
    res.hidden=false;res.textContent=pick<0?t('shown'):ok?t('right'):t('wrong');
    res.className='ask-res'+(pick<0?'':ok?' ok':' no');
    why.hidden=false;
    if(fig)fig.classList.remove('ask-wait');
    if(stored)return;
    if(level)change(function(){var c=data.conf[level]||[0,0];data.conf[level]=[c[0]+1,c[1]+(ok?1:0)];});
    if(fig){change(function(){data.items[key]={fig:1,p:pick};});refresh();}
    else if(pick>=0)note(grade(key,ok?2:0,pick));
  }
  function note(it){if(it&&it.due)el('p','st-next small',box,againText(it));}
  /* A question that is answered and not yet due shows its answer. A due question starts fresh. */
  var it=data.items[key];
  if(it&&(it.fig||it.due>today())){pick=it.p==null?-1:it.p;finish(null,true);if(!it.fig)note(it);}
}

/* ---------- .q: a question to answer from memory ---------- */
function initQ(d,key){
  if(d.querySelector('.q-rate'))return;
  var row=el('div','q-rate',d);
  function next(it){row.textContent='';el('span','small',row,againText(it));}
  var it=data.items[key];
  if(it&&it.due>today()){next(it);return;}
  el('span',null,row,t('knew'));
  var b=el('span','ask-row',row);
  [2,1,0].forEach(function(g){btn('ask-level',b,t('k'+g),function(){next(grade(key,g));});});
}

/* ---------- .guess: a guess before reading ---------- */
function initGuess(box,slug){
  var head=box.parentNode,q=box.querySelector('p');
  var form=el('div','guess-form',box);
  var ta=el('textarea','st-text',form);ta.rows=3;ta.placeholder=t('guessPh');
  if(q)ta.setAttribute('aria-label',q.textContent.replace(/\s+/g,' ').trim());
  var row=el('span','ask-row',form);
  function show(g){
    head.classList.remove('guess-wait');
    form.hidden=true;
    if(!g.t){box.hidden=!FREE;return;}
    var p=el('p','guess-mine',box);el('b',null,p,t('guessMine')+' ');p.appendChild(document.createTextNode(g.t));
    refresh();
  }
  btn('act',row,t('save'),function(){var v=ta.value.trim();if(!v){ta.focus();return;}var g={t:v};change(function(){data.guess[slug]=g;});show(g);});
  btn('ask-none',row,t('skip'),function(){var g={skip:1};change(function(){data.guess[slug]=g;});show(g);});
  var g=data.guess[slug];
  if(g)show(g);else if(!FREE)head.classList.add('guess-wait');
}

/* ---------- .study: the block of the section "Test yourself" ---------- */
function pageTitle(){var h=document.querySelector('main.explainer h1');return h?h.textContent.replace(/\s+/g,' ').trim():document.title;}
function pageUrl(){var c=document.querySelector('link[rel="canonical"]');return c?c.href:location.href.split(/[?#]/)[0];}
function mainPoints(){
  return [].map.call(document.querySelectorAll('main.explainer > header .short > div'),function(c){
    var h=c.querySelector('h3'),s=c.textContent.replace(/\s+/g,' ').trim(),ht=h?h.textContent.replace(/\s+/g,' ').trim():'';
    return ht?ht+': '+s.slice(ht.length).trim():s;
  });
}
function initStudy(study,slug){
  var intro=el('p','small',null,t('intro'));study.insertBefore(intro,study.firstChild);
  /* the guess of the reader, to compare it with the page */
  var back=el('div','st-box st-back');study.insertBefore(back,intro);
  watchers.push(function(){
    var g=data.guess[slug];
    back.hidden=!(g&&g.t);
    if(back.hidden||back.firstChild)return;
    el('b',null,back,t('guessBack'));el('p','guess-mine',back,g.t);el('p','small',back,t('guessCmp'));
  });

  /* explain it back */
  var recap=el('div','st-box');
  var deb=study.querySelector('.debate');
  study.insertBefore(recap,deb||null);
  el('h3',null,recap,t('recapH'));el('p',null,recap,t('recapP'));
  var ta=el('textarea','st-text',recap);ta.rows=5;ta.setAttribute('aria-label',t('recapPh'));ta.value=data.recap[slug]||'';
  ta.addEventListener('change',function(){change(function(){data.recap[slug]=ta.value;});});
  var row=el('span','ask-row',recap),pts=mainPoints();
  var list=el('div','st-points');list.hidden=true;
  if(pts.length){
    btn('act',row,t('compare'),function(){list.hidden=false;});
    el('p','small',list,t('points'));
    var ul=el('ul','plain',list);pts.forEach(function(p){el('li',null,ul,p);});
  }
  btn('ask-none',row,t('aiCopy'),function(){
    copy(L.lang()==='de'
      ?'Ich habe das Erklärstück „'+pageTitle()+'“ gelesen ('+pageUrl()+') und seine Hauptpunkte aus dem Gedächtnis aufgeschrieben.\n\nMein Text:\n'+(ta.value.trim()||'(noch leer)')+'\n\nDie Hauptpunkte der Seite:\n- '+pts.join('\n- ')+'\n\nVergleiche meinen Text mit den Hauptpunkten. Sag in wenigen Sätzen, was falsch ist und was fehlt. Schreib meinen Text nicht um. Stell mir dann eine Frage zu dem Punkt, den ich am wenigsten verstanden habe, und warte auf meine Antwort.'
      :'I read the explainer "'+pageTitle()+'" ('+pageUrl()+') and wrote its main points from memory.\n\nMy text:\n'+(ta.value.trim()||'(still empty)')+'\n\nThe main points of the page:\n- '+pts.join('\n- ')+'\n\nCompare my text with the main points. Say in a few sentences what is wrong and what is missing. Do not rewrite my text. Then ask me one question about the point that I understood least, and wait for my answer.',note);
  });
  recap.appendChild(list);
  el('p','small',recap,t('aiHint'));
  var note=el('p','st-note small',recap);note.setAttribute('role','status');note.hidden=true;

  /* a position to argue against */
  if(deb){
    var claim=deb.querySelector('q'),dn;
    btn('ask-none',deb,t('debateCopy'),function(){
      var c=claim?claim.textContent.replace(/\s+/g,' ').trim():'';
      copy(L.lang()==='de'
        ?'Ich habe das Erklärstück „'+pageTitle()+'“ gelesen ('+pageUrl()+'). Hilf mir zu prüfen, was ich verstanden habe.\n\nVertritt diese Position und verteidige sie so gut du kannst: „'+c+'“\n\nRegeln: Gib in jeder Nachricht ein Argument, in höchstens 100 Wörtern. Gib die Position nicht auf, bevor ich ein konkretes Gegenargument mit Begründung nenne. Nach fünf Runden, oder wenn ich „Stopp“ schreibe, verlässt du die Rolle: Sag, welche meiner Argumente stark und welche schwach waren, und sag, was richtig ist.'
        :'I read the explainer "'+pageTitle()+'" ('+pageUrl()+'). Help me to test what I understood.\n\nTake this position and defend it as well as you can: "'+c+'"\n\nRules: Give one argument in each message, in at most 100 words. Do not give up the position before I give a specific counter-argument with a reason. After five rounds, or when I write "stop", leave the role: say which of my arguments were strong and which were weak, and say what is correct.',dn);
    });
    el('p','small',deb,t('debateHint'));
    dn=el('p','st-note small',deb);dn.setAttribute('role','status');dn.hidden=true;
  }

  recordLine(study);
  var more=el('p','small',study),a=el('a',null,more,t('toReview'));a.href='../review/';
}

/* ---------- review page: the due questions of all pages ---------- */
function initReview(holder){
  var all=[];
  try{all=JSON.parse(document.getElementById('study-data').textContent);}catch(e){all=[];}
  var keys={};all.forEach(function(q){keys[q.slug+'#'+q.id]=1;});
  /* A question that a page no longer has would stay due for ever. */
  var stale=Object.keys(data.items).filter(function(k){return !data.items[k].fig&&!keys[k];});
  if(stale.length)change(function(){stale.forEach(function(k){delete data.items[k];});});
  var due=all.filter(function(q){return isDue(data.items[q.slug+'#'+q.id]);});
  due.sort(function(a,b){return data.items[a.slug+'#'+a.id].due-data.items[b.slug+'#'+b.id].due;});
  var state=el('p','lead',holder);state.setAttribute('role','status');
  var first=due.length;
  watchers.push(function(){
    var n=dueCount(),total=0,next=0,k;
    for(k in data.items){var it=data.items[k];if(it.fig)continue;total++;if(it.due>today()&&(!next||it.due<next))next=it.due;}
    state.textContent=!total?t('revEmpty'):n?t('revDue',{n:n}):(first?t('revDone')+' ':t('revNone')+' ')+(next?t('revNext',{d:dayText(next),n:total}):'');
  });
  due.forEach(function(q){
    var card=el('div','rev-item',holder),from=el('p','small',card);
    from.appendChild(document.createTextNode(t('from')+' '));
    var a=el('a',null,from,q.title);a.href='../'+q.slug+'/';
    var body=el('div',null,card);body.innerHTML=q.html;
    var e=body.firstElementChild;
    if(!e)return;
    if(e.classList.contains('ask'))initAsk(e,q.slug+'#'+q.id);else initQ(e,q.slug+'#'+q.id);
  });
  recordLine(holder);
  var foot=el('p','small',holder),msg;
  btn('ask-none',foot,t('wipe'),function(){
    if(!window.confirm(t('wipeAsk')))return;
    data=blank();if(!FREE)L.store.set(KEY,JSON.stringify(data));
    [].forEach.call(holder.querySelectorAll('.rev-item'),function(c){c.parentNode.removeChild(c);});
    first=0;refresh();msg.textContent=' '+t('wiped');
  });
  msg=el('span',null,foot);msg.setAttribute('role','status');
}

function init(){
  load();
  initDue();
  var main=document.querySelector('main.explainer');
  var slug=((root.getAttribute('data-src')||'').match(/^site\/([^/]+)\//)||[])[1];
  if(main&&slug){
    [].forEach.call(main.querySelectorAll('header > .guess'),function(g){initGuess(g,slug);});
    [].forEach.call(main.querySelectorAll('.ask[id]'),function(a){initAsk(a,slug+'#'+a.id);});
    [].forEach.call(main.querySelectorAll('details.q[id]'),function(d){initQ(d,slug+'#'+d.id);});
    [].forEach.call(main.querySelectorAll('.study'),function(s){initStudy(s,slug);});
  }
  var rev=document.getElementById('study-due');
  if(rev)initReview(rev);
  refresh();
}
window.LearnStudy={init:init};
})();
