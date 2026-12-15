"""Página do ARA 694: mesa de escritório — bandejas de entrada/saída
como foco, máquina de escrever no meio. Sem CDN, tudo embutido."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 694 · Automações de Trabalho</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;
background:#8a6a45;background-image:repeating-linear-gradient(90deg,#8a6a45 0 90px,#84643f 90px 92px);color:#3a2e1f}
.mesa{max-width:1180px;margin:0 auto;padding:26px 18px 40px}
h1{color:#f7ecd2;margin:0;font-size:30px;text-shadow:0 2px 0 #5d4526}
.sub{color:#ecd9ae;margin:6px 0 20px}
.tampo{display:grid;grid-template-columns:1fr 1.25fr 1fr;gap:22px;align-items:start}
@media(max-width:900px){.tampo{grid-template-columns:1fr}}
.bandeja{background:#4c4c4c;border-radius:10px;padding:10px 10px 14px;
box-shadow:inset 0 0 0 3px #333,0 10px 18px rgba(0,0,0,.35)}
.bandeja h2{color:#f0e6cf;font-size:16px;letter-spacing:2px;text-align:center;margin:4px 0 10px}
.pilha{min-height:300px;background:linear-gradient(#5a5a5a,#454545);border-radius:6px;padding:12px}
.papel{background:#fdf8ea;border-radius:2px;padding:12px 14px;margin-bottom:12px;
box-shadow:0 3px 6px rgba(0,0,0,.4);transform:rotate(-.6deg)}
.papel:nth-child(even){transform:rotate(.7deg)}
.papel b{display:block;font-size:15px}.papel span{font-size:13px;color:#7a6a52}
.papel button{margin-top:8px;font-family:inherit;cursor:pointer;border:2px solid #3e7c4f;
background:#eef6ee;color:#2c5c3a;border-radius:4px;padding:4px 12px;font-weight:bold}
.papel button.nao{border-color:#b3402e;background:#fbf0ec;color:#8c2f20}
.carimbo{display:inline-block;border:3px solid #3e7c4f;color:#3e7c4f;font-weight:bold;
letter-spacing:2px;padding:1px 8px;transform:rotate(-6deg);border-radius:4px;margin-top:6px}
.vazia{color:#cfc4a8;text-align:center;padding:40px 10px;font-style:italic}
.maquina{background:#2f3e46;border-radius:16px;padding:18px;box-shadow:0 14px 24px rgba(0,0,0,.45)}
.folha{background:#fdf8ea;min-height:330px;border-radius:3px;padding:20px 22px;
font-family:'Courier New',monospace;font-size:13.5px;white-space:pre-wrap;line-height:1.5;
box-shadow:0 -6px 0 #e8ddc2}
.teclas{display:flex;flex-wrap:wrap;gap:7px;justify-content:center;margin-top:16px}
.tecla{width:44px;height:44px;border-radius:50%;border:3px solid #c9c2b2;background:#1d262b;
color:#f0e6cf;font-family:'Courier New',monospace;font-size:16px;cursor:pointer}
.tecla:active{transform:translateY(2px)}
.acoes{display:flex;gap:10px;justify-content:center;margin-top:14px;flex-wrap:wrap}
.acoes button{font-family:inherit;font-weight:bold;cursor:pointer;border:none;border-radius:6px;
padding:10px 16px;background:#d98e2b;color:#2e1f08;box-shadow:0 4px 0 #9c6216}
.acoes button:active{transform:translateY(3px);box-shadow:0 1px 0 #9c6216}
.nota{color:#ecd9ae;text-align:center;margin-top:22px;font-size:14px}
</style></head><body><div class="mesa">
<h1>🗂️ ARA 694 · Automações de Trabalho</h1>
<p class="sub">Relatórios, atas e follow-ups sem esforço manual — a máquina escreve,
<b>você aprova</b> na bandeja. Nada é enviado a ninguém.</p>
<div class="tampo">
 <section class="bandeja"><h2>📥 ENTRADA · aguardando aprovação</h2>
  <div class="pilha" id="entrada"></div></section>
 <section class="maquina">
  <div class="folha" id="folha">Carregando a folha da máquina…</div>
  <div class="teclas" id="teclas"></div>
  <div class="acoes">
   <button onclick="gerar('relatorio')">⌨️ Gerar relatório</button>
   <button onclick="gerar('ata')">⌨️ Gerar ata</button>
   <button onclick="gerar('followup')">⌨️ Follow-ups</button>
  </div>
 </section>
 <section class="bandeja"><h2>📤 SAÍDA · aprovados</h2>
  <div class="pilha" id="saida"><p class="vazia">Nenhum documento aprovado ainda.<br>
  A bandeja de saída espera o seu carimbo.</p></div></section>
</div>
<p class="nota">100% local em 127.0.0.1:6940 · sem rede externa · segredos mascarados ·
integrações só com URL/credencial que você fornecer</p>
</div>
<script>
let seq=0;const docs={};
const teclas=document.getElementById('teclas');
'QWERTYUIOPASDFGHJKLÇZXCVBNM'.split('').forEach(c=>{
 const b=document.createElement('button');b.className='tecla';b.textContent=c;
 b.onclick=()=>{const f=document.getElementById('folha');f.textContent+=c;f.scrollTop=f.scrollHeight};
 teclas.appendChild(b);});
function papel(d,naSaida){
 const el=document.createElement('div');el.className='papel';
 el.innerHTML='<b></b><span></span>';el.querySelector('b').textContent=d.titulo;
 el.querySelector('span').textContent=d.tipo+' · documento nº '+d.id;
 if(naSaida){const c=document.createElement('div');c.className='carimbo';
  c.textContent='APROVADO ✓';el.appendChild(document.createElement('br'));el.appendChild(c);}
 else{const sim=document.createElement('button');sim.textContent='✓ Aprovar';
  sim.onclick=()=>decidir(d.id,true);
  const nao=document.createElement('button');nao.className='nao';nao.textContent='✕ Rejeitar';
  nao.onclick=()=>decidir(d.id,false);
  el.append(document.createElement('br'),sim,' ',nao);}
 el.onclick=e=>{if(e.target.tagName!=='BUTTON')
  document.getElementById('folha').textContent=d.conteudo};
 return el;}
function desenhar(){
 const ent=document.getElementById('entrada'),sai=document.getElementById('saida');
 ent.innerHTML='';sai.innerHTML='';
 const pend=Object.values(docs).filter(d=>d.status==='pendente');
 const apr=Object.values(docs).filter(d=>d.status==='aprovado');
 if(!pend.length)ent.innerHTML='<p class="vazia">Bandeja de entrada vazia.<br>Gere um documento na máquina.</p>';
 pend.forEach(d=>ent.appendChild(papel(d,false)));
 if(!apr.length)sai.innerHTML='<p class="vazia">Nenhum documento aprovado ainda.</p>';
 apr.forEach(d=>sai.appendChild(papel(d,true)));}
function decidir(id,ok){docs[id].status=ok?'aprovado':'rejeitado';desenhar();}
async function gerar(tipo){
 const r=await fetch('/api/gerar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({tipo})});const d=await r.json();
 seq++;docs[seq]={id:seq,tipo,titulo:d.titulo,conteudo:d.conteudo,status:'pendente'};
 document.getElementById('folha').textContent=d.conteudo;desenhar();}
gerar('relatorio').then(()=>gerar('ata'));
</script></body></html>
"""
