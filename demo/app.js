/* matricula-prazo-api — quadro de avisos da secretaria.
   Consome demo-data.json (mesma base da API). DOM só com textContent e
   createElement: nenhuma inserção de HTML, nenhum dado sai da página. */
"use strict";

const $ = (id) => document.getElementById(id);
let DADOS = null;

function el(tag, classe, texto) {
  const node = document.createElement(tag);
  if (classe) node.className = classe;
  if (texto !== undefined) node.textContent = texto;
  return node;
}

function formatarData(iso) {
  if (!iso) return "não confirmado na fonte";
  const [ano, mes, dia] = iso.split("-");
  return dia + "/" + mes + "/" + ano;
}

function statusJanela(janela, referencia) {
  const inicio = janela.inicio, fim = janela.fim;
  if (fim && referencia > fim) return { rotulo: "Encerrada", classe: "" };
  if (inicio && referencia < inicio) {
    const dias = Math.round((Date.parse(inicio) - Date.parse(referencia)) / 86400000);
    return { rotulo: "Abre em " + dias + "d", classe: "aguardando" };
  }
  if (fim) {
    const dias = Math.round((Date.parse(fim) - Date.parse(referencia)) / 86400000);
    return { rotulo: dias === 0 ? "Último dia" : "Aberta · fecha em " + dias + "d", classe: "aberta" };
  }
  return { rotulo: "Aberta", classe: "aberta" };
}

function cartaoJanela(janela, referencia) {
  const bloco = el("div", "janela");
  bloco.appendChild(el("h4", "", janela.rotulo));
  const st = statusJanela(janela, referencia);
  const prazo = el("p", "prazo",
    formatarData(janela.inicio) + " a " + formatarData(janela.fim) + " — " + st.rotulo.toLowerCase());
  bloco.appendChild(prazo);
  bloco.appendChild(el("p", "", "Sistema oficial: " + janela.sistema_oficial));
  const lista = el("ul");
  for (const doc of janela.documentos) lista.appendChild(el("li", "", doc));
  bloco.appendChild(lista);
  bloco.appendChild(el("p", "fonte", janela.documentos_nota));
  if (janela.observacao) bloco.appendChild(el("p", "", janela.observacao));
  bloco.appendChild(el("p", "fonte",
    "Fonte: " + janela.fonte + " · data da fonte: " + formatarData(janela.data_fonte)));
  return bloco;
}

function renderizar() {
  const uf = $("uf").value, etapa = $("etapa").value, referencia = $("referencia").value;
  const quadro = $("quadro");
  quadro.replaceChildren();
  if (!referencia) { $("erro").textContent = "Informe a data de referência."; return; }
  $("erro").textContent = "";
  let cartoes = 0, janelas = 0;
  for (const item of DADOS.ufs) {
    if (uf && item.uf !== uf) continue;
    const visiveis = item.janelas.filter(
      (j) => !etapa || j.etapa === etapa || (j.etapas_alias || []).includes(etapa));
    if (etapa && !uf && item.status_dado !== "confirmado") continue;
    if (etapa && item.status_dado === "confirmado" && visiveis.length === 0) continue;
    // UF confirmada sem janela da etapa: estado vazio com próxima
    // ação, nunca cartão vazio fingindo aviso.
    if (uf && etapa && visiveis.length === 0) continue;
    const cartao = el("article", "cartao" + (item.status_dado === "confirmado" ? "" : " sem-dado"));
    cartao.appendChild(el("div", "sigla", item.uf + " · " + item.status_dado.replaceAll("-", " ")));
    cartao.appendChild(el("h3", "", item.nome));
    if (item.status_dado === "confirmado" && visiveis.length) {
      const st = statusJanela(visiveis[0], referencia);
      cartao.appendChild(el("span", "carimbo " + st.classe, st.rotulo));
    } else {
      cartao.appendChild(el("span", "carimbo", "Sem dado confirmado"));
    }
    if (item.nota) cartao.appendChild(el("p", "nota", item.nota));
    for (const janela of visiveis) { cartao.appendChild(cartaoJanela(janela, referencia)); janelas++; }
    quadro.appendChild(cartao);
    cartoes++;
  }
  $("vazio").hidden = cartoes > 0;
  quadro.setAttribute("aria-busy", "false");
  $("resumo").textContent = cartoes + " UF(s) no quadro · " + janelas +
    " janela(s) com fonte · referência " + formatarData(referencia) + ".";
}

function preencherFiltros() {
  const selUf = $("uf");
  const ufEscolhida = selUf.value;
  selUf.replaceChildren(new Option("Todas as UFs", ""));
  for (const item of DADOS.ufs) selUf.appendChild(new Option(item.uf + " — " + item.nome, item.uf));
  selUf.value = ufEscolhida;
  const selEtapa = $("etapa");
  const etapaEscolhida = selEtapa.value;
  selEtapa.replaceChildren(new Option("Todas as etapas", ""));
  for (const etapa of DADOS.etapas) selEtapa.appendChild(new Option(etapa.nome, etapa.slug));
  selEtapa.value = etapaEscolhida;
  $("referencia").value = new Date().toISOString().slice(0, 10);
  const confirmadas = DADOS.ufs.filter((u) => u.status_dado === "confirmado");
  $("contador-ufs").textContent = String(DADOS.ufs.length);
  $("contador-confirmadas").textContent = String(confirmadas.length);
  $("contador-janelas").textContent = String(
    confirmadas.reduce((total, u) => total + u.janelas.length, 0));
  $("versao-dados").textContent = DADOS.versao_dados + " (" + formatarData(DADOS.atualizado_em) + ")";
}

const EXEMPLOS = {
  mg: ["MG", "confirmacao"], rs: ["RS", "segunda-chamada"],
  "sem-dado": ["SP", ""], todas: ["", ""],
};

async function iniciar() {
  try {
    const resposta = await fetch("demo-data.json");
    if (!resposta.ok) throw new Error("demo-data.json indisponível");
    DADOS = await resposta.json();
  } catch (erro) {
    $("quadro").setAttribute("aria-busy", "false");
    $("quadro").replaceChildren();
    $("erro").textContent = "Não consegui carregar os dados do quadro. Recarregue a página.";
    return;
  }
  preencherFiltros();
  renderizar();
  $("formulario").addEventListener("submit", (evento) => { evento.preventDefault(); renderizar(); });
  $("uf").addEventListener("change", renderizar);
  $("etapa").addEventListener("change", renderizar);
  $("referencia").addEventListener("change", renderizar);
  for (const botao of document.querySelectorAll("[data-exemplo]")) {
    botao.addEventListener("click", () => {
      const [uf, etapa] = EXEMPLOS[botao.dataset.exemplo];
      $("uf").value = uf; $("etapa").value = etapa; renderizar();
    });
  }
}

iniciar();
