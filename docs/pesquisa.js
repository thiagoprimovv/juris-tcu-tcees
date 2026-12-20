"use strict";
const $ = (id) => document.getElementById(id);
const endpoint = $("url").textContent.trim();
const fmt = new Intl.NumberFormat("pt-BR");
const node = (tag, text, cls) => {
  const el = document.createElement(tag);
  if (text != null) el.textContent = text;
  if (cls) el.className = cls;
  return el;
};
let id = 0, versao, conectado;
const espere = "O serviço está com muitas consultas. Aguarde um minuto e tente de novo.";
async function rpc(method, params, aviso = false) {
  const msg = {jsonrpc:"2.0", method, params};
  if (!aviso) msg.id = ++id;
  const headers = {"Content-Type":"application/json", "Accept":"application/json, text/event-stream"};
  if (versao) headers["MCP-Protocol-Version"] = versao;
  const r = await fetch(endpoint, {
    method:"POST", credentials:"omit", mode:"cors", referrerPolicy:"no-referrer",
    headers, body:JSON.stringify(msg), signal:AbortSignal.timeout(23000)
  });
  if (r.status === 429) throw Error(espere);
  if (!r.ok) throw Error();
  if (aviso) return;
  const json = await r.json();
  if (json.error || !json.result || json.id !== msg.id) throw Error();
  return json.result;
}
async function iniciar() {
  const init = await rpc("initialize", {protocolVersion:"2025-06-18",capabilities:{},
    clientInfo:{name:"juris-tcu-tcees-web",version:"1.0"}});
  versao = init.protocolVersion;
  await rpc("notifications/initialized",{},true);
}
async function consultar(name, args={}) {
  if (!conectado) conectado = iniciar().catch(e => { conectado = null; versao = null; throw e; });
  await conectado;
  const r = await rpc("tools/call", {name, arguments:args});
  if (r.isError) {
    if (/limite de consultas|ocupado/i.test(r.content?.[0]?.text || "")) throw Error(espere);
    throw Error();
  }
  return r.structuredContent ?? JSON.parse(r.content[0].text);
}

function fonte(bloco, href, texto) {
  if (!href) return;
  let url;
  try { url = new URL(href); } catch { return; }
  if (!["http:","https:"].includes(url.protocol) || !/(^|\.)(tcu\.gov\.br|tcees\.tc\.br|st[fj]\.jus\.br|planalto\.gov\.br|in\.gov\.br|aneel\.gov\.br|saude\.gov\.br)$/i.test(url.hostname)) return;
  const a = node("a", texto + " ↗");
  a.href = url.href;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  bloco.append(a);
}

function cartao(item) {
  const ref = item.referencias[0];
  const card = node("article");
  card.append(node("span", ref.tribunal_decisao || "Tribunal não identificado", "tag"),
    node("h3",ref.deliberacao || item.titulo || item.id),
    node("p",item.enunciado || item.titulo));
  for (const r of item.referencias) {
    const grupo = node("div",null,"fonte");
    grupo.append(node("span",[r.tribunal_publicador, r.serie, r.edicao && "nº " + r.edicao,
      r.ano, r.pagina_inicio && "p. " + r.pagina_inicio].filter(Boolean).join(" · ")));
    const datas = [[r.data_publicacao_boletim,"Publicação do boletim"],
      [!r.data_publicacao_boletim && r.data_cabecalho,"Referência pelo cabeçalho"],
      [r.data_publicacao_decisao,"Publicação da decisão"], [r.data_julgamento,"Julgamento"]];
    for (const [dia,rotulo] of datas) if (dia) grupo.append(node("span",rotulo+" em "+dia.split("-").reverse().join("/")));
    if (!r.data_referencia) grupo.append(node("span","Sem data de referência"));
    if (r.data_primeira_coleta) grupo.append(node("span","Primeira observação em "+new Date(r.data_primeira_coleta).toLocaleDateString("pt-BR",{timeZone:"America/Sao_Paulo"})));
    (r.urls_complementares || []).forEach((url,i)=>fonte(grupo,url,"Fonte complementar "+(i+1)));
    fonte(grupo, r.url_boletim, "Boletim");
    (r.urls_decisao || []).forEach((url,i,lista)=>fonte(grupo,url,lista.length === 1 ? "Decisão" : "Referência " + (i+1)));
    card.append(grupo);
  }
  return card;
}
const form = $("busca"), termo = $("termo"), ano = $("ano"), tribunal = $("tribunal");
const submit = form.querySelector("button");
const exemplos = document.querySelectorAll(".exemplos button");
for (let a = Math.max(2026, new Date().getFullYear()); a >= 2021; a--) ano.add(new Option(a,a));
let atual = null, ocupado = false;
async function buscar(args) {
  if (ocupado) return;
  ocupado = true;
  const controles = [...form.elements, ...exemplos, $("anterior"), $("proxima"), $("limpar")];
  const estados = controles.map(c => c.disabled);
  controles.forEach(c => c.disabled = true);
  $("situacao").textContent = "Consultando os boletins…";
  form.setAttribute("aria-busy","true");
  try {
    const res = await consultar("buscar_jurisprudencia",args);
    const cards = res.resultados.map(cartao);
    $("itens").replaceChildren(...cards);
    $("situacao").textContent = "";
    $("resultados").hidden = false;
    $("titulo").textContent = cards.length ? "Resultados" : "Nenhum resultado";
    const resumo = [args.consulta && "“" + args.consulta + "”", args.tribunal, args.ano_inicio, args.publicador, args.edicao && "Edição "+args.edicao, "Acervo"].filter(Boolean).join(" · ");
    $("criterio").textContent = resumo + (cards.length
      ? " · " + fmt.format(res.total_resultados) + " " + (res.total_resultados===1?"registro encontrado":"registros encontrados") + ". Confira os links oficiais."
      : " · Tente um termo mais curto ou amplie os filtros.");
    $("pagina").textContent = "Página " + args.pagina + " de " + Math.max(1,Math.ceil(res.total_resultados / args.limite));
    $("pagina").parentElement.hidden = !res.mais_resultados && args.pagina === 1;
    atual = args;
    estados[controles.indexOf($("anterior"))] = args.pagina === 1;
    estados[controles.indexOf($("proxima"))] = !res.mais_resultados;
    $("titulo").focus({preventScroll:true});
    $("resultados").scrollIntoView({block:"start"});
  } catch (e) {
    $("situacao").textContent = e.message === espere ? espere : "Não foi possível consultar os boletins agora. Tente novamente em instantes.";
    $("situacao").scrollIntoView({block:"center"});
    if (args.pagina === 1) $("resultados").hidden = true;
  } finally {
    controles.forEach((c,i)=>c.disabled=estados[i]);
    ocupado = false;
    form.removeAttribute("aria-busy");
  }
}
function sincronizarDatas() {
  const semData = $("tipoData").value.startsWith("sem_");
  $("inicio").disabled = $("fim").disabled = semData;
  $("inicio").max = $("fim").value;
  $("fim").min = $("inicio").value;
}
for (const k of ["tipoData","inicio","fim"]) $(k).addEventListener("change",sincronizarDatas);
form.addEventListener("submit", e => {
  e.preventDefault();
  const consulta = termo.value.trim();

  const args = {consulta, limite:5, pagina:1, agrupar:false};
  if (tribunal.value) args.tribunal = tribunal.value;
  if (ano.value) args.ano_inicio = args.ano_fim = Number(ano.value);
  if ($("publicador").value) args.publicador = $("publicador").value;
  if ($("edicao").value) args.edicao = Number($("edicao").value);
  const tipo = $("tipoData").value;
  if (tipo.startsWith("sem_")) args[tipo] = true;
  else for (const k of ["inicio","fim"]) if ($(k).value) args["data_"+tipo+"_"+k] = $(k).value;
  buscar(args);
});
submit.disabled = false;
exemplos.forEach(btn => btn.addEventListener("click",()=>{
  termo.value = btn.textContent;
  form.requestSubmit();
}));
$("anterior").onclick = ()=>buscar({...atual, pagina:atual.pagina - 1});
$("proxima").onclick = ()=>buscar({...atual, pagina:atual.pagina + 1});
$("limpar").onclick = ()=>{
  form.reset(); sincronizarDatas(); atual=null; $("itens").replaceChildren(); $("resultados").hidden=true;
  $("situacao").textContent=""; termo.focus(); $("pesquisa").scrollIntoView();
};
let voltar;
$("copiar").onclick = async ()=>{
  const txt = $("copiar").querySelector("span");
  try {
    await navigator.clipboard.writeText(endpoint);
    txt.textContent = "Copiado";
  } catch {
    const sel = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents($("url"));
    sel.removeAllRanges(); sel.addRange(range);
    txt.textContent = "Copie o texto";
  }
  clearTimeout(voltar);
  voltar = setTimeout(()=>txt.textContent="Copiar",2600);
};
async function acervo() {
  try {
    const c = await consultar("consultar_cobertura");
    $("series").replaceChildren(...c.series.map(s=>{
      const box = node("div",null,"serie");
      box.append(node("b",fmt.format(s.registros)),node("span",s.publicador + " · " + s.serie));
      return box;
    }));
    const data = new Date(c.atualizado_em).toLocaleDateString("pt-BR",{timeZone:"America/Sao_Paulo"});
    $("atual").textContent = fmt.format(c.registros) + " registros no índice atualizado em " + data + ".";
  } catch { $("atual").textContent = "Contagem de registros indisponível no momento."; }
}
if ("IntersectionObserver" in window) {
  const obs = new IntersectionObserver(([entry])=>{
    if (entry.isIntersecting) {obs.disconnect();acervo();}
  });
  obs.observe($("acervo"));
} else { acervo(); }
