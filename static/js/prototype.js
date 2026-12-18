const taskApi=(()=>{
const IMAGES=["/static/img/asset-08.jpeg", "/static/img/asset-09.jpeg", "/static/img/asset-10.jpeg", "/static/img/asset-11.jpeg", "/static/img/asset-12.jpeg", "/static/img/asset-13.jpeg", "/static/img/asset-14.jpeg", "/static/img/asset-15.jpeg"];
const tasks=[
{id:1,title:'Съёмка новой коллекции',city:'Москва',date:'12 декабря',img:0,refs:[0,4],description:'Готовим визуальную кампанию для независимого бренда одежды. Хотим передать движение, характер и свободу через выразительную журнальную съёмку.',requirements:'Съёмка в студии. Концепцию и точное время согласуем вместе с командой. Ожидаем внимательность к референсам и готовность к совместной работе.',roles:[['Фотограф',1,10000,15000,'Съёмка и обработка 15 кадров'],['Модель',2,5000,7000,'Участие в студийной съёмке'],['Визажист',1,4000,6000,'Макияж для двух образов']],author:'@studioforma',review:'4,8 · 6 отзывов'},
{id:2,title:'Beauty-история: крупный план',city:'Москва',date:'14 декабря',img:1,refs:[1,6],description:'Серия портретов для beauty-проекта. Акцент на фактуре кожи, мягком свете и естественных деталях.',requirements:'Опыт портретной съёмки приветствуется. Детали образов обсудим после выбора команды.',roles:[['Фотограф',1,8000,12000,'Портретная съёмка'],['Визажист',1,4500,6500,'Два образа']],author:'@beautylab',review:'Пока нет отзывов'},
{id:3,title:'Монохром. Тело и свет',city:'Санкт-Петербург',date:'16 декабря',img:2,refs:[2,4],description:'Экспериментальная студийная съёмка с графичным светом и минималистичными образами.',requirements:'Работа по референсам, готовность к экспериментам со светом.',roles:[['Модель',1,6000,9000,'Студийная съёмка'],['Стилист',1,5000,8000,'Подбор образов']],author:'@monochrome',review:'5,0 · 3 отзыва'},
{id:4,title:'Кампания для украшений',city:'Москва',date:'18 декабря',img:3,refs:[3,6],description:'Лаконичная рекламная история об украшениях, деталях и выразительных жестах.',requirements:'Коммерческая съёмка в студии; детали использования материалов обсудим в чате.',roles:[['Модель',1,7000,10000,'Съёмка украшений'],['Фотограф',1,12000,18000,'Съёмка и обработка']],author:'@atelier',review:'4,9 · 8 отзывов'},
{id:5,title:'Портреты в движении',city:'Санкт-Петербург',date:'19 декабря',img:4,refs:[4,0],description:'Ищем команду для динамичной серии модных портретов.',requirements:'Пластика и работа с движением. Съёмка в студии.',roles:[['Модель',1,4500,7000,'Портретная серия'],['Стилист',1,4000,6000,'Подбор одежды']],author:'@motion',review:'Пока нет отзывов'},
{id:6,title:'Студия для творческой съёмки',city:'Москва',date:'20 декабря',img:5,refs:[5,7],description:'Ищем светлое пространство с оборудованием для съёмки небольшой коллекции.',requirements:'Нужен зал с циклорамой и импульсным светом. Время аренды согласуем.',roles:[['Фотостудия',1,5000,8000,'Аренда студии']],author:'@framehouse',review:'4,7 · 4 отзыва'}];
const fmt=n=>n.toLocaleString('ru-RU');const range=(a,b)=>`${fmt(a)}–${fmt(b)} ₽`;const $=id=>document.getElementById(id);let selectedTask=null,authLogin=false,authContext='';
for(const c of ['Фотограф','Модель','Стилист','Визажист','Фотостудия']) $('category').add(new Option(c,c));for(const c of [...new Set(tasks.map(t=>t.city))]) $('city').add(new Option(c,c));
function filtered(){const q=$('search').value.toLowerCase().trim(),cat=$('category').value,city=$('city').value;let ts=tasks.filter(t=>(!q||(t.title+' '+t.description+' '+t.roles.map(r=>r[0]).join(' ')).toLowerCase().includes(q))&&(!cat||t.roles.some(r=>r[0]===cat))&&(!city||t.city===city));if($('sort').value==='budget')ts.sort((a,b)=>Math.max(...b.roles.filter(r=>!cat||r[0]===cat).map(r=>r[3]))-Math.max(...a.roles.filter(r=>!cat||r[0]===cat).map(r=>r[3])));return ts}
function render(){const ts=filtered(),cat=$('category').value;$('count').textContent=`Найдено заданий: ${ts.length}`;$('cards').innerHTML=ts.map(t=>{const rr=t.roles.filter(r=>!cat||r[0]===cat);return `<a class="task" href="#task-${t.id}"><div class="cover"><img src="${IMAGES[t.img]}" alt="Визуальный референс задания" style="object-position:center 38%"><span class="index">/ 0${t.id}</span></div><div class="meta"><span>${t.city}</span><span>${t.date}</span></div><h2>${t.title}</h2><div class="tags">${t.roles.map(r=>`<span class="tag">${r[0]}${r[1]>1?' ×'+r[1]:''}</span>`).join('')}</div><div class="cardfoot"><span class="money">${rr.reduce((sum,r)=>sum+r[1],0)} свободных мест</span><span class="arrow" aria-label="Подробнее">↗</span></div></a>`}).join('')||'<div class="empty">Ничего не найдено. Попробуйте изменить параметры поиска.</div>'}
for(const id of ['search','category','city','sort']) $(id).addEventListener(id==='search'?'input':'change',render);$('reset').onclick=()=>{for(const id of ['search','category','city'])$(id).value='';$('sort').value='new';render()};
function showTask(t){const responseIndex = ownResponseIndex(t.id);selectedTask=t;$('catalog').classList.add('hidden');$('detail').classList.remove('hidden');$('detail').innerHTML=`<div class="crumb"><button onclick="location.hash='tasks'">← Все задания</button> / ${t.title}</div><div class="detailhead"><div><div class="eyebrow">Открыто для откликов / 0${t.id}</div><h1>${t.title}</h1><p>${t.description}</p><div class="detailmeta"><div><span>Город</span>${t.city}</div><div><span>Дата съёмки</span>${t.date}</div><div><span>Свободных мест</span>${t.roles.reduce((a,r)=>a+r[1],0)}</div></div></div><div class="detailimage"><img src="${IMAGES[t.img]}" alt="Референс концепции"></div></div><div class="detailbody"><div><div class="section"><h2>О задании</h2><p>${t.requirements}</p></div><div class="section"><h2>Визуальная концепция</h2><div class="reference">${t.refs.map(i=>`<img src="${IMAGES[i]}" alt="Референс проекта">`).join('')}</div></div><div class="section"><h2>Организатор</h2><div class="author"><div class="avatar">${t.author[1].toUpperCase()}</div><div><strong>${t.author}</strong><small>${t.review}</small></div></div></div></div><aside class="rolebox"><div class="eyebrow">Открытые позиции</div><h2>Кого ищем</h2>${responseIndex >= 0
  ? `<p>Вы уже откликнулись на это задание.</p><a class="primary" href="${responseHref(responseIndex)}">Посмотреть отклик</a>`
  : `<p>Выберите свою специальность, чтобы откликнуться на задание.</p>${t.roles.map((r,i)=>`<label class="role"><input type="radio" name="position" value="${i}" ${((t.roles.some(x=>x[0]===$('category').value)?r[0]===$('category').value:i===0))?'checked':''}><span><strong>${r[0]}</strong><small>${r[1]} ${r[1]===1?'место':'места'} · ${r[4]}</small></span></label>`).join('')}${canUse('creator')?'<button class="primary" id="apply">Откликнуться</button>':'<a class="outline" href="#profile">Перейти в режим креатора</a>'}<p class="note">Детали можно обсудить с организатором после выбора кандидата. ${account?'Отклики доступны в режиме креатора.':'Для отклика необходим аккаунт.'}</p>`}</aside></div>`;if($('apply'))$('apply').onclick=()=>{const r=t.roles[Number(document.querySelector('input[name=position]:checked').value)];startApply(t,r)}}

return {tasks,images:IMAGES,render,showTask};})();
const creatorApi=(()=>{
const IMAGES=["/static/img/asset-16.jpeg", "/static/img/asset-17.jpeg", "/static/img/asset-18.jpeg", "/static/img/asset-19.jpeg", "/static/img/asset-20.jpeg", "/static/img/asset-21.jpeg", "/static/img/asset-22.jpeg", "/static/img/asset-23.jpeg", "/static/img/asset-24.jpeg", "/static/img/asset-25.jpeg", "/static/img/asset-26.jpeg", "/static/img/asset-27.jpeg"];
const creators=[
{id:1,name:'Анна Морозова',nick:'@annamoro',category:'Фотограф',city:'Москва',rating:4.9,count:12,img:0,works:[[0,'Свет и силуэт'],[2,'Монохром'],[1,'Красота в деталях']],description:'Снимаю fashion, beauty и портреты. Люблю лаконичные композиции, выразительный свет и истории, которые раскрывают характер человека. Помогаю перевести визуальную идею в цельную серию кадров.',services:[['Студийная съёмка с обработкой',4000,6000,'Фотосъёмка; количество обработанных кадров и срок передачи согласуем заранее.'],['Съёмка без обработки',2500,3500,'Работа со светом и исходными кадрами.']],review:'Очень внимательно отнеслась к концепции, помогла с референсами и передала результат в срок.'},
{id:2,name:'София Орлова',nick:'@sofia.orl',category:'Модель',city:'Москва',rating:4.8,count:8,img:3,works:[[3,'Движение'],[4,'Графика тела'],[5,'Beauty-портрет']],description:'Работаю с fashion- и beauty-съёмками, лукбуками и творческими концепциями. Свободно чувствую себя в кадре и открыта к новым образам.',services:[['Fashion-съёмка',3000,5000,'Студийная или выездная съёмка.'],['Beauty-съёмка',3500,5500,'Портреты и рекламные кампании.']],review:'Быстро поняла задачу и отлично работала с командой.'},
{id:3,name:'Екатерина Волкова',nick:'@katya.look',category:'Стилист',city:'Санкт-Петербург',rating:5,count:6,img:6,works:[[6,'Акцент на деталях'],[7,'Линии и форма'],[11,'Fashion-концепция']],description:'Создаю образы для коммерческих и редакционных съёмок. Работаю с одеждой, аксессуарами и визуальной концепцией.',services:[['Стилизация съёмки',3500,6000,'Подбор образов и сопровождение съёмки.'],['Подготовка образов',2500,4000,'Подбор одежды и аксессуаров.']],review:'Образы получились именно такими, как мы представляли.'},
{id:4,name:'Мария Белова',nick:'@maria.beauty',category:'Визажист',city:'Москва',rating:4.7,count:9,img:8,works:[[8,'Чистая красота'],[1,'Фактура'],[5,'Глубокий цвет']],description:'Макияж для фото и видео: от естественного образа до выразительных редакционных акцентов. Учитываю свет, настроение и особенности съёмки.',services:[['Макияж для съёмки',2500,4000,'Подготовка образа и сопровождение.'],['Креативный макияж',3500,5000,'Сложные образы по референсам.']],review:'Прекрасная работа с кожей и внимательность к деталям.'},
{id:5,name:'Frame Studio',nick:'@frame.studio',category:'Фотостудия',city:'Москва',rating:4.9,count:15,img:9,works:[[9,'Основной зал'],[0,'Пример постановки света']],description:'Пространство для фото- и видеосъёмок. Светлые залы, циклорама, профессиональное оборудование и возможность менять схему света.',services:[['Аренда основного зала',1800,3000,'Оборудование и условия уточняются при согласовании.'],['Аренда с ассистентом',3000,4500,'Помощь с постановкой света.']],review:'Удобная студия и всё необходимое для съёмки.'},
{id:6,name:'Марк Соколов',nick:'@mark.frame',category:'Фотограф',city:'Санкт-Петербург',rating:null,count:0,img:11,works:[[11,'Редакционная серия'],[4,'Движение и свет'],[7,'Портрет']],description:'Работаю с портретной и имиджевой фотографией. Исследую движение, цвет и необычные ракурсы.',services:[['Портретная съёмка',3000,4500,'Съёмка с обработкой по согласованному заданию.']],review:''}];
const $=id=>document.getElementById(({catalog:'creatorsCatalog',detail:'creatorDetail'})[id]||'c_'+id),fmt=n=>n.toLocaleString('ru-RU'),range=(a,b)=>`${fmt(a)}–${fmt(b)} ₽ / ч`,min=c=>Math.min(...c.services.map(s=>s[1])),max=c=>Math.max(...c.services.map(s=>s[2])),rate=c=>c.rating===null?'Пока нет оценок':`★ ${c.rating.toFixed(1).replace('.',',')} · ${c.count} отзыв. `;let authLogin=false,authCreate=false;
for(const c of ['Фотограф','Модель','Стилист','Визажист','Фотостудия']) $('category').add(new Option(c,c));for(const c of [...new Set(creators.map(t=>t.city))]) $('city').add(new Option(c,c));
function filtered(){const q=$('search').value.toLowerCase().trim(),cat=$('category').value,city=$('city').value,price=Number($('price').value),rating=Number($('rating').value);let cs=creators.filter(c=>(!q||(c.name+' '+c.nick).toLowerCase().includes(q))&&(!cat||c.category===cat)&&(!city||c.city===city)&&(!price||c.services.some(s=>s[1]<=price))&&(!rating||(c.rating!==null&&c.rating>=rating)));if($('sort').value==='rating')cs.sort((a,b)=>(b.rating??-1)-(a.rating??-1));if($('sort').value==='price')cs.sort((a,b)=>min(a)-min(b));return cs}
function render(){const cs=filtered();$('count').textContent=`Найдено креаторов: ${cs.length}`;$('cards').innerHTML=cs.map(c=>`<a class="task" href="#creator-${c.id}"><div class="cover"><img src="${IMAGES[c.img]}" alt="Демонстрационный референс портфолио"><span class="index">/ 0${c.id}</span></div><div class="meta"><span>${c.category} · ${c.city}</span><span class="rating">${c.rating===null?'Нет оценок':'★ '+c.rating.toFixed(1).replace('.',',')}</span></div><div class="creatorname"><h2>${c.name}</h2></div><div class="profileid">${c.nick} · ${c.count?c.count+' отзыв.':'Пока нет отзывов'}</div><div class="cardfoot"><span class="money">от ${fmt(min(c))} ₽ / ч</span><span class="arrow" aria-label="Смотреть профиль">↗</span></div></a>`).join('')||'<div class="empty">Ничего не найдено. Попробуйте изменить параметры поиска.</div>'}
for(const id of ['search','category','city','price','rating','sort']) $(id).addEventListener(id==='search'?'input':'change',render);$('reset').onclick=()=>{for(const id of ['search','category','city','price','rating'])$(id).value='';$('sort').value='new';render()};
function sampleCreator(){
  return {name:'Анна Морозова',category:'Фотограф',specialty:'ретушёр',city:'Москва',avatar:creatorApi.images[5],sample:true,
    bio:'Работаю с fashion-брендами и творческими командами. Исследую свет, фактуру и человеческую индивидуальность через фотографию.',
    offers:[['Fashion-съёмка','от 8 000 ₽','Съёмка для брендов, лукбуков и журналов.'],['Индивидуальная съёмка','от 5 000 ₽','Портретная и творческая фотография.'],['Ретушь','от 500 ₽ / кадр','Обработка портретных и коммерческих фотографий.']],
    terms:['Коммерческие проекты','Творческие проекты / TFP','Удалённое сотрудничество'],
    projects:['Свет и силуэт','Между строк','Тишина формы','В движении'].map((title,i)=>({id:i+1,title,role:'Фотограф',year:'2026',team:[[3,2],[4,2],[3,2],[2]][i],about:['Исследование пластики тела, света и формы через серию fashion-портретов.','Бьюти-серия о том, как свет меняет восприятие лица.','Серия портретов о силуэте и форме одежды.','Исследование движения через цвет и жест.'][i],genre:['Фотография','Beauty-съёмка','Fashion editorial','Творческий проект'][i],contribution:['Поставила свет, сняла портреты и обработала серию в монохроме.','Сняла и отретушировала крупные планы.','Подобрала ракурсы и выстроила композицию портретов.','Сняла серию в движении и выполнила цветокоррекцию.'][i],photos:[[0,2,1],[7,1,5],[4,3,0],[8,3,4]][i].map(image=>({image}))}))};
}
function creatorSheet(p,own,action,projects){
 const esc=safe, key=own?'self':'c', base=own?'#work-own-':'#work-demo-';
 const tabs=['Портфолио','Услуги','Отзывы'];
 const count=p.sample?8:p.count||0, avg=p.sample?4.9:p.rating;
 const num=count+' '+(count===1?'отзыв':count>=2&&count<=4?'отзыва':'отзывов');
 const offers=own?p.offers||[]:p.services.map(([name,lo,hi,desc])=>[name,range(lo,hi),desc]);
 const menu=(type,i)=>own?`<button class="cp-dot" aria-label="Редактировать: ${type==='work'?'работа':'услуга'} ${i+1}" onclick="cpEdit('${type}',${i})">•••</button>`:'';
 const cards=projects.map((w,i)=>`<div><a href="${base+w.id}"><img src="${esc(w.photos[0])}" alt="${esc(w.title)}"></a><div class="cp-row"><a href="${base+w.id}"><b>${esc(w.title)}</b></a>${menu('work',i)}</div><span>${esc(w.genre||w.role)}</span></div>`).join('');
 const demos=p.sample?[['Мария Соколова','Стилист',1,'Анна отлично чувствует концепцию съёмки и умеет работать в команде. С удовольствием поработаю вместе снова.'],['Александр Волков','Креативный продюсер',3,'Прекрасное понимание задачи, самостоятельность и отличный результат.'],['Дарья Смирнова','Модель',2,'Очень комфортная атмосфера на съёмке и внимательное отношение к деталям.']]:p.review?[['Демонстрационный отзыв','',projects[0]?.id,p.review]]:[];
 const fours=Math.round((5-avg)*count);
 const bars=avg?[count-fours,fours,0,0,0]:[0,0,0,0,0];
 return `<article class="cp">
 <div class="cp-head">
 ${p.image?`<img class="cp-photo" ${p.sample&&p.image===creatorApi.images[5]?'style="filter:grayscale(1)"':''} src="${esc(p.image)}" alt="${esc(p.name)}">`:`<div class="cp-photo">${esc((p.name||p.nick.replace('@','')).slice(0,1).toUpperCase())}</div>`}
 <div class="cp-id cp-row"><span>${esc(p.nick)}</span>${action}</div>
 <h1>${esc(p.name||p.nick)}</h1>
 <div class="cp-meta"><em>${esc([p.category,p.specialty].filter(Boolean).join(', '))}</em>
 <div>${esc(p.city)} <button onclick="cpTab(this,2)">${avg?'★ '+avg.toFixed(1):'Пока нет оценок'}</button> ${num}</div></div>
 <div class="cp-bio">${esc(p.description)}${p.experience?`<div>Опыт · ${esc(p.experience)}</div>`:''}</div></div>
 <nav class="cp-tabs" aria-label="Разделы профиля">${tabs.map((t,i)=>`<button aria-pressed="${i===0}" onclick="cpTab(this,${i})">${t}</button>`).join('')}</nav>
 <section id="${key}_portfolio"><h2>Портфолио</h2><div class="cp-grid">
 ${own?'<a class="cp-add" href="#work-new"><strong>＋</strong>Добавить работу</a>':''}
 ${cards||(!own?(p.works||[]).map(([i,t])=>`<div><img src="${IMAGES[i]}" alt=""><b>${esc(t)}</b></div>`).join(''):'')}</div>
 ${p.portfolio?`<a class="outline project-external" href="${esc(p.portfolio)}" target="_blank" rel="noopener noreferrer">Открыть портфолио ↗</a>`:''}</section>
 <section id="${key}_services" hidden><div class="cp-row"><h2>Услуги</h2>${own?'<button class="outline" onclick="cpEdit(\'offer\',-1)">+ Добавить услугу</button>':''}</div>
 ${own&&p.services?`<div class="cp-card cp-bio">${esc(p.services)} <a href="#profile-edit">Редактировать</a></div>`:''}
 ${offers.map(([name,price,desc],i)=>`<div class="cp-card"><div class="cp-row"><b>${esc(name)}</b>${menu('offer',i)}</div><strong>${esc(price)}</strong>${esc(desc)}</div>`).join('')}
 ${own?'':`<h3>Условия сотрудничества</h3><p>Окончательные условия согласуются с исполнителем после выбора.</p>${canUse('customer')?'<button class="primary" onclick="startCreate()">Создать задание</button>':'<a class="outline" href="#profile-edit-type">Перейти в режим заказчика</a>'}`}
 </section>
 <section id="${key}_reviews" hidden><h2>Отзывы</h2>
 <div class="cp-rating"><div><strong>${avg?avg.toFixed(1):'—'}</strong><em>${avg?'★★★★★':'☆☆☆☆☆'}</em><span>${num}</span></div><div>${bars.map((n,i)=>`<div class="cp-bar">${5-i} ★<i><u style="width:${100*n/(count||1)}%"></u></i>${n}</div>`).join('')}</div></div>
 ${demos.map(([who,role,id,body])=>{const w=projects.find(a=>a.id===id);return `<div class="cp-review"><div class="cp-row"><div class="cp-author"><i>${esc(who[0])}</i><div><b>${esc(who)}</b><span>${esc(role)}</span></div></div><em>★★★★★</em></div>${w?`<a href="${base+w.id}">Проект: ${esc(w.title)} ↗</a>`:''}<div>${esc(body)}</div></div>`}).join('')||'<p>Пока нет отзывов.</p>'}
 </section></article>`;
}
function profileCard(person, {own = false, creator = true, action = '', projects = []} = {}) {
  if(creator)return creatorSheet(person,own,action,projects);
  const {id, name, nick, category, city, description, experience, image, imageAlt, portfolio, works, services, review} = person;
  const prefix = own ? 'self' : 'c';
  const hash = own ? '#profile' : '#creator-' + id;
  const sections = creator ? [['portfolio', 'Портфолио'], ['services', 'Услуги'], ['reviews', 'Отзывы']] : [['reviews', 'Отзывы']];
  const rating = rate(person);
  return `
    <div class="profilehero${image ? '' : ' profilehero-text'}">
      <div>
        <div class="eyebrow">${creator ? 'Креатор' : 'Заказчик'}${id ? ' / 0' + id : ''}</div>
        <h1>${safe(name || nick)}</h1>
        ${name ? `<div class="profileid">${safe(nick)}</div>` : ''}
        <div class="profileheadmeta">
          ${category || city ? `<span>${[category, city].filter(Boolean).map(safe).join(' · ')}</span>` : ''}
          <span class="rating">${rating}</span>
        </div>
        ${description ? `<p class="profile-copy">${safe(description)}</p>` : ''}
        ${action}
      </div>
      ${image ? `<div class="detailimage${own ? ' profile-avatar-image' : ''}"><img src="${safe(image)}" alt="${safe(imageAlt)}"></div>` : ''}
    </div>
    <nav class="profiletabs" aria-label="Разделы профиля">
      ${sections.map(([key, title]) => `<a href="${hash}" onclick="creatorJump(event,'${prefix}_${key}')">${title}</a>`).join('')}
    </nav>
    <div class="profilebody${creator ? '' : ' profilebody-single'}">
      <div>
        ${experience ? `<section class="section"><h2>Опыт</h2><p class="profile-copy">${safe(experience)}</p></section>` : ''}
        ${creator ? `<section class="section" id="${prefix}_portfolio">
          <div class="project-portfolio-heading"><h2>Портфолио</h2>
            ${own ? '<a class="outline" href="#work-new">Добавить работу</a>' : ''}
          </div>
          ${projects.length
            ? `<div class="works">${projects.map(project => projectCard(project, !own)).join('')}</div>`
            : works?.length
              ? `<div class="works">${works.map(([img, caption]) => `<figure class="work"><img src="${IMAGES[img]}" alt="Демонстрационный визуальный референс"><figcaption>${safe(caption)}</figcaption></figure>`).join('')}</div>`
              : portfolio ? '' : '<p>Работы пока не добавлены.</p>'}
          ${portfolio ? `<a class="outline project-external" href="${safe(portfolio)}" target="_blank" rel="noopener noreferrer">Открыть портфолио ↗</a>` : ''}
        </section>` : ''}
        <section class="section" id="${prefix}_reviews">
          <h2>Отзывы</h2>
          ${review ? `<p>${rating}</p><div class="review"><strong>Демонстрационный отзыв</strong><p>${safe(review)}</p><small>Пример содержания отзыва о сотрудничестве</small></div>` : '<p>Пока нет отзывов.</p>'}
        </section>
      </div>
      ${creator ? `<aside class="rolebox" id="${prefix}_services">
        <div class="eyebrow">Условия сотрудничества</div><h2>Услуги</h2>
        ${Array.isArray(services)
          ? `<p>Предварительная стоимость за час работы.</p>${services.map(([title, low, high, details]) => `<div class="service"><strong>${safe(title)}</strong><p>${safe(details)}</p><span class="money">${range(low, high)}</span></div>`).join('')}
            ${canUse('customer') ? '<button class="primary" onclick="startCreate()">Создать задание</button>' : '<a class="outline" href="#profile-edit-type">Перейти в режим заказчика</a>'}
            <p class="note">Окончательные условия согласуются с исполнителем после выбора.</p>`
          : services ? `<p class="profile-copy">${safe(services)}</p>` : '<p>Услуги пока не добавлены.</p>'}
      </aside>` : ''}
    </div>`;
}
function showCreator(c) {
  $('detail').innerHTML = `<div class="crumb"><button onclick="location.hash='creators'">← Все креаторы</button> / ${safe(c.name)}</div>`
    + profileCard({...c, image: IMAGES[c.img], imageAlt: 'Демонстрационный референс работ'}, {
      projects: colleagueProjects.filter(project => project.creatorId === c.id),
      action: canUse('customer') ? '<button class="primary" onclick="startCreate()">+ Создать задание</button>' : ''
    });
}
window.creatorJump = function(event, id) {
  event.preventDefault();
  document.getElementById(id).scrollIntoView({behavior: 'smooth', block: 'start'});
};

return {sampleCreator, creators, images: IMAGES, render, showCreator, profileCard};})();
const el=id=>document.getElementById(id), go=h=>{if(location.hash==='#'+h)route();else location.hash=h};const safe=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const categories=['Фотограф','Модель','Стилист','Визажист','Фотостудия'];const modeNames = {creator: 'Режим креатора', customer: 'Режим заказчика'};
const actionModes = {apply: 'creator', create: 'customer'};
const demoKey = 'kadry-prototype-v2';
let account = null, pending = null, profileIntent = null, loginMode = false;
let applications = [], published = [], notice = '', applyContext = null, demoSaved = null;

function restoreDemo() {
  const savedAccount = demoSaved.account;
  account = {
    ...savedAccount,
    mode: Object.hasOwn(modeNames, savedAccount.mode) ? savedAccount.mode : savedAccount.category ? 'creator' : 'customer',
    creator: savedAccount.creator || {
      category: savedAccount.category || '', city: savedAccount.city || '', bio: savedAccount.description || ''
    },
    customer: savedAccount.customer || {}
  };
  applications = demoSaved.applications || [];
  published = demoSaved.published || [];
}
try {
  demoSaved = JSON.parse(sessionStorage.getItem(demoKey) || 'null');
  if (demoSaved?.active && demoSaved.account) restoreDemo();
} catch {}

function saveDemo(active = true) {
  if (account) demoSaved = {account, applications, published, active};
  try {
    sessionStorage.setItem(demoKey, JSON.stringify(demoSaved));
    return true;
  } catch { return false; }
}
function canUse(mode) { return !account || account.mode === mode; }
const money = n => Number(n).toLocaleString('ru-RU');
const opts = () => categories.map(c => `<option>${c}</option>`).join('');
const icons={messages:'<path d="M4 4h16v13H9l-5 4z"/>',notifications:'<path d="M5 17h14l-2-3V9a5 5 0 0 0-10 0v5zM10 20h4"/>',profile:'<circle cx="12" cy="8" r="3.5"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>'};
function nav(){el('catalogCreate').classList.toggle('hidden',!canUse('customer'));el('brand').href=account?'#home':'#welcome';el('mainnav').innerHTML=account?Object.entries(icons).map(([k,v])=>`<button class="iconbtn" title="${({messages:'Сообщения',notifications:'Уведомления',profile:'Профиль'})[k]}" aria-label="${({messages:'Сообщения',notifications:'Уведомления',profile:'Профиль'})[k]}" onclick="go('${k}')"><svg viewBox="0 0 24 24">${v}</svg></button>`).join(''):'<div class="nav-left"><a href="#creators" data-catalog="creators">Креаторы</a><a href="#tasks" data-catalog="tasks">Заказчики</a><button class="plain-link" onclick="showAbout()">О платформе</button></div><div class="nav-right"><button class="plain-link" onclick="authorize({type:\'home\'},true)">Войти</button><button class="plain-link" onclick="authorize({type:\'home\'})">Создать аккаунт ↗</button></div>';if(!account){const h=location.hash.slice(1);const active=h==='creators'||/^creator-\d+$/.test(h)?'creators':h==='tasks'||h==='catalog'||/^task-\d+$/.test(h)?'tasks':null;if(active){const a=el('mainnav').querySelector('[data-catalog="'+active+'"]');a.classList.add('current');a.setAttribute('aria-current','page')}}}
function authorize(intent, login = false) {
  if (account) { resume(intent); return; }
  pending = intent;
  loginMode = login;
  el('authMode').value = actionModes[intent.type] || 'creator';
  authRender();
  el('auth').showModal();
}
function authRender() {
  el('authTitle').textContent = loginMode ? 'Войти в аккаунт' : 'Ваше творческое пространство.';
  el('authText').textContent = loginMode
    ? 'Войдите, чтобы продолжить работу в своём профиле.'
    : 'Выберите режим, с которого хотите начать. После регистрации вы откроете свой профиль.';
  for (const id of ['nickLabel', 'authModeLabel']) el(id).classList.toggle('hidden', loginMode);
  el('nickname').required = !loginMode;
  el('authMode').disabled = loginMode;
  el('authSubmit').textContent = loginMode ? 'Войти' : 'Создать аккаунт';
  el('switchAuth').textContent = loginMode ? 'Нет аккаунта? Зарегистрироваться' : 'Уже есть аккаунт? Войти';
}
el('switchAuth').onclick = () => { loginMode = !loginMode; authRender(); };
el('authForm').onsubmit = event => {
  event.preventDefault();
  const intent = pending;
  if (loginMode && demoSaved?.account) {
    restoreDemo();
  } else {
    account = {
      nick: loginMode ? 'anna.morozova' : el('nickname').value,
      mode: loginMode ? actionModes[intent?.type] || 'creator' : el('authMode').value,
      creator: loginMode ? creatorApi.sampleCreator() : {},
      customer: loginMode ? {demoCustomer:true,name:'Анна Морозова',city:'Москва',company:'FORMA Studio',bio:'Создаю визуальные проекты для fashion-брендов. Собираю творческие команды для рекламных съёмок, кампейнов и editorial-проектов.'} : {}
    };
    applications = [];
    published = [];
  }
  pending = null;
  saveDemo();
  el('auth').close();
  el('authForm').reset();
  if (loginMode) resume(intent);
  else {
    profileIntent = actionModes[intent?.type] ? intent : null;
    go('profile');
  }
};
function resume(intent) {
  const mode = actionModes[intent?.type];
  if (!mode) { go('home'); return; }
  if (account.mode !== mode) {
    profileIntent = intent;
    go('profile');
    return;
  }
  if (intent.type === 'apply') {
    applyContext = intent;
    go('apply');
  } else go('create');
}
function startCreate() { authorize({type: 'create'}); }
function responseHref(index, demo = false) {
  return `#application-${demo ? 'demo-' : ''}${index}`;
}
function ownResponseIndex(taskId) {
  return account?.mode === 'creator' ? applications.findLastIndex(application => application.taskId === taskId) : -1;
}
function startApply(task, role) {
  if (published.some(p => p.id === task.id)) {
    alert('Это ваше задание. Управляйте им в разделе «Мои задания».');
    return;
  }
  const responseIndex = ownResponseIndex(task.id);
  if (responseIndex >= 0) {
    go(responseHref(responseIndex).slice(1));
    return;
  }
  authorize({type: 'apply', task, role});
}
function title(k,t,p=''){return `<div class="eyebrow">${k}</div><h1>${t}</h1>${p?`<p class="lede">${p}</p>`:''}`}
function setView(s){el('workspace').innerHTML=s}
const landingAssets={"eyes": "/static/img/asset-28.jpeg", "studio": "/static/img/asset-29.jpeg", "hand": "/static/img/asset-30.jpeg", "makeup": "/static/img/asset-14.jpeg", "model": "/static/img/asset-20.jpeg", "photo": "/static/img/asset-18.jpeg", "studio2": "/static/img/asset-25.jpeg", "final": "/static/img/asset-35.jpeg"};
const logoAsset='/static/img/asset-36.png';
function welcome(){const A=landingAssets;el('welcome').innerHTML=`
<div class="ai-welcome">
  <section class="ai-hero" aria-labelledby="ai-hero-title">
    <img class="ai-hero-portrait" src="/static/img/asset-37.webp" alt="Журнальный портрет с акцентом на глаза">
    <img class="ai-hero-logo" src="/static/img/asset-38.svg" alt="кадры.">
    <div class="ai-hero-copy">
      <h1 id="ai-hero-title">Место, где идеи<br>находят <em>своих людей.</em></h1>
      <p>Платформа для творческого сотрудничества. Находите фотографов, моделей, стилистов, визажистов и фотостудии, собирайте команды и воплощайте свои идеи в жизнь.</p>
      <div class="ai-hero-actions"><a href="#tasks">Смотреть задания ↗</a><a href="#creators">Смотреть креаторов ↗</a></div>
    </div>
  </section>
  <div class="ai-spread">
    <section class="ai-benefits" id="landing-about" aria-labelledby="ai-benefits-title">
      <h2 id="ai-benefits-title">Всё для творческого<br>сотрудничества.</h2>
      <div class="ai-benefits-grid">
        <a class="ai-benefit-card ai-benefit-teams" href="#creators">
          <h3>Собирайте команды</h3>
          <p>Объединяйтесь для реализации идей любого масштаба.</p>
        </a>
        <a class="ai-benefit-card ai-benefit-tasks" href="#create" onclick="event.preventDefault();startCreate()">
          <h3>Публикуйте задания</h3>
          <p>Рассказывайте о своих идеях и получайте отклики от подходящих специалистов.</p>
        </a>
        <img class="ai-spread-photo" src="/static/img/asset-39.jpeg" alt="Модель в чёрном образе на синем студийном фоне" width="736" height="981" loading="lazy">
        <a class="ai-benefit-card ai-benefit-creators" href="#creators">
          <h3>Находите<br>специалистов</h3>
          <p>Ищите фотографов, моделей, стилистов, визажистов и фотостудии.</p>
        </a>
      </div>
    </section>
    <section class="ai-choice" aria-labelledby="ai-choice-title">
      <h2 id="ai-choice-title">Что вы<br>хотите<br>сделать?</h2>
      <div class="ai-choice-actions">
        <a href="#creators">Посмотреть креаторов</a>
        <a href="#tasks">Посмотреть задания</a>
      </div>
    </section>
  </div>
</div>
<section class="landing-people people-stack" aria-labelledby="people-title">
<h2 id="people-title"><span>Люди, с<br>которыми</span> <span>можно<br>создавать</span></h2>
<div class="people-deck">${[[4,'makeup'],[2,'model'],[1,'photo'],[5,'studio2']].map(([id,key])=>{
 const c=creatorApi.creators.find(c=>c.id===id);
 return `<a class="people-sheet" href="#creator-${id}">
 <span class="people-photo" data-creator="${id}"><img src="${A[key]}" alt=""></span>
 <div><strong>${safe(c.name)}</strong><small>${safe(c.category)} · ${safe(c.city)}</small>
 <span class="people-caption">${safe(c.description.split('.').slice(id===1?1:0,id===1||id===5?2:1).join('.'))}.</span>
 <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 20L20 4M5 4H20V19"/></svg></div></a>`;
}).join('')}</div>
<a class="people-all" href="#creators">Смотреть всех специалистов <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"><path d="M2 10L10 2M3 2H10V9"/></svg></a></section>

<section class="kd-steps" aria-label="Этапы работы">

<div class="kd-row"><i>01</i><div><h3>Найдите друг друга</h3><p>Выберите специалиста для своей команды или найдите интересное задание.</p></div><a href="#creators">Начать</a></div>
<div class="kd-row"><i>02</i><div><h3>Обсудите детали</h3><p>Откройте задание и согласуйте с командой сроки, роли и условия съёмки.</p></div><a href="#tasks">Начать</a></div>
<div class="kd-row"><i>03</i><div><h3>Создайте проект</h3><p>Воплотите идею вместе и добавьте готовую работу в портфолио.</p></div><button onclick="document.getElementById('kd-signup').scrollIntoView({behavior:'smooth',block:'center'});document.getElementById('kdNick').focus({preventScroll:true})">Начать</button></div>
</section>
<section class="kd-join" aria-label="Регистрация">
<div class="kd-visual"><img src="${A.final}" alt=""><h2>Ваш следующий<br>проект начинается<br>здесь</h2></div>
<form id="kd-signup" onsubmit="registerFromWelcome(event)" autocomplete="off">
<h2>Зарегистрироваться</h2>
<p>Присоединяйтесь к творческому сообществу «Кадров».</p>
<label>Имя пользователя<input id="kdNick" required placeholder="Ваш никнейм" pattern="[A-Za-z0-9_.\\-]+" title="Латинские буквы, цифры, точка, дефис или подчёркивание"></label>
<div class="kd-pair">
<label>Электронная почта<input id="kdEmail" type="email" placeholder="name@example.com" required></label>
<label>Ваша роль<select id="kdMode"><option value="creator">Креатор</option><option value="customer">Заказчик</option></select></label>
</div>
<label>Пароль<input id="kdPass" type="password" minlength="6" required placeholder="От 6 символов" autocomplete="new-password"></label>
<small>Деморежим. Используйте тестовые данные. Почта и пароль не сохраняются.</small>
<button>Создать аккаунт <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"><path d="M2 10L10 2M3 2H10V9"/></svg></button>
</form>
</section>`}
function registerFromWelcome(event){
 event.preventDefault();
 pending={type:'home'};loginMode=false;authRender();
 el('nickname').value=el('kdNick').value;
 el('authMode').value=el('kdMode').value;
 el('email').value=el('kdEmail').value;
 el('authForm').querySelector('[type=password]').value=el('kdPass').value;
 el('authForm').requestSubmit();
 event.target.reset();
}
function showAbout(){if(account){el('aboutInfo').showModal();return}if(location.hash!=='#welcome' && location.hash!==''){go('welcome');setTimeout(()=>el('landing-about')?.scrollIntoView({behavior:'smooth'}),100)}else el('landing-about')?.scrollIntoView({behavior:'smooth'})}
const colleagueProjects = [
  {id: 1, creatorId: 1, title: 'Свет и силуэт', contribution: 'Поставила свет, сняла портреты и обработала серию в монохроме.'},
  {id: 2, creatorId: 2, title: 'Движение в кадре', contribution: 'Работала моделью. Вместе с фотографом подбирала позы и движения для серии.'},
  {id: 3, creatorId: 3, title: 'Линии и форма', contribution: 'Собрала образы для съёмки и подбирала аксессуары под каждый силуэт.'},
  {id: 4, creatorId: 4, title: 'Свет и форма', contribution: 'Разработала и выполнила макияж для beauty-съёмки с акцентом на текстуру кожи.'}
].map(project => {
  const author = creatorApi.creators.find(c => c.id === project.creatorId);
  return {...project, author: author.name, role: author.category, photos: author.works.map(([image]) => creatorApi.images[image])};
});

function projectCard(project, demo = false) {
  return `<a class="dash-case project-card" href="#work-${demo ? 'demo' : 'own'}-${project.id}">
    <img src="${safe(project.photos[0])}" alt="" loading="lazy">
    <div class="project-card-caption"><h3>${safe(project.title)}</h3><p>${safe(project.author)} · ${safe(project.role)}</p></div>
  </a>`;
}
const homeProjects = [...colleagueProjects,...[5,6].map(id=>{
 const c=creatorApi.creators.find(c=>c.id===id);
 return {id,creatorId:id,title:c.works[0][1],author:c.name,role:c.category,photos:c.works.map(([i])=>creatorApi.images[i]),contribution:id===5?'Подготовили зал и свет для съёмки.':'Снял серию и отобрал кадры.'};
})];
function inspiration() {
 return `<section class="work-gallery">
 <h2>Вдохновляйся работами коллег</h2>
 <div class="work-grid">${colleagueProjects.map(p=>projectCard(p,true)).join('')}<div class="create-lines"><span>ВРЕМЯ ТВОРИТЬ</span><span aria-hidden="true">ВРЕМЯ ТВОРИТЬ</span><span aria-hidden="true">ВРЕМЯ ТВОРИТЬ</span></div></div>

 </section>`;
}
function showProject(project, demo) {
  const authorLink = demo ? '#creator-' + project.creatorId : '#profile';
  const creator = id => creatorApi.creators.find(c=>c.id===id);
  const portrait = c => creatorApi.images[c.img];
  const [kind,about,team] = demo ? ({
    1:['Fashion editorial · 2026','Исследование пластики тела, света и формы через серию fashion-портретов.',[3,2]],
    2:['Модельные тесты · 2026','Серия портретов о том, как меняется силуэт в движении.',[1,3]],
    3:['Стилизация · 2026','Съёмка о том, как крой одежды и аксессуары меняют пропорции силуэта.',[1,2]],
    4:['Beauty · 2026','Бьюти-портреты с акцентом на естественную фактуру кожи.',[1,2]]
    ,5:['Студийная съёмка · 2026','Основной зал и примеры постановки света.',[1,2]],
    6:['Редакционная серия · 2026','Серия кадров о движении в кадре.',[2,3]]
  }[project.id] || []) : [[project.genre,project.year].filter(Boolean).join(' · '),project.about,project.team];
  const person = (name,role,url,img,arrow=false)=>`<a class="pw-person" href="${url}">${img?`<img src="${safe(img)}" alt="">`:`<i>${safe(name.slice(0,1))}</i>`}<span><b>${safe(name)}</b><small>${safe(role)}</small></span>${arrow?'<em>↗</em>':''}</a>`;
  const author = arrow=>person(project.author,project.role,authorLink,demo?portrait(creator(project.creatorId)):account.creator.avatar,arrow);
  const photos=project.photos;
  setView(`<article class="project-detail">
    <div class="work-top"><a class="backlink" href="${demo && account ? '#home' : authorLink}">← Назад</a>
    ${demo?'':`<button class="outline" type="button" onclick="cpEdit('work',${ownProjects().findIndex(w=>w.id===project.id)},true)">Редактировать проект</button>`}</div>
    <h1>${safe(project.title)}</h1>
    <div class="project-credit">${author(false)}</div>
    <div class="pw-grid">${photos.slice(0,3).map((src,i)=>`<button aria-label="Открыть кадр ${i+1}"><img src="${safe(src)}" alt="Кадр ${i+1}"></button>`).join('')}</div>
    <div class="pw-meta"><span>${safe(kind)}</span><button>Все материалы (${photos.length}) ↗</button></div>
    <div class="pw-info">
      ${about?`<section><h2>О проекте</h2><p class="profile-copy">${safe(about)}</p></section>`:''}
      <section><h2>Вклад в проект</h2><p class="profile-copy">${safe(project.contribution)}</p></section>
    </div>
    <section class="pw-team"><h2>Команда проекта</h2>${author(true)}${(team||[]).map(creator).filter(Boolean).map(c=>person(c.name,c.category,'#creator-'+c.id,portrait(c),true)).join('')}</section>
    <dialog class="pw-album" aria-label="Все материалы"><form method="dialog"><strong>Все материалы (${photos.length})</strong><button aria-label="Закрыть">×</button></form></dialog>
  </article>`);
  const album=document.querySelector('.pw-album');
  function openAlbum(index){
    if (!album.querySelector('img')) photos.forEach((src,i)=>{
      const img=new Image(); img.src=src; img.alt='Кадр '+(i+1); album.append(img);
    });
    album.showModal();
    album.scrollTop=album.querySelectorAll('img')[index].offsetTop-album.querySelector('form').offsetHeight;
  }
  document.querySelectorAll('.pw-grid button').forEach((btn,i)=>btn.onclick=()=>openAlbum(i));
  document.querySelector('.pw-meta button').onclick=()=>openAlbum(0);
}
function ownProjects() {
  return account?.creator.projects || [];
}
function projectDetailsFields(w={}){
  return `<div class="work-facts">
    <label>Тип проекта<input class="field" name="genre" maxlength="80" placeholder="Например, Fashion editorial" value="${safe(w.genre)}"></label>
    <label>Год<input class="field" name="year" type="number" min="1000" max="9999" value="${safe(w.year??new Date().getFullYear())}"></label>
  </div>
  <label>О проекте<textarea class="field" name="about" rows="4" maxlength="1500" placeholder="Расскажите о замысле и результате съёмки">${safe(w.about)}</textarea></label>`;
}
function projectTeamFields(w={}){
  return `<fieldset class="work-people"><legend>Команда проекта</legend>
    <p class="note">Вы уже в команде. Найдите других участников по нику и выберите их из списка.</p>
    <div class="work-members"></div>
    <label>Ник участника<input class="field" type="search" autocomplete="off" placeholder="@ник" aria-label="Ник участника"></label>
    <div class="work-options" aria-live="polite"></div>
    <div hidden>${(w.team||[]).map(id=>`<input type="hidden" name="member" value="${Number(id)}">`).join('')}</div>
  </fieldset>`;
}
function bindProjectTeam(form){
  const area=form.querySelector('.work-people'),input=area.querySelector('input[type=search]');
  const choices=area.querySelector('.work-options'),members=area.querySelector('.work-members');
  const selected=new Set([...area.querySelectorAll('[name=member]')].map(e=>Number(e.value)));
  area.querySelector('[hidden]').remove();
  const self=c=>c.nick.toLowerCase()==='@'+account.nick.toLowerCase()||(account.creator.sample&&c.id===1);
  const title=c=>`<span><b>${safe(c.nick)}</b><small>${safe(c.name)} · ${safe(c.category)}</small></span>`;
  function list(){
    const q=input.value.trim().toLowerCase().replace(/^@/,'');
    choices.replaceChildren();
    if(!input.value.trim()&&document.activeElement!==input)return;
    const matches=creatorApi.creators.filter(c=>c.nick.toLowerCase().slice(1).includes(q));
    for(const c of matches){
      if(selected.has(c.id)||self(c))continue;
      const btn=document.createElement('button');
      btn.type='button';btn.innerHTML=title(c)+'<span>＋</span>';
      btn.onclick=()=>{selected.add(c.id);input.value='';render();input.focus()};
      choices.append(btn);
    }
    if(!choices.childElementCount)choices.textContent=matches.length?'Участник уже в команде.':'Ник не найден. Проверьте написание.';
  }
  function render(){
    members.replaceChildren();
    for(const id of selected){
      const c=creatorApi.creators.find(c=>c.id===id);
      if(!c)continue;
      const row=document.createElement('div');
      row.innerHTML=`<input type="hidden" name="member" value="${id}">${title(c)}<button type="button" aria-label="Убрать ${safe(c.nick)}">×</button>`;
      row.querySelector('button').onclick=()=>{selected.delete(id);render();list()};
      members.append(row);
    }
    choices.replaceChildren();
  }
  input.onfocus=input.oninput=list;
  input.onkeydown=e=>{
    if(e.key==='Enter'){
      e.preventDefault();
      const names=[...choices.children];
      const exact=names.find(btn=>btn.querySelector('b').textContent.slice(1).toLowerCase()===input.value.trim().toLowerCase().replace(/^@/,''));
      if(exact)exact.click();else if(names.length===1)names[0].click();
    }
    if(e.key==='Escape'){e.preventDefault();input.value='';input.blur()}
  };
  area.onfocusout=e=>{if(!area.contains(e.relatedTarget))choices.replaceChildren()};
  render();
}
function projectDetailsData(data){
  return {genre:data.get('genre').trim(),year:data.get('year'),about:data.get('about').trim(),team:data.getAll('member').map(Number)};
}
function editProject() {
  if (account.mode !== 'creator') { go('profile'); return; }
  setView(`<div class="profile-settings">
    <a class="backlink" href="#profile">← К профилю</a>
    <h1>Добавить работу</h1>
    <form class="panel stack" id="projectForm">
      <label>Название<input class="field" name="title" maxlength="100" required></label>
      ${projectDetailsFields()}
      <label>Моя роль<input class="field" name="role" maxlength="80" value="${safe(account.creator.category)}" required></label>
      <label>Мой вклад<textarea class="field" name="contribution" maxlength="1500" rows="4" required></textarea></label>
      ${projectTeamFields()}
      <label>Обложка (необязательно)<input class="field" name="cover" type="file" accept="image/jpeg,image/png,image/webp" aria-describedby="projectPhotoHelp"></label>
      <label>Фотографии<input class="field" name="photos" type="file" accept="image/jpeg,image/png,image/webp" multiple aria-describedby="projectPhotoHelp"></label>
      <p class="note" id="projectPhotoHelp">До 4 кадров вместе с обложкой. JPG, PNG или WebP до 10 МБ на файл. Если обложку не выбрать, ей станет первый кадр.</p>
      <label><span><input type="checkbox" name="permission" required> У меня есть разрешение на публикацию этих материалов.</span></label>
      <button class="primary">Опубликовать работу</button>
      <p class="note" id="projectStatus" role="status"></p>
    </form>
  </div>`);
  bindProjectTeam(el('projectForm'));
  el('projectForm').onsubmit = publishProject;
}
async function projectPhoto(file) {
  const bitmap = await createImageBitmap(file);
  try {
    const scale = Math.min(1, 1200 / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(bitmap.width * scale));
    canvas.height = Math.max(1, Math.round(bitmap.height * scale));
    const context = canvas.getContext('2d', {alpha: false});
    context.fillStyle = '#fff';
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL('image/jpeg', 0.78);
  } finally { bitmap.close(); }
}
async function publishProject(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('button.primary');
  if (button.disabled) return;
  const status = el('projectStatus');
  const currentAccount = account;
  const values = new FormData(form);
  const title = values.get('title').trim();
  const role = values.get('role').trim();
  const contribution = values.get('contribution').trim();
  const files = [values.get('cover'), ...values.getAll('photos')].filter(file => file?.size > 0);
  if (!title || !role || !contribution || !values.has('permission')) {
    status.textContent = 'Заполните название, роль и вклад и подтвердите разрешение на публикацию.';
    return;
  }
  if (!files.length || files.length > 4 || files.some(file =>
    !['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 10000000)) {
    status.textContent = 'Выберите от 1 до 4 фотографий JPG, PNG или WebP до 10 МБ каждая.';
    return;
  }
  button.disabled = true;
  status.textContent = 'Подготавливаем фотографии…';
  let photos;
  try {
    photos = await Promise.all(files.map(projectPhoto));
  } catch {
    status.textContent = 'Не удалось открыть одну из фотографий. Выберите другой файл.';
    button.disabled = false;
    return;
  }
  if (!form.isConnected || account !== currentAccount || account.mode !== 'creator') return;
  const previous = ownProjects();
  const id = Math.max(0, ...previous.map(project => project.id)) + 1;
  account.creator.projects = [{id, title, role, contribution, photos, ...projectDetailsData(values)}, ...previous];
  if (!saveDemo()) {
    account.creator.projects = previous;
    status.textContent = 'Не хватило места для сохранения. Попробуйте загрузить меньше фотографий.';
    button.disabled = false;
    return;
  }
  go('work-own-' + id);
}
function displayOwnProject(project) {
  return {
    ...project,
    author: account.creator.name || '@' + account.nick,
    photos: project.photos.map(photo => typeof photo === 'string' ? photo : Number.isInteger(photo.image)?creatorApi.images[photo.image]:colleagueProjects.find(p => p.id === photo.demo).photos[photo.index])
  };
}
function home(){
 const creator=account.mode==='creator',cat=creator?account.creator.category:null;
 const all=taskApi.tasks.filter(t=>!applications.some(a=>a.taskId===t.id));
 const relevant=cat?all.filter(t=>t.roles.some(r=>r[0]===cat)):all;
 const fresh=notice;notice='';
 const people=creatorApi.creators.filter(c=>c.nick!=='@'+account.nick&&!(account.creator.sample&&c.id===1));
 const arrow='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true"><path d="M4 20L20 4M4 4H20V20"/></svg>';
 const recs=relevant.slice(0,creator?relevant.length:2).map(t=>({
   url:'#task-'+t.id,img:taskApi.images[t.img],tag:'Задание',title:t.title,
   meta:t.city+' · '+t.roles.map(r=>r[0]).join(', '),desc:t.description.split('.')[0]+'.',cta:'Открыть задание'
 }));
 for(const c of [...people.filter(c=>c.id===2),...people.filter(c=>c.id!==2)]){
   recs.push({url:'#creator-'+c.id,img:creatorApi.images[c.img],tag:'Креатор',title:c.name,meta:c.category+' · '+c.city,desc:c.description.split('.')[0]+'.',cta:'Смотреть профиль'});
 }
 setView((fresh?`<div class="toast" role="status">${safe(fresh)} <a href="#mine">Мои задания →</a></div>`:'')+`
 <section class="work-welcome">

   <div><h1><a href="#mine">МОИ ЗАДАНИЯ</a></h1><a class="dash-user" href="#profile">@${safe(account.nick)} ${arrow}</a></div>
 </section>
 <section class="dash-section work-recs" aria-labelledby="work-heading">
  <div class="dash-heading"><h2 id="work-heading">Рекомендации для вас</h2>
   <div class="dash-links"><a href="#tasks">Все задания ${arrow}</a><a href="#creators">Все креаторы ${arrow}</a>
   <div class="work-arrows">${['Предыдущие рекомендации','Следующие рекомендации'].map((label,i)=>`<button aria-label="${label}" aria-controls="work-feed"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 12H21M13 4L21 12L13 20" /></svg></button>`).join('')}</div></div></div>
   <div id="work-feed">${recs.map(r=>`<a class="work-rec" href="${r.url}">
   <div class="work-pic"><img src="${r.img}" alt=""><span>${r.tag}</span></div>
   <div class="work-about"><h3>${safe(r.title)}</h3><small>${safe(r.meta)}</small><p>${safe(r.desc)}</p><span>${r.cta} ${arrow}</span></div>
   </a>`).join('')}</div>
 </section>${inspiration()}`);
 const feed=el('work-feed'),buttons=el('workspace').querySelectorAll('.work-arrows button');
 function update(){buttons[0].disabled=feed.scrollLeft<2;buttons[1].disabled=feed.scrollLeft+feed.clientWidth>=feed.scrollWidth-2}
 buttons.forEach((b,i)=>b.onclick=()=>feed.scrollBy({left:(i?1:-1)*(feed.children[1].offsetLeft-feed.children[0].offsetLeft),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}));
 feed.onscroll=update;
 new ResizeObserver(update).observe(feed);
 update();
}

const myExamples={org:[{taskId:1,title:'Съёмка коллекции одежды',status:'Сбор команды',meta:'2 из 4 исполнителей',detail:'5 новых откликов',action:'Смотреть отклики',group:'active'},{taskId:4,title:'Контент для личного блога',status:'Команда собрана',meta:'1 исполнитель',detail:'Можно обсудить детали в чате',action:'Открыть задание',group:'active'},{taskId:5,title:'Рекламная фотосессия',status:'В работе',meta:'3 исполнителя',detail:'Команда на связи',action:'Открыть задание',group:'active'},{taskId:3,title:'Осенняя коллекция',status:'Завершено',meta:'2 исполнителя',detail:'Задание завершено',action:'Смотреть итоги',group:'completed'},{taskId:2,title:'Зимняя съёмка',status:'Черновик',meta:'2 исполнителя',detail:'Не опубликовано',action:'Посмотреть черновик',group:'draft'},{taskId:6,title:'Съёмка для каталога',status:'Отменено',meta:'1 исполнитель',detail:'Поиск завершён',action:'Смотреть детали',group:'cancelled'}],part:[{taskId:2,title:'Beauty-кампания',status:'Отклик отправлен',meta:'Фотограф',detail:'Ожидание решения организатора',action:'Смотреть отклик',group:'active'},{taskId:4,title:'Fashion editorial',status:'Приглашение',meta:'Фотограф',detail:'Ожидает вашего ответа',action:'Смотреть приглашение',group:'active'},{taskId:1,title:'Съёмка каталога одежды',status:'В работе',meta:'Фотограф',detail:'Команда на связи',action:'Открыть задание',group:'active'},{taskId:3,title:'Съёмка для журнала',status:'Завершено',meta:'Фотограф',detail:'Задание завершено',action:'Смотреть итоги',group:'completed'},{taskId:5,title:'Предметная съёмка',status:'Отклик отменён',meta:'Фотограф',detail:'Сотрудничество не началось',action:'Смотреть детали',group:'cancelled'},{taskId:6,title:'Съёмка для каталога',decision:'rejected',meta:'Фотограф'}]};
let myFilter='active';
function myGroup(r){return r.group||({'Черновик':'draft','Завершено':'completed','Отменено':'cancelled','Отклик отменён':'cancelled'}[r.status])||'active'}
function myRow(r,i,org,demo=false){
const href=demo?`my-example-${org?'org':'part'}-${i}`:`${org?'published':'response'}-${i}`;
const state=roomStore[(account?.nick||'demo')+':'+href];
let st=r.status||(org?'Сбор команды':'Отклик отправлен'),meta=demo?r.meta:org?`0 из ${r.roles.reduce((a,b)=>a+Number(b[1]),0)} исполнителей`:(r.role||'Креатор'),detail=demo?r.detail:org?'Пока нет откликов':'Ожидание решения организатора',action=demo?r.action:org?'Смотреть отклики':'Смотреть отклик';
if(org&&myGroup(r)==='active'){
 const t=demo?taskApi.tasks.find(t=>t.id===r.taskId):r;
 const roles=state?.taskEdits?.roles||(demo&&i===0?t.roles.map(r=>r[0]==='Фотограф'?[r[0],2,...r.slice(2)]:r):t.roles);
 const pool=demo?creatorApi.creators.filter(c=>roles.some(r=>r[0]===c.category)):[];
 const filled=state?state.team.filter(p=>p.id!=='owner').length:demo?pool.slice(0,i===0?1:2).length:0;
 const total=roles.reduce((n,r)=>n+Number(r[1]),0);
 const count=state?state.candidates.filter(p=>roles.some(([role])=>p.role===role)).length:demo?Math.max(0,pool.length-filled):0;
 meta=`${filled} из ${total} исполнителей`;
 if(filled<total){st='Сбор команды';detail=count?`Откликов: ${count}`:'Пока нет откликов';action='Смотреть отклики'}else{st='Команда собрана';detail='Команда на связи';action='Открыть задание'}
}
const activeParticipant = !org && myGroup(r) === 'active' && isParticipating(i, demo);
if (activeParticipant) {
  st = 'В команде';
  detail = 'Приглашение принято';
  action = 'Чат с организатором';
}
const detailsHref = activeParticipant ? href + '-about' : href;
const completed = myGroup(r) === 'completed';
if (completed) action = 'Смотреть команду';
const team=org&&myGroup(r)==='active'&&action==='Смотреть отклики';
return `<article class="my-card"><div class="my-card-main"><div><div class="my-card-status">${safe(st)}</div><a class="my-card-name" href="#${href}">${safe(state?.taskEdits?.title || r.title)}</a><div class="my-card-meta">${safe(meta)}</div></div><details class="my-card-menu"><summary aria-label="Действия с заданием">···</summary><div><a href="#${detailsHref}">Открыть детали</a>${!org&&!completed&&r.taskId?`<a href="#task-${r.taskId}">Посмотреть публикацию</a>`:''}</div></details></div><div class="my-card-foot"><span>${safe(detail)}</span><a href="#${href}" ${team?'onclick="jumpTeam=true"':''}>${safe(action)} <span aria-hidden="true">→</span></a></div></article>`}
function responseState(index, demo = false) {
  const key = demo ? `my-example-part-${index}` : `response-${index}`;
  return roomStore[account.nick + ':' + key];
}
function isParticipating(index, demo = false) {
  return responseState(index, demo)?.accepted || (demo && [2, 3].includes(index));
}
function changeTaskFilter(filter) {
  myFilter = filter;
  mine();
}
function mine() {
  const org = account.mode === 'customer';
  const rows = org ? published : applications;
  const demoRows = org ? myExamples.org : myExamples.part;
  const filters = [['active','Активные'], ['completed','Завершённые']];
  const renderRows = (records, demo) => records.map((record, index) =>
    myGroup(record) === myFilter && (org || isParticipating(index, demo))
      ? myRow(record, index, org, demo) : ''
  ).join('');
  const own = renderRows(rows, false), examples = renderRows(demoRows, true);
  setView(`<section class="my-page my-simple">
    <a class="my-home-link" href="#home">← На главную</a>
    <div class="my-top"><h1>Мои задания</h1>
      <a class="my-primary" href="#${org ? 'create' : 'applications'}">${org ? 'Создать задание' : 'Посмотреть отклики'}</a>
    </div>
    <div class="my-filters" aria-label="Статусы заданий">
      ${filters.map(([value, name]) => `<button aria-pressed="${myFilter === value}" class="${myFilter === value ? 'active' : ''}" onclick="changeTaskFilter('${value}')">${name}</button>`).join('')}
    </div>
    ${own ? `<div class="my-cards">${own}</div>` : '<p class="my-demo-note">У вас пока нет заданий с таким статусом.</p>'}
    ${examples ? `<div class="my-demo-label">Демонстрационные примеры</div><div class="my-cards">${examples}</div>` : ''}
  </section>`);
}
const responseLabels = {
  pending: 'На рассмотрении',
  accepted: 'Принят',
  rejected: 'Отклонён',
  cancelled: 'Отменён'
};
function responseDecision(record, index, demo) {
  const state = responseState(index, demo);
  if (state?.rejected || record.decision === 'rejected' || record.status === 'Отклонён') return 'rejected';
  if (myGroup(record) === 'cancelled') return 'cancelled';
  if (isParticipating(index, demo) || state?.invited ||
      record.decision === 'accepted' || (demo && record.status === 'Приглашение')) return 'accepted';
  return 'pending';
}
function responseBadge(decision) {
  return `<span class="response-badge response-${decision}">${responseLabels[decision]}</span>`;
}
function responseRow(record, index, demo = false) {
  const href = responseHref(index, demo);
  return `<article class="my-card">
    <div class="my-card-main"><div>
      ${responseBadge(responseDecision(record, index, demo))}
      <a class="my-card-name" href="${href}">${safe(record.title)}</a>
      <div class="my-card-meta">${safe(record.role || record.meta)}</div>
    </div></div>
    <div class="my-card-foot"><a href="${href}">Посмотреть отклик <span aria-hidden="true">→</span></a></div>
  </article>`;
}
function showResponse(index, demo) {
  const record = (demo ? myExamples.part : applications)[index];
  if (!record) { go('applications'); return; }
  const task = taskApi.tasks.find(t => t.id === record.taskId);
  const decision = responseDecision(record, index, demo);
  const inTeam = decision === 'accepted' && isParticipating(index, demo);
  const message = record.message || (demo ? 'Мне интересна ваша идея, буду рада присоединиться.' : '');
  const roomLink = demo ? '#my-example-part-' + index : '#response-' + index;
  setView(`<section class="response-page">
    <a class="backlink" href="#applications">← Мои отклики</a>
    ${title('Ваш отклик', safe(record.title))}
    <div class="panel stack">
      <div><h2>Статус отклика</h2>${responseBadge(decision)}</div>
      <p class="note">${safe(record.role || record.meta)}${task ? ` · ${safe(task.author)}` : ''}</p>
      ${message ? `<div><h2>Сообщение организатору</h2><p class="profile-copy">${safe(message)}</p></div>` : ''}
      <div class="profilemenu">
        ${decision === 'accepted' ? `<a class="primary" href="${roomLink}">${inTeam && myGroup(record) === 'active' ? 'Чат с организатором' : inTeam ? 'Смотреть команду' : 'Посмотреть приглашение'}</a>` : ''}
        ${task ? `<a class="outline" href="#task-${task.id}">Карточка задания</a>` : ''}
      </div>
    </div>
    ${demo ? '<p class="note">Демонстрационный пример</p>' : ''}
  </section>`);
}
function responseList() {
  const own = applications.map((record, index) => responseRow(record, index)).join('');
  const examples = myExamples.part.map((record, index) => responseRow(record, index, true)).join('');
  setView(`<section class="my-page my-simple">
    <a class="my-home-link" href="#mine">← Мои задания</a>
    <div class="my-top"><h1>Мои отклики</h1><a class="my-primary" href="#tasks">Найти задание</a></div>
    ${own ? `<div class="my-cards">${own}</div>` : '<p class="my-demo-note">Вы ещё не отправили отклик.</p>'}
    ${examples ? `<div class="my-demo-label">Демонстрационные примеры</div><div class="my-cards">${examples}</div>` : ''}
  </section>`);
}
let jumpTeam=false;let room=null,roomTab='about',roomChannel='group',roomRoleIndex=null,roomStore={};try{roomStore=JSON.parse(sessionStorage.getItem('kadry-rooms-v1')||'{}')||{}}catch{};
function saveRooms() {
  try {
    sessionStorage.setItem('kadry-rooms-v1', JSON.stringify(roomStore));
    return true;
  } catch { return false; }
}
function person(c){return {id:'c'+c.id,name:c.name,role:c.category,creatorId:c.id,img:c.img}}
function openRoom(t,org,demo,key,app=null,exampleIndex=0,entry=''){
 const fullKey=(account?.nick||'demo')+':'+key;
 let state=roomStore[fullKey];
 const organizer={id:'owner',name:org?'Вы':t.author,role:'Организатор'};
 const self={id:'self',name:'Вы',role:app?.role||t.roles[0][0]};
 if(!state){const pool=creatorApi.creators.filter(c=>t.roles.some(r=>r[0]===c.category)).map(person);let team=[organizer],candidates=[];const accepted=org||(demo&&[2,3].includes(exampleIndex));if(demo&&org){team.push(...pool.slice(0,exampleIndex===0?1:2));candidates=pool.filter(c=>!team.some(p=>p.id===c.id))}else if(accepted&&!org){team.push(self,...pool.filter(c=>c.role!==self.role).slice(0,2))}state=roomStore[fullKey]={team,candidates,accepted,invited:demo&&!org&&exampleIndex===1,messages:{},invites:[]};saveRooms()}
  if (org && demo && state.taskEdits) t = {...t, ...state.taskEdits};
  room = {t, org, demo, key: fullKey, routeKey: key, state, app};
  roomRoleIndex = null;
  const activeParticipant = !org && state.accepted && app && myGroup(app) === 'active';
  roomTab = entry ? 'about' : jumpChat || activeParticipant ? 'chat' : jumpTeam ? 'team' : 'about';
  roomChannel = activeParticipant ? 'owner' : state.team.length > 2
    ? 'group' : state.team.find(p => p.id !== (org ? 'owner' : 'self'))?.id || 'group';
  jumpChat = false;
  jumpTeam = false;
  if (entry === 'edit' && org && myGroup(t) === 'active') taskForm(room);
  else renderRoom();
}
function myExample(h, entry = ''){const m=h.match(/^my-example-(org|part)-(\d+)$/);const r=m&&myExamples[m[1]][+m[2]];if(!r||((m[1]==='org')!==(account.mode==='customer'))){jumpTeam=false;jumpChat=false;go('mine');return}const org=m[1]==='org';const t=taskApi.tasks.find(t=>t.id===r.taskId);if(r.group!=='active'&&r.group!=='completed'){jumpTeam=false;jumpChat=false;setView(`<a class="backlink" href="#mine">← Мои задания</a>`+title('Демонстрационный пример',safe(r.title))+`<div class="panel"><h2>${safe(r.status)}</h2><p>${safe(r.detail)}</p><p>${safe(t.description)}</p><p class="note">Демонстрационный пример.</p><a class="outline" href="#mine">К списку заданий</a></div>`);return}openRoom({...t,title:r.title,group:r.group,roles:org&&+m[2]===0?t.roles.map(r=>r[0]==='Фотограф'?[r[0],2,...r.slice(2)]:r):t.roles},org,true,h,org?null:{...r,role:r.meta,message:'Мне интересна ваша идея, буду рада присоединиться.'},+m[2],entry)}
function record(h, entry = ''){const [kind,index]=h.split('-'),org=kind==='published',r=(org?published:applications)[+index];if(!r||org!==(account.mode==='customer')){jumpTeam=false;jumpChat=false;go('mine');return}const t=org?r:taskApi.tasks.find(t=>t.id===r.taskId);if(!t){go('mine');return}openRoom(t,org,false,h,org?null:r,0,entry)}
function roomSwitch(tab,channel){roomTab=tab;if(channel)roomChannel=channel;renderRoom()}
function initials(p){return p.name.replace(/^@/,'').split(' ').map(x=>x[0]).slice(0,2).join('').toUpperCase()}
function avatarRoom(p){return `<span class="room-avatar">${p.img!==undefined?`<img src="${creatorApi.images[p.img]}" alt="">`:safe(initials(p))}</span>`}
function roomPerson(p,chat=true){const isSelf=p.id===(room.org?'owner':'self');return `<div class="room-person">${avatarRoom(p)}<div class="room-person-info"><strong>${safe(p.name)}</strong><small>${safe(p.role)}</small></div>${p.creatorId?`<a class="room-small" href="#creator-${p.creatorId}">Профиль ↗</a>`:''}${chat&&!isSelf?`<button class="outline room-small" onclick="roomSwitch('chat','${p.id}')">Написать</button>`:''}</div>`}
function toggleRoomResponses(i){if(!room?.org||!room.t.roles[i])return;roomRoleIndex=roomRoleIndex===i?null:i;renderRoom()}
function acceptCandidate(id){if(account?.mode!=='customer'||!room?.org||myGroup(room.t)==='completed')return;const s=room.state,p=s.candidates.find(c=>c.id===id);if(!p)return;const limit=room.t.roles.find(r=>r[0]===p.role)?.[1]||0;if(s.team.filter(c=>c.role===p.role).length>=limit)return;s.team.push(p);s.candidates=s.candidates.filter(c=>c.id!==id);saveRooms();renderRoom()}
function acceptInvitation(){if(account?.mode!=='creator'||room?.org)return;const s=room.state;if(!s.invited)return;s.invited=false;s.accepted=true;s.team.push({id:'self',name:'Вы',role:room.app.role},...creatorApi.creators.filter(c=>room.t.roles.some(r=>r[0]===c.category)&&c.category!==room.app.role).slice(0,2).map(person));saveRooms();roomSwitch('chat','owner')}
function roomChannels(){if(!room.state.accepted)return [];const people=room.state.team.filter(p=>p.id!==(room.org?'owner':'self'));return [...(room.state.team.length>2?[{id:'group',name:'Общий чат',role:'Вся команда'}]:[]),...people]}
function roomChat(){const channels=roomChannels();if(!channels.length)return `<div class="room-empty"><h2>Пока нет переписок</h2><p>${room.org?'Чаты появятся, когда вы добавите исполнителей в команду.':'Чаты станут доступны после приглашения в команду.'}</p><button class="outline" onclick="roomSwitch('team')">Перейти к команде</button></div>`;if(!channels.some(p=>p.id===roomChannel))roomChannel=channels[0].id;const p=channels.find(p=>p.id===roomChannel),s=room.state;let msgs=s.messages[p.id];if(!msgs){msgs=s.messages[p.id]=room.demo?[{name:p.id==='group'?(room.org?s.team.find(x=>x.id!=='owner')?.name||'Команда':'Организатор'):p.name,text:p.id==='group'?'Всем привет! Предлагаю обсудить референсы и время съёмки здесь.':'Привет! Давайте обсудим детали задания.',time:'10:30',mine:false}]:[];saveRooms()};return `<div class="room-chat"><aside class="room-channels"><h3>Переписки</h3>${channels.map(c=>`<button class="room-channel ${c.id===p.id?'selected':''}" aria-pressed="${c.id===p.id}" onclick="roomSwitch('chat','${c.id}')">${avatarRoom(c)}<span><strong>${safe(c.name)}</strong><small>${safe(c.role)}</small></span></button>`).join('')}</aside><section class="room-dialog"><div class="room-chat-head">${avatarRoom(p)}<div><strong>${safe(p.name)}</strong><small>${safe(p.role)}</small></div></div><div class="room-messages" id="roomMessages">${msgs.length?msgs.map(m=>`<div class="room-message ${m.mine?'own':''}"><small>${safe(m.name)} · ${safe(m.time)}</small><p>${safe(m.text)}</p></div>`).join(''):'<p class="note">Начните общение первым сообщением.</p>'}</div><form id="roomChatForm" class="room-composer"><input name="message" class="field" placeholder="Написать сообщение…" autocomplete="off" required maxlength="2000"><button class="primary">Отправить ↗</button></form></section></div><p class="note">Демонстрационная переписка: сообщения сохраняются в этой сессии, но не отправляются другим пользователям.</p>`}
function completedRoom() {
  return myGroup(room.org ? room.t : room.app) === 'completed';
}
function teamReviewCard(member, selfId, review) {
  const name = member.id === selfId ? 'Вы' : member.name;
  return `<article class="panel team-review-card">
    <div class="room-person">
      ${avatarRoom(member)}
      <div class="room-person-info"><strong>${safe(name)}</strong><small>${safe(member.role)}</small></div>
    </div>
    ${member.id === selfId ? '' : `
      ${review ? `<p class="team-review-saved"><strong>Ваш отзыв · ${review.rating}/5</strong><br><span class="profile-copy">${safe(review.text)}</span></p>` : ''}
      <details>
        <summary class="outline">${review ? 'Редактировать отзыв' : 'Оставить отзыв'}</summary>
        <form class="stack team-review-form" data-recipient="${safe(member.id)}">
          <label>Оценка<select name="rating" class="field" required>
            <option value="">Выберите оценку</option>
            ${[5, 4, 3, 2, 1].map(rating => `<option value="${rating}" ${rating === review?.rating ? 'selected' : ''}>${rating} из 5</option>`).join('')}
          </select></label>
          <label>Отзыв<textarea name="text" class="field" maxlength="1000" required>${safe(review?.text)}</textarea></label>
          <button class="primary">Сохранить отзыв</button>
          <p class="note" role="status"></p>
        </form>
      </details>`}
  </article>`;
}
function showCompletedTeam() {
  const currentRoom = room;
  const {t, org, demo, state} = currentRoom;
  if (!org && !state.accepted) { go('mine'); return; }
  const selfId = org ? 'owner' : 'self';
  setView(`<section class="room-page completed-team">
    <a class="backlink" href="#mine" onclick="myFilter='completed'">← Завершённые задания</a>
    ${title(demo ? 'Завершено · Демо' : 'Завершено', safe(t.title))}
    <h2>Команда</h2>
    <div class="room-team">${state.team.map(member => teamReviewCard(member, selfId, state.reviews?.[member.id])).join('')}</div>
  </section>`);
  for (const form of el('workspace').querySelectorAll('[data-recipient]')) {
    form.onsubmit = event => {
      event.preventDefault();
      if (room !== currentRoom || !completedRoom() || !form.isConnected) return;
      const recipient = form.dataset.recipient;
      if (recipient === selfId || !state.team.some(member => member.id === recipient)) return;
      const values = new FormData(form);
      const rating = Number(values.get('rating'));
      const text = (values.get('text') || '').trim();
      const status = form.querySelector('[role="status"]');
      if (!Number.isInteger(rating) || rating < 1 || rating > 5 || !text || text.length > 1000) {
        status.textContent = 'Поставьте оценку и напишите отзыв до 1000 символов.';
        return;
      }
      const previous = state.reviews;
      state.reviews = {...previous, [recipient]: {rating, text}};
      if (!saveRooms()) {
        state.reviews = previous;
        status.textContent = 'Не удалось сохранить отзыв. Попробуйте ещё раз.';
        return;
      }
      const card = form.closest('.team-review-card');
      const saved = card.querySelector('.team-review-saved') || document.createElement('p');
      saved.className = 'team-review-saved';
      saved.textContent = `Ваш отзыв · ${rating}/5`;
      const comment = document.createElement('span');
      comment.className = 'profile-copy';
      comment.textContent = text;
      saved.append(document.createElement('br'), comment);
      const details = form.closest('details');
      details.before(saved);
      const summary = details.querySelector('summary');
      summary.textContent = 'Редактировать отзыв';
      details.open = false;
      status.textContent = '';
      summary.focus();
    };
  }
}
function renderRoom(){if(!room||!account||room.org!==(account.mode==='customer'))return;if(completedRoom()){showCompletedTeam();return}const {t,org,demo,state:s,app}=room;const responseIndex=Number(room.key.split('-').at(-1));const tabs=[['about','О задании'],['team','Команда'],['chat','Общение']];let content='';if(roomTab==='about'){content=org?organizerTaskAbout(t,s):`<div class="room-about"><div><img class="room-cover" src="${taskApi.images[t.img]}" alt="Референс задания"><h2>Идея задания</h2><p>${safe(t.description)}</p><h2>Детали</h2><p>${safe(t.requirements)}</p><h2>Визуальные референсы</h2><div class="reference">${t.refs.map(i=>`<img src="${taskApi.images[i]}" alt="Референс">`).join('')}</div>${t.referenceLink&&/^https?:\/\//i.test(t.referenceLink)?`<p><a class="room-link" href="${safe(t.referenceLink)}" target="_blank" rel="noopener">Дополнительные референсы ↗</a></p>`:''}</div><aside class="panel room-summary"><h2>Кого ищем</h2>${t.roles.map(r=>`<div class="listrow"><span>${safe(r[0])}</span><span>${r[1]} чел.</span></div>`).join('')}<button class="primary" onclick="roomSwitch('team')">Перейти к команде ↗</button>${!org&&app?`<div class="room-own-apply"><h3>Ваш отклик</h3><p>${safe(app.role)} · ${responseLabels[responseDecision(app,responseIndex,demo)]}</p><p>${safe(app.message)}</p><a class="outline" href="${responseHref(responseIndex,demo)}">Посмотреть отклик</a>${s.invited?'<button class="primary" onclick="acceptInvitation()">Принять приглашение</button>':''}</div>`:''}</aside></div>`}else if(roomTab==='team'){const canSee=org||s.accepted;content=`<div class="room-section-head"><h2>Команда задания</h2>${canSee?`<span>${s.team.length} участн. с организатором</span>`:''}</div>${canSee?`<div class="room-team">${s.team.map(p=>roomPerson(p)).join('')}</div>`:`<div class="room-empty"><p>${s.invited?'Организатор пригласил вас в команду.':'Ваш отклик отправлен. Состав команды и общение откроются после выбора организатором.'}</p>${s.invited?'<button class="primary" onclick="acceptInvitation()">Принять приглашение</button>':''}</div>`}${org?`<div class="room-section-head room-spaced"><h2>Специалисты и отклики</h2></div><div class="room-team room-positions">${t.roles.map((r,i)=>{const filled=s.team.filter(p=>p.role===r[0]).length, candidates=s.candidates.filter(p=>p.role===r[0]), expanded=roomRoleIndex===i,full=filled>=r[1];return `<div class="room-position"><div class="room-person room-position-row"><div class="room-person-info"><strong>${safe(r[0])}</strong><small>${Math.min(filled,r[1])} из ${r[1]} мест занято</small></div><button class="outline room-small room-response-toggle ${expanded?'is-open':''}" aria-expanded="${expanded}" aria-controls="role-responses-${i}" onclick="toggleRoomResponses(${i})">Отклики (${candidates.length}) <span aria-hidden="true">${expanded?'−':'↗'}</span></button></div>${expanded?`<div class="room-position-responses" id="role-responses-${i}"><div class="room-response-head"><strong>Отклики · ${safe(r[0])}</strong><span>${candidates.length}</span></div>${candidates.length?candidates.map(p=>`<div class="room-person">${avatarRoom(p)}<div class="room-person-info"><strong>${safe(p.name)}</strong><small>${safe(p.role)} · Хочу присоединиться к вашей идее.</small></div><a class="room-small" href="#creator-${p.creatorId}">Профиль ↗</a><button class="outline room-small" ${full||myGroup(t)==='completed'?'disabled':''} onclick="acceptCandidate('${p.id}')">${myGroup(t)==='completed'?'Задание завершено':full?'Места заняты':'Добавить в команду'}</button></div>`).join(''):'<p class="note">На эту позицию пока нет откликов.</p>'}</div>`:''}</div>`}).join('')}</div>`:''}` }else content=roomChat();setView(`<section class="room-page"><a class="backlink" href="#mine">← Мои задания</a><div class="room-heading"><div class="eyebrow">${org?'Организую':'Участвую'}${demo?' / Демо':''}</div><h1>${safe(t.title)}</h1><p>${safe(t.city)} · ${safe(t.date)}</p>${org && myGroup(t) === 'active' ? `<div class="profilemenu organizer-task-actions">
  <a class="primary" href="#${room.routeKey}-edit">Редактировать задание</a>
  ${demo ? '' : '<button class="outline" onclick="completeTask()">Завершить задание</button>'}
</div>` : ''}</div><nav class="room-tabs" aria-label="Разделы задания">${tabs.map(([v,label])=>`<button class="${roomTab===v?'active':''}" aria-pressed="${roomTab===v}" onclick="roomSwitch('${v}')">${label}</button>`).join('')}</nav>${content}</section>`);const form=el('roomChatForm');if(form){el('roomMessages').scrollTop=el('roomMessages').scrollHeight;form.onsubmit=e=>{e.preventDefault();const text=new FormData(form).get('message').trim();if(!text)return;s.messages[roomChannel].push({name:'Вы',text,time:new Date().toLocaleTimeString('ru-RU',{hour:'2-digit',minute:'2-digit'}),mine:true});saveRooms();renderRoom();el('roomChatForm').elements.message.focus()}}}
function completeTask() {
  if (account?.mode !== 'customer' || !room?.org || room.demo || myGroup(room.t) !== 'active') return;
  if (!confirm('Перенести задание в завершённые?')) return;
  room.t.group = 'completed';
  room.t.status = 'Завершено';
  room.t.detail = 'Задание завершено';
  room.t.action = 'Смотреть команду';
  saveDemo();
  myFilter = 'completed';
  renderRoom();
}
function organizerTaskAbout(task, state) {
  const membersFor = role => state.team.filter(member => member.id !== 'owner' && member.role === role).length;
  return `<div class="organizer-overview">
    <section class="panel organizer-brief">
      <h2>Описание задания</h2>
      <p class="profile-copy">${safe(task.description)}</p>
      <h3>Условия и ожидаемый результат</h3>
      <p class="profile-copy">${safe(task.requirements)}</p>
      ${task.refs.length || task.referenceLink ? `<h3>Референсы</h3>
        ${task.referenceLink && /^https?:\/\//i.test(task.referenceLink) ? `<p><a class="outline" href="${safe(task.referenceLink)}" target="_blank" rel="noopener noreferrer">Открыть ссылку ↗</a></p>` : ''}
        ${task.refs.length ? `<div class="reference organizer-references">${task.refs.map(i => `<img src="${taskApi.images[i]}" alt="Референс задания">`).join('')}</div>` : ''}` : ''}
    </section>
    <aside class="panel organizer-positions">
      <h2>Набор команды</h2>
      <dl>${task.roles.map(([role, count]) => `<div class="listrow"><dt>${safe(role)}</dt><dd>${membersFor(role)} из ${Number(count)} мест занято</dd></div>`).join('')}</dl>
      <button class="outline" onclick="roomSwitch('team')">К команде и откликам ↗</button>
    </aside>
  </div>`;
}

function create() {
  if (account?.mode !== 'customer') { go('profile'); return; }
  taskForm();
}

function taskForm(editingRoom = null) {
  const task = editingRoom?.t;
  const returnTo = editingRoom ? editingRoom.routeKey + '-about' : 'mine';
  setView(`<section class="task-settings">
    <a class="backlink" href="#${returnTo}">${task ? '← К заданию' : '← Мои задания'}</a>
    <h1>${task ? 'Редактирование задания' : 'Создать задание'}</h1>
    <form id="createForm" class="formgrid">
      <div class="stack">
        <label>Название задания<input class="field" name="title" value="${safe(task?.title)}" placeholder="Например, съёмка новой коллекции" required maxlength="100"></label>
        <label>Описание идеи<textarea class="field" name="description" placeholder="Что вы хотите реализовать?" required>${safe(task?.description)}</textarea></label>
        <div class="pair">
          <label>Город<input class="field" name="city" value="${safe(task?.city)}" required placeholder="Москва"></label>
          <label>Дата съёмки<input class="field" type="date" name="date" value="${safe(task?.dateValue)}" ${task?.date && !task.dateValue ? 'aria-describedby="currentTaskDate"' : 'required'}>
            ${task?.date && !task.dateValue ? `<span id="currentTaskDate">Текущая дата — ${safe(task.date)}</span>` : ''}
          </label>
        </div>
        <label>Условия и ожидаемый результат<textarea class="field" name="requirements" placeholder="Место, требования и результат" required>${safe(task?.requirements)}</textarea></label>
        <label>Ссылка на референсы (необязательно)<input class="field" type="url" name="refs" value="${safe(task?.referenceLink)}" placeholder="https://…"></label>
      </div>
      <aside class="panel">
        <h2>Кого ищем</h2><p class="note">Укажите специальности и количество участников.</p>
        <div id="positions"></div>
        <button class="outline" type="button" onclick="addPosition()">+ Добавить специальность</button>
        <p class="note" id="formError" role="alert"></p>
        <div class="profilemenu">
          <button class="primary">${task ? 'Сохранить изменения' : 'Опубликовать задание'}</button>
          ${task ? `<a class="outline" href="#${returnTo}">Отмена</a>` : ''}
        </div>
      </aside>
    </form>
  </section>`);
  for (const [category, count] of task?.roles || [[categories[0], 1]]) addPosition(category, count);
  el('createForm').onsubmit = event => saveTask(event, editingRoom);
}

function addPosition(category = categories[0], count = 1) {
  const row = document.createElement('div');
  row.className = 'positionrow';
  row.innerHTML = `<label class="auth-extra">Специальность<select class="field">${opts()}</select></label>
    <label class="auth-extra">Кол-во<input class="field" type="number" min="1" max="20" value="${Number(count)}" required></label>
    <button type="button" aria-label="Удалить позицию" onclick="this.parentElement.remove()">×</button>`;
  row.querySelector('select').value = category;
  el('positions').append(row);
}

function saveTask(event, editingRoom) {
  event.preventDefault();
  if (account?.mode !== 'customer' || (editingRoom && (room !== editingRoom || myGroup(room.t) !== 'active'))) return;
  const task = editingRoom?.t;
  const formError = el('formError');
  const values = new FormData(event.currentTarget);
  const title = values.get('title').trim();
  const description = values.get('description').trim();
  const requirements = values.get('requirements').trim();
  const city = values.get('city').trim();
  const dateValue = values.get('date') || task?.dateValue || '';
  const referenceLink = (values.get('refs') || '').trim();
  const date = dateValue ? new Date(dateValue + 'T12:00:00') : null;
  if (!title || !description || !requirements || !city || (!date && !task?.date) || (date && Number.isNaN(date.getTime()))) {
    formError.textContent = 'Заполните название, описание, город, дату и условия задания.';
    return;
  }
  if (referenceLink && !/^https?:\/\//i.test(referenceLink)) {
    formError.textContent = 'Укажите ссылку на референсы, начинающуюся с http:// или https://.';
    return;
  }
  const roles = [...el('positions').children].map(row => {
    const [category, count] = row.querySelectorAll('select,input');
    const previous = task?.roles.find(role => role[0] === category.value);
    return [category.value, Number(count.value), ...(previous?.slice(2) || [0, 0, 'Детали обсудим в чате'])];
  });
  if (!roles.length || new Set(roles.map(role => role[0])).size !== roles.length ||
      roles.some(([category, count]) => !categories.includes(category) || !Number.isInteger(count) || count < 1 || count > 20)) {
    formError.textContent = 'Добавьте хотя бы одну позицию. Укажите от 1 до 20 мест и не повторяйте специальности.';
    return;
  }
  const assigned = editingRoom?.state.team.filter(member => member.id !== 'owner') || [];
  const missing = assigned.find(member => (roles.find(([role]) => role === member.role)?.[1] || 0) <
    assigned.filter(person => person.role === member.role).length);
  if (missing) {
    formError.textContent = `Сохраните места для участников, уже принятых на позицию «${missing.role}».`;
    return;
  }
  const fields = {
    title, description, requirements, city, dateValue,
    date: date ? date.toLocaleDateString('ru-RU', {day: 'numeric', month: 'long'}) : task.date,
    referenceLink, roles
  };
  if (editingRoom?.demo) {
    const previous = editingRoom.state.taskEdits;
    editingRoom.state.taskEdits = fields;
    if (!saveRooms()) {
      editingRoom.state.taskEdits = previous;
      formError.textContent = 'Не удалось сохранить задание. Попробуйте ещё раз.';
      return;
    }
  } else {
    const previous = published;
    const previousDemo = demoSaved;
    if (task) {
      published = published.map(item => item === task ? {...task, ...fields} : item);
    } else {
      const id = Math.max(99, ...published.map(item => item.id)) + 1;
      published = [...published, {id, ...fields, img: 0, refs: [], author: '@' + account.nick, review: 'Пока нет отзывов'}];
    }
    if (!saveDemo()) {
      published = previous;
      demoSaved = previousDemo;
      formError.textContent = 'Не удалось сохранить задание. Попробуйте ещё раз.';
      return;
    }
  }
  myFilter = 'active';
  go(editingRoom ? editingRoom.routeKey + '-about' : 'published-' + (published.length - 1));
}
function apply(){if(account?.mode!=='creator'){go('profile');return}if(!applyContext){go('tasks');return}const {task:t,role:r}=applyContext;const responseIndex=ownResponseIndex(t.id);if(responseIndex>=0){go(responseHref(responseIndex).slice(1));return}if(account.creator.category&&account.creator.category!==r[0]){setView(title('Отклик','Выбрана другая специальность.','Откликаться можно только на задания своей категории.')+'<a class="outline" href="#tasks">Вернуться к заданиям</a>');return}setView(`<a class="backlink" href="#task-${t.id}">← Карточка задания</a>`+title('Новое сотрудничество','Откликнуться.')+`<div class="formgrid"><form id="applyForm" class="stack">${!account.creator.category?`<div class="panel stack"><h2>Ваш профиль креатора</h2><p class="note">Одна специальность на профиль. Выбранная позиция: ${safe(r[0])}.</p><label>Специальность<input class="field" value="${safe(r[0])}" readonly></label><label>Город<input class="field" name="city" required placeholder="Ваш город"></label><label>О себе<textarea class="field" name="bio" placeholder="Кратко расскажите о своём опыте" required></textarea></label></div>`:''}<label>Сообщение организатору<textarea class="field" name="message" placeholder="Почему хотите участвовать?" required></textarea></label><button class="primary">Отправить отклик</button></form><aside class="panel"><img src="${taskApi.images[t.img]}" style="width:100%;height:220px;object-fit:cover" alt="Референс"><h2 style="margin-top:20px">${safe(t.title)}</h2><p>${safe(r[0])} · ${safe(t.city)}</p><p class="note">${safe(r[4])}</p></aside></div>`);el('applyForm').onsubmit=e=>{e.preventDefault();if(account?.mode!=='creator'||ownResponseIndex(t.id)>=0)return;const f=new FormData(e.target);if(!account.creator.category){account.creator.category=r[0];account.creator.city=f.get('city');account.creator.bio=f.get('bio')}applications.push({taskId:t.id,title:t.title,role:r[0],message:f.get('message')});saveDemo();applyContext=null;go('task-'+t.id)}}
function switchMode(mode) {
  if (!Object.hasOwn(modeNames, mode) || account.mode === mode) return;
  account.mode = mode;
  room = null;
  jumpChat = false;
  jumpTeam = false;
  applyContext = null;
  myFilter = 'active';
  saveDemo();
  profileNotice = 'Тип аккаунта изменён.';
  go('profile');
}
function continueProfileIntent() {
  const intent = profileIntent;
  profileIntent = null;
  resume(intent);
}
let profileNotice = '';
function cpTab(node,i){
 const root=node.closest('.cp');
 root.querySelectorAll('.cp-tabs button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
 root.querySelectorAll(':scope > section').forEach((s,j)=>s.hidden=j!==i);
 if(!node.closest('.cp-tabs'))root.querySelector('.cp-tabs').scrollIntoView();
}
function cpEdit(kind,i,fromProject=false){
 const c=account.creator,work=kind==='work',terms=kind==='terms',prop=work?'projects':terms?'terms':'offers';
 const old=c[prop]||[],entry=old[i];
 const labels=terms?['Каждое условие с новой строки']:work?['Название','Моя роль','Мой вклад']:['Название услуги','Стоимость','Описание'];
 const values=terms?[old.join('\n')]:work?[entry.title,entry.role,entry.contribution]:entry||[];
 const d=document.createElement('dialog');
 d.className='cp-editor';
 d.innerHTML=`<form class="stack"><h2>${terms?'Условия сотрудничества':work?'Редактировать работу':entry?'Изменить услугу':'Добавить услугу'}</h2>
 ${labels.map((t,j)=>`<label>${t}${terms||j===2?`<textarea class="field" rows="5" maxlength="1500" name="f" ${work?'required':''}>${safe(values[j])}</textarea>`:`<input class="field" name="f" required maxlength="${j?80:100}" value="${safe(values[j])}">`}</label>`).join('')}
 ${work?projectDetailsFields(entry)+projectTeamFields(entry):''}
 <span role="alert"></span><button class="primary">Сохранить</button><button type="button" class="outline">Отмена</button></form>`;
 el('workspace').append(d);d.onclose=()=>d.remove();d.querySelector('button.outline').onclick=()=>d.close();
 if(work)bindProjectTeam(d.querySelector('form'));
 d.querySelector('form').onsubmit=e=>{
   e.preventDefault();
   const v=new FormData(e.target).getAll('f').map(s=>s.trim());
   const err=d.querySelector('[role=alert]');
   if(!terms&&(!v[0]||!v[1]||(work&&!v[2]))){err.textContent='Заполните обязательные поля.';return}
   const updated=old.slice();
   if(work)updated[i]={...entry,title:v[0],role:v[1],contribution:v[2],...projectDetailsData(new FormData(e.target))};
   else if(!terms)updated[i<0?old.length:i]=v;
   c[prop]=terms?v[0].split('\n').map(t=>t.trim()).filter(Boolean):updated;
   if(!saveDemo()){c[prop]=old;err.textContent='Не хватило места для сохранения.';return}
   d.close();
   if(fromProject){showProject(displayOwnProject(updated[i]),false);return}
   profile();cpTab(el('workspace').querySelector('.cp-tabs button'),work?0:1);
 };
 d.showModal();
}
function customerSheet(p){
 const reviews=p.demoCustomer?[
 ['Мария Соколова','Стилист','12 декабря 2026',5,'FORMA Campaign','Чёткое техническое задание, прекрасная организация съёмки и свобода в творческих решениях. С удовольствием поработаю вместе снова.',[3,6,8]],
 ['Александр Волков','Фотограф','8 декабря 2026',5,'Осенняя коллекция','Все условия были согласованы заранее. Команда работала слаженно, оплата поступила вовремя.',[4,3,7]],
 ['Дарья Смирнова','Модель','3 декабря 2026',5,'Свет и форма','Очень комфортная атмосфера на площадке. Анна внимательно относится к каждому участнику команды.',[8,1,5]],
 ['Елизавета Орлова','Визажист','28 ноября 2026',4,'FORMA Beauty','Интересный проект и приятная команда. Немного изменился тайминг съёмки, но в целом всё прошло хорошо.',[5,7,2]]
 ]:[];
 const avatar=p.avatar??account.creator.avatar;
 const rating=reviews.length?(reviews.reduce((a,r)=>a+r[3],0)/reviews.length).toFixed(1):'';
 const total=reviews.length?'4 отзыва':'Нет отзывов';
 const icon=`<svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">${icons.profile}</svg>`;
 return `<article class="cp customer-sheet">
 <div class="cp-head">
 ${avatar?`<img class="cp-photo" ${p.demoCustomer&&avatar===creatorApi.images[5]?'style="filter:grayscale(1)"':''} src="${safe(avatar)}" alt="Фото профиля">`:`<div class="cp-photo">${icon}</div>`}
 <div class="cp-id cp-row"><span>@${safe(account.nick)}</span><a class="outline" href="#profile-edit">Редактировать</a></div>
 <h1>${safe(p.name||'@'+account.nick)}</h1>
 <div class="cp-meta">${p.company?`<em>${safe(p.company)}</em>`:''}
 <div>${safe(p.city)} <button onclick="this.closest('article').querySelector('section').scrollIntoView()">${rating?'★ '+rating:''} ${total}</button></div></div>
 <div class="cp-bio">${safe(p.bio)}</div></div>
 <section id="self_reviews"><h2>Отзывы</h2>
 ${!rating?'<p>Пока нет отзывов.</p>':`<div class="cp-rating"><div><strong>${rating}</strong><em>★★★★★</em><span>${total}</span></div><div>
 ${[5,4,3,2,1].map(score=>{const n=reviews.filter(r=>r[3]===score).length;return `<div class="cp-bar">${score} ★<i><u style="width:${100*n/reviews.length}%"></u></i>${n}</div>`}).join('')}</div></div>
 ${reviews.map(([name,job,date,stars,title,body,photos],i)=>`<div class="cp-review">
 <div class="cp-row"><div class="cp-author"><i>${icon}</i><div><b>${name}</b><span>${job}</span></div></div>
 <div class="customer-date"><em>${'★'.repeat(stars)+'☆'.repeat(5-stars)}</em><span>${date}</span></div></div>
 <button class="customer-project" onclick="this.nextElementSibling.showModal()">Проект: ${title} <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"><path d="M2 10L10 2M3 2H10V9"/></svg></button>
 <dialog class="pw-album" aria-label="${title}"><form method="dialog"><strong>${title}</strong><button aria-label="Закрыть">×</button></form>${photos.map((id,j)=>`<img loading="lazy" src="${creatorApi.images[id]}" alt="${title}, кадр ${j+1}">`).join('')}</dialog>
 <div>${body}</div></div>`).join('')}`}</section></article>`;
}
function profile() {
  const mode = account.mode;
  const info = account[mode];
  const next = actionModes[profileIntent?.type];
  const status = profileNotice;
  profileNotice = '';
  setView(`<div class="cp-links"><a href="#home">← На главную</a><a href="#mine">Мои задания <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"><path d="M2 10L10 2M3 2H10V9"/></svg></a></div>
    ${status ? `<div class="toast" role="status">${status}</div>` : ''}
    ${next ? `<div class="toast">${mode === next
      ? `<button class="outline" onclick="continueProfileIntent()">${next === 'creator' ? 'Продолжить отклик' : 'Перейти к созданию задания'}</button>`
      : `Чтобы продолжить, выберите «${modeNames[next]}» в разделе «Редактировать → Аккаунт».`}</div>` : ''}
    ${mode==="customer"?customerSheet(info):creatorApi.profileCard({
      ...info,
      nick: '@' + account.nick,
      description: info.bio,
      category: mode === "customer" ? info.company : info.category,
      image: info.avatar,
      imageAlt: 'Аватар',
      portfolio: /^https?:\/\//i.test(info.portfolio || '') ? info.portfolio : '',
      rating: null
    }, {own: true, creator: mode === 'creator', projects: mode === 'creator' ? ownProjects().map(displayOwnProject) : [], action: '<a class="outline" href="#profile-edit">Редактировать</a>'})}
     `);
}
function editProfile(showType=false){
 let mode=account.mode;
 const c=account.creator,client=account.customer,o=account[mode],other=mode==='creator'?client:c;
 const names=(o.name??other.name??'').trim().split(/\s+/);
 let avatar=o.avatar??other.avatar??'';
 let specs=c.specializations?.slice()||[c.category,c.specialty&&c.specialty[0].toUpperCase()+c.specialty.slice(1)].filter(Boolean);
 const options=[...new Set([...categories,'Ретушёр','Видеограф','Режиссёр','Продюсер','Арт-директор','Парикмахер','Ассистент',...specs])];
 const svg=path=>`<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${path}</svg>`;
 const role=(key,label,desc,icon)=>`<button type="button" class="ep-role" data-key="${key}">${svg(icon)}<span>${label}<small>${desc}</small></span><i></i></button>`;
 const field=(title,key,value)=>`<label>${title}<input name="${key}" maxlength="80" value="${safe(value)}"></label>`;
 setView(`<form id="modeProfileForm" class="ep">
 <a href="#profile" class="backlink">← Вернуться в профиль</a>
 <h1>Редактирование профиля</h1>
 <div class="ep-photo"><div id="epPhoto"></div><div><h3>Фотография профиля</h3>
 <input type="file" id="epFile" hidden accept="image/jpeg,image/png,image/webp">
 <button type="button" id="epPick"></button><small>JPG, PNG или WebP до 500 КБ</small>
 <button type="button" id="epRemove">Удалить фото</button><small role="alert" id="epError"></small></div></div>
 <section class="ep-data"><h2>Основная информация</h2>
 <div class="ep-pair">${field('Имя','firstName',o.firstName??names[0])}${field('Фамилия','lastName',o.lastName??names.slice(1).join(' '))}</div>
 <label>Имя пользователя<span class="ep-nick">@<input name="nick" required maxlength="80" pattern="[a-zA-Z0-9_.\\-]+" title="Латинские буквы, цифры, точка, дефис или подчёркивание" value="${safe(account.nick)}"></span></label>
 ${field('Город','city',o.city??other.city)}
 <div id="epSpecs">Специализация<div class="ep-select"><div id="epChips"></div><button id="epToggle" type="button" aria-expanded="false" aria-controls="epList" aria-label="Выбрать специализации">⌄</button></div><div id="epList" hidden></div><small>Можно выбрать несколько специализаций</small></div>
 <label id="epCompany"><span>Компания / проект <small>Необязательно</small></span><input name="company" maxlength="120" value="${safe(client.company)}"><small>Оставьте поле пустым, если работаете от своего имени</small></label>
 ${['creator','customer'].map(k=>`<label id="epBio-${k}">О себе<textarea name="${k}Bio" maxlength="500">${safe(account[k].bio)}</textarea><span><small>Расскажите о себе и ${k==='creator'?'своём творческом опыте':'проектах, которые вы создаёте'}</small><small class="ep-counter"></small></span></label>`).join('')}
 </section>
 <section id="epAccount"><h2>Аккаунт</h2><small>Переключайтесь между ролями на платформе</small>
 ${role('creator','Креатор','Участвовать в проектах и создавать портфолио','<path d="M3 6h5l2-3h4l2 3h5v15H3z"/><circle cx="12" cy="13" r="3.5"/>')}
 ${role('customer','Заказчик','Создавать задания и собирать команды','<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M8 7V4h8v3M2 12q10 4 20 0M12 13v3"/>')}
 </section>
 <section class="ep-actions"><div role="status" id="profileStatus"></div><button class="primary">Сохранить изменения</button>
 <button type="button" class="outline" onclick="logout()">${svg('<path d="M10 4H4v16h6M10 12h11m-4-4 4 4-4 4"/>')} Выйти из аккаунта</button></section>
 </form>`);
 const form=el('modeProfileForm'), f=form.elements;
 function selectRole(k){
   mode=k;
   el('epCompany').hidden=k!=='customer';el('epSpecs').hidden=k!=='creator';
   for(const btn of form.querySelectorAll('.ep-role')){
     const active=btn.dataset.key===k;
     el('epBio-'+btn.dataset.key).hidden=!active;
     btn.setAttribute('aria-pressed',active);
     btn.querySelector('i').textContent=active?'Активный　✓':'⇆';
     btn.onclick=()=>selectRole(btn.dataset.key);
   }
 }
 selectRole(mode);
 if(showType)requestAnimationFrame(()=>el('epAccount')?.scrollIntoView());
 for(const area of form.querySelectorAll('textarea')){
   area.oninput=()=>area.parentElement.querySelector('.ep-counter').textContent=area.value.length+'/500';
   area.oninput();
 }
 f.nick.oninput=()=>f.nick.value=f.nick.value.replace(/^@/,'');
 function photo(){
   el('epPhoto').innerHTML=avatar?`<img alt="Фото профиля" ${c.sample&&avatar===creatorApi.images[5]?'style="filter:grayscale(1)"':''} src="${safe(avatar)}">`:svg(icons.profile);
   el('epPick').textContent=avatar?'Изменить фотографию':'Добавить фотографию';
   el('epRemove').hidden=!avatar;
 }
 photo();
 const file=el('epFile'),error=el('epError'),save=form.querySelector('.primary');
 el('epPick').onclick=()=>file.click();
 el('epRemove').onclick=()=>{avatar='';error.textContent='';photo()};
 file.onchange=async()=>{
   const img=file.files[0]; if(!img)return;
   file.value='';error.textContent='';
   if(!['image/jpeg','image/png','image/webp'].includes(img.type)||img.size>500000){error.textContent='Выберите JPG, PNG или WebP до 500 КБ.';return}
   save.disabled=el('epPick').disabled=el('epRemove').disabled=true;
   try{
    const reader=new FileReader();
    const src=await new Promise((ok,fail)=>{reader.onload=()=>ok(reader.result);reader.onerror=fail;reader.readAsDataURL(img)});
    const check=new Image();check.src=src;await check.decode();
    if(form.isConnected){avatar=src;photo()}
   }catch{error.textContent='Не удалось открыть фото.'}
   finally{save.disabled=false;form.querySelectorAll('#epPick,#epRemove').forEach(b=>b.disabled=false)}
 };
 const list=el('epList'),toggle=el('epToggle'),chips=el('epChips');
 function expand(open){list.hidden=!open;toggle.setAttribute('aria-expanded',open)}
 function renderSpecs(){
   chips.innerHTML=specs.map(s=>`<button type="button" aria-label="Убрать ${safe(s)}">${safe(s)}　×</button>`).join('')||'Выберите специализацию';
   [...chips.children].forEach((b,i)=>b.onclick=()=>{specs.splice(i,1);renderSpecs()});
   [...list.children].forEach((b,i)=>b.setAttribute('aria-pressed',specs.includes(options[i])));
 }
 for(const s of options){
   const b=document.createElement('button');b.type='button';b.textContent=s;
   b.onclick=()=>{specs=specs.includes(s)?specs.filter(x=>x!==s):[...specs,s];renderSpecs()};
   list.append(b);
 }
 renderSpecs();
 toggle.parentElement.onclick=e=>{if(!e.target.closest('#epChips button'))expand(list.hidden)};
 form.onclick=e=>{if(!e.target.closest('#epSpecs'))expand(false)};
 form.onkeydown=e=>{if(e.key==='Escape'&&!list.hidden){expand(false);toggle.focus()}};
 form.onsubmit=e=>{
   e.preventDefault();
   const firstName=f.firstName.value.trim(),lastName=f.lastName.value.trim();
   const common={firstName,lastName,name:[firstName,lastName].filter(Boolean).join(' '),city:f.city.value.trim(),avatar};
   const prev=account;
   account={...prev,mode,nick:f.nick.value.trim(),creator:{...c,...common,category:specs[0]||'',specializations:specs,specialty:specs.slice(1).join(', '),bio:f.creatorBio.value.trim()},customer:{...client,...common,company:f.company.value.trim(),bio:f.customerBio.value.trim()}};
   if(!saveDemo()){account=prev;demoSaved.account=prev;el('profileStatus').textContent='Не удалось сохранить изменения. Попробуйте уменьшить фото.';return}
   if(mode!==prev.mode){account.mode=prev.mode;switchMode(mode);return}
   profileNotice='Профиль сохранён.';go('profile');
 };
}
function logout() {
  saveDemo(false);
  account = null;
  pending = null;
  profileIntent = null;
  room = null;
  applyContext = null;
  applications = [];
  published = [];
  notice = '';
  myFilter = 'active';
  go('welcome');
}
function globalMessages(){const org=account.mode==='customer';const own=(org?published:applications).map((r,i)=>({r,i,h:(org?'published-':'response-')+i})).filter(x=>myGroup(x.r)==='active'&&(org||isParticipating(x.i)));const examples=(org?myExamples.org:myExamples.part).map((r,i)=>({r,i,h:'my-example-'+(org?'org':'part')+'-'+i})).filter(x=>x.r.group==='active'&&(org||isParticipating(x.i,true)));const list=[...own,...examples];setView(title('Личное пространство','Сообщения.')+`<p class="lede">Выберите задание, чтобы открыть его переписки.</p><div class="my-cards">${list.map(x=>`<article class="my-card clean-task"><h2>${safe(x.r.title)}</h2><button class="outline" onclick="openChatFromList('${x.h}')">Переписки ↗</button></article>`).join('')}</div>`)}let jumpChat=false;function openChatFromList(h){jumpChat=true;go(h)}
function route(){const h=location.hash.slice(1)||'welcome';document.body.classList.toggle('landing-page',h==='welcome'&&!account);document.body.classList.toggle('signed-in',!!account);document.body.classList.toggle('home-page',h==='home'&&!!account);for(const id of ['welcome','catalog','detail','creatorsCatalog','creatorDetail','workspace'])el(id).classList.add('hidden');nav();const tm=h.match(/^task-(\d+)$/),cm=h.match(/^creator-(\d+)$/),dm=h.match(/^work-demo-(\d+)$/),wm=h.match(/^work-own-(\d+)$/),am=h.match(/^application-(demo-)?(\d+)$/),legacyWork=h.match(/^work-new-(?:example|response)-\d+$/);if(h==='welcome'){if(account){go('home');return}el('welcome').classList.remove('hidden');welcome()}else if(h==='tasks'||h==='catalog'){el('catalog').classList.remove('hidden');taskApi.render()}else if(tm){const t=taskApi.tasks.find(t=>t.id===+tm[1]);if(!t){go('tasks');return}taskApi.showTask(t)}else if(h==='creators'){el('creatorsCatalog').classList.remove('hidden');creatorApi.render()}else if(cm){const c=creatorApi.creators.find(c=>c.id===+cm[1]);if(!c){go('creators');return}el('creatorDetail').classList.remove('hidden');creatorApi.showCreator(c)}else if(dm){const project=homeProjects.find(p=>p.id===Number(dm[1]));if(!project){go(account?'home':'creators');return}el('workspace').classList.remove('hidden');showProject(project,true)}else{if(!account){go('welcome');return}el('workspace').classList.remove('hidden');if(h==='home')home();else if(h==='mine')mine();else if(h==='applications'){if(account.mode==='creator')responseList();else go('mine')}else if(h==='create')create();else if(h==='apply')apply();else if(am){if(account.mode==='creator')showResponse(Number(am[2]),Boolean(am[1]));else go('mine')}else if(h==='profile')profile();else if(h==='work-new')editProject();else if(legacyWork){go('profile');return}else if(wm){const project=ownProjects().find(p=>p.id===Number(wm[1]));if(project&&account.mode==='creator')showProject(displayOwnProject(project),false);else go('profile')}else if(h==='profile-edit'||h==='profile-edit-type')editProfile(h==='profile-edit-type');else if(h==='messages'){globalMessages()}else if(h==='notifications'){setView(title('Личное пространство',h==='messages'?'Сообщения.':'Уведомления.')+'<p class="lede">Пока ничего нового. Этот раздел будет спроектирован отдельно.</p><a class="outline" href="#home">На главную</a>')}else if(/^my-example-(org|part)-\d+(-(about|edit))?$/.test(h))myExample(h.replace(/-(about|edit)$/, ''),h.match(/-(about|edit)$/)?.[1]);else if(/^(published|response)-\d+(-(about|edit))?$/.test(h))record(h.replace(/-(about|edit)$/, ''),h.match(/-(about|edit)$/)?.[1]);else{go('home');return}}window.scrollTo(0,0)}
window.addEventListener('hashchange',route);route();
