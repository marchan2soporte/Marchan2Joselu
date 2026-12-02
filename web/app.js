/* crypto.randomUUID solo existe en HTTPS o en el propio equipo: en el comandero por wifi (http://192.168…) se genera aquí. */
if(window.crypto&&!crypto.randomUUID){crypto.randomUUID=()=>([1e7]+-1e3+-4e3+-8e3+-1e11).replace(/[018]/g,c=>(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16))}
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const euro=c=>new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR'}).format((c||0)/100);
const token=$('meta[name="marchan-token"]').content, appMode=$('meta[name="marchan-app"]').content;
const SESS=document.querySelector('meta[name="marchan-lan"]')?.content==='1'?localStorage:sessionStorage;
let session=SESS.getItem('marchan-session')||'',state=null,currentUser=null,views=[],view='',query='',orderId=null,category=0,center=0;
let pendingChain=Promise.resolve(),pendingCount=0;
const icons={pos:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',tables:'<rect x="5" y="7" width="14" height="10" rx="3"/><path d="M9 3h6M9 21h6M2 10v4m20-4v4"/>',kitchen:'<path d="M6 13a5 5 0 0 1-2-9 5 5 0 0 1 8-1 5 5 0 0 1 8 1 5 5 0 0 1-2 9v7H6zM7 16h10"/>',catalog:'<path d="M5 3h14v18H5zM9 7h6M9 11h6M9 15h3"/>',sales:'<path d="M4 20h17M6 16v-5m6 5V4m6 12V8"/>',settings:'<path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="3"/><circle cx="16" cy="17" r="3"/>',users:'<circle cx="12" cy="7" r="4"/><path d="M4 21v-3a8 8 0 0 1 16 0v3"/>',search:'<circle cx="10" cy="10" r="6"/><path d="m15 15 5 5"/>'};
const svg=name=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${icons[name]||icons.pos}</svg>`;
const options=(values,selected)=>values.map(v=>`<option value="${esc(v)}" ${v===selected?'selected':''}>${esc(v||'SIN AÑADIDOS')}</option>`).join('');
function toast(text,error=false){const t=$('#toast');t.textContent=text;t.className='show'+(error?' error':'');clearTimeout(t.timer);t.timer=setTimeout(()=>t.className='',4000)}
/* En pantallas táctiles el PIN se escribe con el teclado del programa: sin teclado del sistema. */
const touchUI=()=>matchMedia('(pointer: coarse)').matches||innerWidth<=760;
const isPhone=()=>innerWidth<=760;
/* El teclado del sistema no se abre en pantallas táctiles, pero el teclado físico sigue escribiendo (sin readonly). */
const padOnly=()=>touchUI()?'inputmode="none" class="pad-only"':'inputmode="numeric"';
const lanMode=document.querySelector('meta[name="marchan-lan"]')?.content==='1';
function deviceToken(){try{return localStorage.getItem('marchan-device')||''}catch(e){return ''}}
async function api(action,data){const headers={'X-Marchan2-Session':session};if(lanMode)headers['X-Marchan2-Device']=deviceToken();if(data!==undefined){headers['Content-Type']='application/json';headers['X-Marchan2-Token']=token}const res=await fetch('/api/'+action,{headers,...(data===undefined?{}:{method:'POST',body:JSON.stringify(data)})});const result=await res.json();if(!res.ok){const error=Error(result.error||'No se pudo conectar.');error.status=res.status;error.pair=!!result.pair_required;error.clock=!!result.clock_required;throw error}return result}
async function refresh(){state=await api('state');currentUser=state.user;if(orderId&&!state.orders.some(o=>o.id===orderId))orderId=null;render()}
function change(action,data,message){pendingCount++;const job=pendingChain.then(async()=>{try{const r=await api(action,data);await refresh();if(r.print_warnings?.length)toast(r.print_warnings.join(' · '),true);else if(message)toast(message);return r}catch(e){toast(e.message,true);if(e.status===401){session='';SESS.removeItem('marchan-session');await boot()}return null}finally{pendingCount--}});pendingChain=job.catch(()=>null);return job}
function order(){return state?.orders.find(o=>o.id===orderId)}
function go(next){view=next;query='';render()}
function render(){if(!state||!currentUser)return;document.body.classList.remove('login-mode');document.body.classList.toggle('tpv-mode',appMode==='tpv');$('#navigation').innerHTML=views.map(([id,label])=>`<button class="nav ${view===id?'active':''}" data-view="${id}">${svg(id)}<span>${label}</span></button>`).join('');$('#heading').innerHTML=esc(views.find(v=>v[0]===view)?.[2]||'Marchan2')+'<span>.</span>';$('#user-switch').hidden=false;$('#user-switch').innerHTML=`${svg('users')} ${esc(currentUser.name)} <small>CAMBIAR</small>`;renderView()}
function openModal(content){$('#modal-content').innerHTML=content;const m=$('#modal');if(!m.open)m.showModal()}
function closeModal(){$('#modal').close()}
function modalTitle(title,sub=''){return `<div class="modal-title"><div><span class="eyebrow">MARCHAN2 · ${appMode==='tpv'?'TPV':'ADMINISTRACIÓN'}</span><h2>${esc(title)}</h2>${sub?`<p>${esc(sub)}</p>`:''}</div><button class="close" data-close aria-label="Cerrar">×</button></div>`}
function empty(title,detail=''){return `<div class="empty"><div class="empty-icon">◇</div><strong>${esc(title)}</strong><br>${esc(detail)}</div>`}
function keypad(target,decimal=false){return `<div class="number-pad" data-target="${target}" data-fresh="1">${['7','8','9','4','5','6','1','2','3',decimal?',':'CLR','0','⌫'].map(k=>`<button type="button" data-key="${k}">${k}</button>`).join('')}</div>`}
async function boot(){if(lanMode)document.body.classList.add('lan-mode');try{const access=await api('access');if(access.user){currentUser=access.user;view=views[0][0];await refresh()}else{currentUser=null;state=null;orderId=null;closeModal();renderLogin(access.users)}}catch(e){if(e.pair)return renderPairing();toast(e.message,true)}}
function renderLogin(users){document.body.classList.add('login-mode');$('#navigation').innerHTML='';$('#user-switch').hidden=true;$('#heading').innerHTML='Tu servicio empieza aquí<span>.</span>';
  $('#main').innerHTML=`<section class="login2"><div class="login2-head"><span class="eyebrow">${appMode==='tpv'?'PUNTO DE VENTA':'ADMINISTRACIÓN'}</span><h2>¿Quién empieza?</h2><p>Toca tu usuario y escribe tu PIN.</p></div><div class="login2-users">${users.map(u=>`<button class="login-user" data-login="${u.id}"><span>${esc(u.name.slice(0,2))}</span><strong>${esc(u.name)}</strong><small>${u.role==='admin'?'ADMINISTRACIÓN':'EQUIPO'}</small></button>`).join('')||empty('No hay usuarios','Crea usuarios en Administración.')}</div></section>`;
  document.querySelectorAll('[data-login]').forEach(b=>b.onclick=()=>pinDialog(users.find(u=>u.id===Number(b.dataset.login))));
  if(users.length===1&&!touchUI())pinDialog(users[0])}
function pinDialog(u){openModal(modalTitle('Hola, '+u.name,'Escribe tu PIN personal. Puedes usar el teclado del ordenador.')+`<form id="login-form" class="pin-form" autocomplete="off"><input id="login-pin" type="password" ${padOnly()} pattern="[0-9]{4,8}" maxlength="8" autocomplete="off" required aria-label="PIN personal"><div class="pin-dots" id="pin-dots">${'<i></i>'.repeat(4)}</div>${keypad('login-pin')}<p id="login-error" class="inline-error" role="alert"></p><div class="form-actions"><button type="button" class="button secondary" data-close>Cancelar</button><button class="button primary" id="login-submit">Entrar →</button></div></form>`);
  $('#modal').classList.add('pin-modal');const pin=$('#login-pin');const dots=()=>{const n=pin.value.length;$('#pin-dots').innerHTML=Array.from({length:Math.max(4,n)},(_,i)=>`<i class="${i<n?'on':''}"></i>`).join('')};
  pin.addEventListener('input',dots);if(!isPhone())pin.focus();
  $('#login-form').onsubmit=async e=>{e.preventDefault();const submit=$('#login-submit');if(!pin.value){pin.focus();return}submit.disabled=true;
    try{const r=await api('login',{user_id:u.id,pin:pin.value});session=r.session;SESS.setItem('marchan-session',session);currentUser=r.user;view=views[0][0];orderId=null;closeModal();await refresh();if(typeof afterLogin==='function')afterLogin()}
    catch(error){$('#login-error').textContent=error.message;pin.value='';dots();submit.disabled=false;pin.classList.remove('shake');void pin.offsetWidth;pin.classList.add('shake');if(!isPhone())pin.focus()}}}
$('#modal').addEventListener('close',()=>$('#modal').classList.remove('pin-modal'));
document.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;try{if(b.hasAttribute('data-close'))closeModal();if(b.dataset.view)go(b.dataset.view);if(b.dataset.key!==undefined){const input=document.getElementById(b.closest('[data-target]').dataset.target);const k=b.dataset.key,pad=b.closest('[data-target]');if(pad.dataset.fresh==='1'&&['tendered','split-value','weight-input','cash-opening'].includes(input.id)&&/^[0-9]$/.test(k))input.value='';pad.dataset.fresh='0';input.value=k==='CLR'?'':k==='⌫'?input.value.slice(0,-1):(input.value.length<(input.maxLength>0?input.maxLength:16)?input.value+k:input.value);input.dispatchEvent(new Event('input',{bubbles:true}))}await handleClick(b)}catch(error){toast(error.message,true)}});
$('#user-switch').onclick=async()=>{await pendingChain;await api('logout',{});session='';SESS.removeItem('marchan-session');await boot()};
$('#exit').onclick=()=>{if(!currentUser){if(isDesktop())window.pywebview.api.close();else toast('Puedes cerrar esta pestaña. Entra con tu usuario para detener la aplicación.');return}openModal(modalTitle('Cerrar esta aplicación','Las cuentas quedan guardadas. La otra aplicación seguirá funcionando.')+'<div class="form-actions"><button class="button secondary" data-close>Continuar</button><button class="button primary" id="shutdown">Cerrar aplicación</button></div>');$('#shutdown').onclick=async()=>{await pendingChain;await api('shutdown',{});closeModal();$('#main').innerHTML=empty('Marchan2 está cerrado','Abre de nuevo su ejecutable para continuar.');$('#navigation').innerHTML='';$('#user-switch').hidden=true;if(isDesktop())window.pywebview.api.close()}};
function clock(){$('#clock').textContent=new Date().toLocaleTimeString('es-ES',{hour:'2-digit',minute:'2-digit'})}clock();setInterval(clock,30000);
document.addEventListener('DOMContentLoaded',()=>boot());

/* Desktop window, theme and full screen. */
function isDesktop(){return !!window.pywebview?.api?.close}
function setTheme(theme){document.documentElement.dataset.theme=theme;try{localStorage.setItem('marchan-theme',theme)}catch(e){}}
$('#theme-toggle').onclick=()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark');
function toggleFullscreen(){if(isDesktop())return window.pywebview.api.toggle_fullscreen();if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.().catch(()=>toast('Pantalla completa no disponible.',true))}
$('#fullscreen-toggle').onclick=toggleFullscreen;
document.addEventListener('keydown',e=>{if(e.key==='F11'){e.preventDefault();toggleFullscreen()}});
window.addEventListener('pywebviewready',()=>document.body.classList.add('desktop-app'));

/* Comandero móvil: emparejamiento del dispositivo */
function renderPairing(){document.body.classList.add('login-mode');$('#navigation').innerHTML='';$('#user-switch').hidden=true;$('#heading').innerHTML='Comandero móvil<span>.</span>';
  $('#main').innerHTML=`<section class="panel pair-panel"><span class="eyebrow">EMPAREJAR ESTE MÓVIL</span><h2>Introduce el código del TPV</h2><p class="muted">En el TPV principal: Otros → Comandero móvil. Solo hay que hacerlo una vez por móvil.</p><form id="pair-form"><label>NOMBRE DEL MÓVIL<input id="pair-name" maxlength="40" placeholder="Móvil de Ana" required></label><label>CÓDIGO DE 6 CIFRAS<input id="pair-code" ${padOnly()} maxlength="6" pattern="[0-9]{6}" required autocomplete="one-time-code"></label>${keypad('pair-code')}<p id="pair-error" class="inline-error" role="alert"></p><button class="button primary wide">Emparejar</button></form></section>`;
  $('#pair-form').onsubmit=async e=>{e.preventDefault();try{const res=await fetch('/api/pair',{method:'POST',headers:{'Content-Type':'application/json','X-Marchan2-Token':token},body:JSON.stringify({code:$('#pair-code').value,name:$('#pair-name').value})});const r=await res.json();if(!res.ok)throw Error(r.error);try{localStorage.setItem('marchan-device',r.device_token);navigator.storage?.persist?.()}catch(err){}toast('Móvil emparejado: '+r.name);boot()}catch(err){$('#pair-error').textContent=err.message;$('#pair-code').value=''}}}

/* PIN con el teclado del ordenador aunque el campo no tenga el foco (TPV y Administración). */
document.addEventListener('keydown',e=>{if(e.ctrlKey||e.altKey||e.metaKey)return;
  const pin=$('#login-pin');
  if(pin&&$('#modal').open&&document.activeElement!==pin){
    if(/^[0-9]$/.test(e.key)&&pin.value.length<8){pin.value+=e.key;pin.dispatchEvent(new Event('input',{bubbles:true}));e.preventDefault();return}
    if(e.key==='Backspace'){pin.value=pin.value.slice(0,-1);pin.dispatchEvent(new Event('input',{bubbles:true}));e.preventDefault();return}
    if(e.key==='Enter'){$('#login-form')?.requestSubmit();e.preventDefault();return}}
});
