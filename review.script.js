{
const PINS = __PINMAP__;
const CHIP = __CHIPMAP__;
// [ref, part, package, qty, lcsc, jlc, unit $, block]
const BOM = [
 ["U1, U_GPU","RP2350B","QFN-80 10×10",2,"C42415655","ext",1.258,"Two RP2350B chips"],
 ["U_FL ×2","GD25Q128ESIG 16 MB QSPI flash","SOP-8 208 mil",2,"C2758105","ext",1.4854,"Flash + PSRAM"],
 ["U_PS ×2","APS6404L-3SQR-ZR 8 MB PSRAM","USON-8",2,"C3040877","ext",2.5786,"Flash + PSRAM"],
 ["Y1, Y_GPU","12 MHz crystal X322512MSB4SI","3225",2,"C9002","basic",0.1009,"Two RP2350B chips"],
 ["L_CORE ×2","3.3 µH core-regulator inductor (AOTA-B201610S3R3-101-T, price to verify)","2016",2,"verify","ext",0.15,"Two RP2350B chips"],
 ["J1, J2","Hirose DF40C-100DP-0.4V(51), module underside","100-pin plug",2,"C531031","ext",1.1112,"CM4 connectors"],
 ["U_3V3, U_1V8, U_GPU","TPS563201DDCR buck, 3 A","SOT-23-6 thin",3,"C116592","ext",0.0703,"Power"],
 ["L_BUCK ×3","2.2 µH, 1.9 A, 1.2 mm tall (WPN252012H2R2MT)","1008",3,"C279927","ext",0.0456,"Power"],
 ["U_ETH","WCH CH390D Ethernet MAC + PHY","QFN-20 3×3",1,"C41380359","ext",1.2385,"Ethernet"],
 ["Y_ETH","25 MHz crystal X322525MOB4SI, 12 pF","3225",1,"C9006","basic",0.104,"Ethernet"],
 ["U_WIFI","ESP32-C3-MINI-1U-N4, certified, U.FL antenna socket","13.2×12.5 mm",1,"C2911374","ext",3.1334,"Wi-Fi + Bluetooth"],
 ["D_ESD ×7","RCLAMP0524P 4-line ESD, 0.35 pF (2 per HDMI port for video, 1 per port for DDC/HPD/CEC, 1 for USB)","DFN-10",7,"C316044","ext",0.0617,"ESD protection"],
 ["Q_ACT","2N7002 (activity LED, open-drain)","SOT-23",1,"C8545","basic",0.0155,"Small parts"],
 ["D_CPU, D_GPU","Status LEDs","0603",2,"C2286","basic",0.0073,"Small parts"],
 ["R, C","About 100 resistors and capacitors (decoupling, pull-ups, 270 Ω × 16, 27 Ω × 2, dividers, buck caps)","0402 / 0603 / 0805",1,"basic","basic",0.70,"Small parts"]
];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const money=v=>'$'+v.toFixed(2);
const own=r=>(r.assign.startsWith('CH390D')||r.assign.startsWith('ESP32'))?'ETH':r.assign==='GND'?'GND':r.assign==='NC'?(r.risk.startsWith('HIGH')?'RISK':'NC'):r.assign.startsWith('CPU')?'CPU':r.assign.startsWith('GPU')?'GPU':'PWR';
const byPin={};PINS.forEach(r=>byPin[r.pin]=r);
function strip(id,base){const el=document.getElementById(id);let h='';
 for(const row of [1,0])for(let c=0;c<50;c++){const p=base+c*2+(row?0:1);const r=byPin[p];const o=own(r);
  h+=`<button class="pad ${o}${r.risk==='LOW'?' LOW':''}" title="${p} ${esc(r.signal)} → ${esc(r.assign)}" aria-label="Pin ${p} ${esc(r.signal)}" data-p="${p}"></button>`;}
 el.innerHTML=h;}
strip('s1',1);strip('s2',101);
const cnt={CPU:0,ETH:0,GPU:0,PWR:0,GND:0,NC:0,RISK:0};PINS.forEach(r=>cnt[own(r)]++);
document.getElementById('tally').innerHTML=[["CPU",cnt.CPU,"CPU signals"],["ETH",cnt.ETH,"Ethernet / Wi-Fi chips"],["GPU",cnt.GPU,"GPU signals"],["PWR",cnt.PWR,"power and resistor ties"],["GND",cnt.GND,"ground"],["NC",cnt.NC+cnt.RISK,`no-connect (${cnt.RISK} unsafe to drive)`]].map(([k,n,l])=>`<div><b>${n}</b><small>${l}</small></div>`).join('');
const tb=document.querySelector('#pt tbody');
tb.innerHTML=PINS.map(r=>{const o=own(r);return `<tr id="p${r.pin}" data-o="${o}" data-r="${r.risk==='OK'||r.risk==='—'?'':'risk'}"><td data-l="Pin" class="num">${r.pin}</td><td data-l="CM4 signal">${esc(r.signal)}</td><td data-l="Connection" class="own ${o}">${esc(r.assign)}</td><td data-l="Function">${esc(r.func)}${r.note?`<br><span class="meta">${esc(r.note)}</span>`:''}</td><td data-l="Reset">${esc(r.reset)}</td><td data-l="Risk" class="risk-${r.risk.split(' ')[0]}">${esc(r.risk)}</td></tr>`}).join('');
let filt='all';
function apply(){const q=document.getElementById('q').value.trim().toLowerCase();
 tb.querySelectorAll('tr').forEach(tr=>{const o=tr.dataset.o;let ok=filt==='all'||(filt==='risk'?tr.dataset.r==='risk':filt==='NC'?(o==='NC'||o==='RISK'):o===filt);
  if(ok&&q)ok=tr.textContent.toLowerCase().includes(q);tr.hidden=!ok;});}
document.getElementById('flt').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;filt=b.dataset.f;
 document.querySelectorAll('#flt button').forEach(x=>x.setAttribute('aria-pressed',x===b));apply();});
document.getElementById('q').addEventListener('input',apply);
document.querySelectorAll('.strip').forEach(s=>s.addEventListener('click',e=>{const b=e.target.closest('.pad');if(!b)return;
 filt='all';document.querySelectorAll('#flt button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.f==='all'));document.getElementById('q').value='';apply();
 tb.querySelectorAll('tr.hl').forEach(t=>t.classList.remove('hl'));const tr=document.getElementById('p'+b.dataset.p);tr.classList.add('hl');
 const box=tr.closest('.tall');box.scrollTop=tr.offsetTop-40;box.scrollIntoView({block:'nearest',behavior:'smooth'});}));
for(const c of ['CPU','GPU'])document.querySelector(`#${c.toLowerCase()}T tbody`).innerHTML=CHIP[c].map((u,g)=>{const onConn=u.startsWith('CM4 pin');return `<tr><td class="num">${g}${g>=40?' <span class="meta">ADC'+(g-40)+'</span>':''}</td><td${onConn?` class="own ${c}"`:''}>${esc(u)}</td></tr>`}).join('');
// cost
const blocks={};let total=0;
BOM.forEach(b=>{const v=b[3]*b[6];total+=v;(blocks[b[7]]=blocks[b[7]]||{v:0,p:[]}).v+=v;blocks[b[7]].p.push(b[1].split(' (')[0].split(',')[0]);});
const order=Object.entries(blocks).sort((a,b)=>b[1].v-a[1].v);
document.getElementById('costT').innerHTML=order.map(([k,o])=>`<tr><td data-l="Block">${esc(k)}</td><td data-l="Parts">${esc(o.p.join(' · '))}</td><td data-l="Per module" class="num">${money(o.v)}</td></tr>`).join('')+`<tr><td data-l="Block"><b>Total</b></td><td data-l="Parts">${BOM.length} line items</td><td data-l="Per module" class="num" style="font-size:18px">${money(total)}</td></tr>`;
const mx=order[0][1].v;
document.getElementById('costBars').innerHTML=order.map(([k,o])=>`<div style="display:grid;grid-template-columns:minmax(8em,11em) 1fr auto;gap:8px;align-items:center;font-size:14px;margin:4px 0"><span>${esc(k)}</span><span style="background:var(--cpu);height:14px;border-radius:2px;width:${(o.v/mx*100).toFixed(1)}%"></span><span class="num" style="font-weight:600;font-variant-numeric:tabular-nums">${money(o.v)}</span></div>`).join('');
document.getElementById('bom').innerHTML=BOM.map(b=>`<tr><td data-l="Ref">${esc(b[0])}</td><td data-l="Part">${esc(b[1])}</td><td data-l="Package">${esc(b[2])}</td><td data-l="Qty" class="num">${b[3]}</td><td data-l="LCSC">${esc(b[4])}</td><td data-l="JLC" class="${b[5]==='basic'?'basic':'ext'}">${esc(b[5])}</td><td data-l="Each" class="num">${b[1].startsWith('About')?'est.':money(b[6])}</td><td data-l="Line" class="num">${money(b[3]*b[6])}</td></tr>`).join('');
}
