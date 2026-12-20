// Site Posto do Pescador: partes que mudam sozinhas
// Cores dos cartões: tons escurecidos da marca para o texto branco ter contraste
// mínimo de 4,5:1 (WCAG AA); no laranja de Aruanã o texto é preto (8,3:1).
// 1) "Aberto agora" por unidade, pelo horário de Brasília
// 2) Faixa da estação: contagem da Piracema ou aviso de temporada
// 3) Novidades: lê novidades.json e mostra só o que já chegou na data

const UNIDADES = [
  { nome: "São José dos Bandeirantes", cidade: "Nova Crixás – GO", cor: "#0D7F71", texto: "#fff", abre: 6, fecha: 20,
    combustiveis: ["Gasolina comum", "Etanol", "Diesel S-500", "Diesel S-10"],
    extras: ["Conveniência, gelo e bebida gelada", "Calibrador grátis 24 h"],
    whats: "5562996214440", fone: "(62) 99621-4440", email: "bandeirantes@postodopescador.com.br",
    mapa: "https://maps.app.goo.gl/VE1pm1Dfs6dBkj6K8" },
  { nome: "Luiz Alves", cidade: "São Miguel do Araguaia – GO", cor: "#17739A", texto: "#fff", abre: 6, fecha: 20,
    combustiveis: ["Gasolina comum", "Etanol", "Diesel S-500", "Diesel S-10"],
    extras: ["Conveniência, gelo e bebida gelada", "Calibrador grátis 24 h"],
    whats: "5562998505171", fone: "(62) 99850-5171", email: "luizalves@postodopescador.com.br",
    mapa: "https://maps.app.goo.gl/JGFDQQbQcoysLXqv9" },
  { nome: "Aruanã", cidade: "Aruanã – GO", cor: "#F4A11D", texto: "#1A1A1A", abre: 6, fecha: 22,
    combustiveis: ["Gasolina comum", "Gasolina aditivada", "Etanol", "Diesel S-500", "Diesel S-10"],
    extras: ["Carregador elétrico 30 kW + 22 kW (24 h)", "Liqui Moly", "Anzóis encastoados Big Hook", "Conveniência, gelo e bebida gelada"],
    whats: null, fone: "(62) 99615-1030", tel: "+5562996151030", email: "aruana@postodopescador.com.br",
    mapa: "https://maps.app.goo.gl/KfT3nqnAK6ZhgGzn8" }
];

// Hora de Brasília, independente de onde o visitante está
function agoraBrasilia() {
  const p = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo",
    year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
    .formatToParts(new Date()).reduce((o, x) => (o[x.type] = x.value, o), {});
  return { data: `${p.year}-${p.month}-${p.day}`, ano: +p.year, mes: +p.month, dia: +p.day, h: +p.hour, m: +p.minute };
}

function montarUnidades() {
  const t = agoraBrasilia();
  const hora = t.h + t.m / 60;
  document.getElementById("cards-unidades").innerHTML = UNIDADES.map(u => {
    const aberto = hora >= u.abre && hora < u.fecha;
    const status = aberto
      ? `<span class="status aberto"><span class="bola"></span>Aberto agora · fecha às ${u.fecha}h</span>`
      : `<span class="status fechado"><span class="bola"></span>Fechado · abre às 0${u.abre}h</span>`;
    const contato = u.whats
      ? `<a class="btn btn-verde" href="https://wa.me/${u.whats}" target="_blank" rel="noopener">WhatsApp ${u.fone}</a>`
      : `<a class="btn btn-verde" href="tel:${u.tel}">Ligar ${u.fone}</a>`;
    return `<article class="unid">
      <div class="unid-topo" style="background:${u.cor};color:${u.texto}"><h3>${u.nome}</h3><p>${u.cidade} · todos os dias, 0${u.abre}h às ${u.fecha}h</p></div>
      <div class="unid-corpo">
        ${status}
        <ul>${u.combustiveis.map(c => `<li>${c}</li>`).join("")}${u.extras.map(c => `<li>${c}</li>`).join("")}</ul>
        ${u.whats ? "" : `<span class="mail">Só ligação (sem WhatsApp)</span>`}
        <span class="mail">${u.email}</span>
        <div class="acoes">${contato}<a class="btn btn-claro-verde" href="${u.mapa}" target="_blank" rel="noopener">Como chegar</a></div>
      </div></article>`;
  }).join("");
}

// Piracema: 01/11 a 28/02 (pesca proibida). Fora dela, temporada.
function montarFaixa() {
  const t = agoraBrasilia();
  const el = document.getElementById("faixa");
  const naPiracema = t.mes >= 11 || t.mes <= 2;
  if (naPiracema) {
    const anoFim = t.mes >= 11 ? t.ano + 1 : t.ano;
    const hoje = Date.UTC(t.ano, t.mes - 1, t.dia);
    const volta = Date.UTC(anoFim, 2, 1); // 01/03
    const dias = Math.round((volta - hoje) / 86400000);
    el.className = "faixa piracema";
    el.innerHTML = `🐟 Piracema: pesca proibida até 28/02. Faltam <span class="num">${dias}</span> dias para a pesca voltar.`;
  } else {
    el.className = "faixa temporada";
    el.innerHTML = `🎣 Temporada aberta no Araguaia. Abasteça o carro e o barco com combustível testado.`;
  }
}

function fmtData(iso) {
  const [a, m, d] = iso.split("-");
  const meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  return `${+d} ${meses[+m - 1]} ${a}`;
}

async function montarNovidades() {
  const grade = document.getElementById("grade-novidades");
  try {
    const r = await fetch("novidades.json?t=" + Date.now(), { cache: "no-store" });
    const dados = await r.json();
    const t = agoraBrasilia();
    const hoje = t.data;
    const agora = `${hoje} ${String(t.h).padStart(2, "0")}:${String(t.m).padStart(2, "0")}`;
    const quando = i => `${i.data} ${i.hora || "00:00"}`;
    // "hora" (opcional): entra no site na mesma hora do post no Instagram.
    // "ate" (opcional): último dia em que a novidade aparece. Evita arte vencida
    // (ex.: contagem regressiva com número que fica errado no dia seguinte).
    const lista = dados.itens.filter(i => quando(i) <= agora && (!i.ate || i.ate >= hoje))
      .sort((a, b) => quando(b).localeCompare(quando(a))).slice(0, 8);
    grade.innerHTML = lista.map((i, n) => `<article class="nov">
      <img src="${i.imagem}" alt="${i.titulo}" loading="lazy">
      <div><span class="data">${fmtData(i.data)}</span>${n === 0 ? '<span class="selo">NOVO</span>' : ""}
      <h3>${i.titulo}</h3><p>${i.texto}</p></div></article>`).join("");
    // aparecem com animação ao rolar a página
    const obs = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("vis"); obs.unobserve(e.target); } }), { threshold: .15 });
    grade.querySelectorAll(".nov").forEach((c, i) => { c.style.transitionDelay = (i % 4) * 90 + "ms"; obs.observe(c); });
  } catch (e) {
    grade.innerHTML = `<p class="sec-sub">Veja as novidades no nosso Instagram.</p>`;
  }
}

montarUnidades();
montarFaixa();
montarNovidades();
setInterval(montarUnidades, 60000); // atualiza o "aberto agora" a cada minuto
