'use strict';

const main = document.querySelector('#conteudo');
const dialog = document.querySelector('#artista-dialog');
const formatar = new Intl.NumberFormat('pt-BR');
const minutos = new Intl.NumberFormat('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const selecionados = new Set();
let navegacao;
let consultaArtista;
let origem = 'buscar';
let filtrosAtivos = [];
const percentual = new Intl.NumberFormat('pt-BR', { style: 'percent', maximumFractionDigits: 2 });
const chaveFavoritos = 'sintonia.favoritos';
const rotas = { buscar: 'Busca', resultados: 'Resultados', explorar: 'Explorar', favoritos: 'Favoritos' };
let favoritos = lerFavoritos();

function elemento(tag, classe = '', ...filhos) {
  const no = document.createElement(tag);
  no.className = classe;
  no.append(...filhos);
  return no;
}

function botao(texto, classe, acao) {
  const no = elemento('button', classe, texto);
  no.type = 'button';
  no.addEventListener('click', acao);
  return no;
}

function link(texto, href, classe) {
  const no = elemento('a', classe, texto);
  no.href = href;
  return no;
}

function mensagem(texto, erro = false) {
  const no = elemento('p', erro ? 'notice error' : 'notice', texto);
  no.setAttribute('role', erro ? 'alert' : 'status');
  return no;
}

async function consultar(caminho, parametros, sinal) {
  const url = new URL('/api/' + caminho, location.origin);
  url.search = new URLSearchParams(parametros);
  const resposta = await fetch(url, { signal: sinal });
  const dados = await resposta.json();
  if (!resposta.ok) throw new Error(dados.erro);
  return dados;
}

function parametrosArtistas() {
  return [...selecionados].map(nome => ['artista', nome]);
}

function sql(codigo, consulta) {
  const bloco = elemento('details', 'sql',
    elemento('summary', '', 'Ver SQL · ' + codigo),
    elemento('pre', '', consulta.sql + ';\n\nParâmetros: ' + JSON.stringify(consulta.parametros))
  );
  return bloco;
}

function busca(sinal) {
  main.replaceChildren(document.querySelector('#busca').content.cloneNode(true));
  const input = main.querySelector('#artista-busca');
  const escolhas = main.querySelector('#selecionados');
  const sugestoes = main.querySelector('#sugestoes');
  const trace = main.querySelector('#busca-sql');
  const status = main.querySelector('#busca-status');
  const recomendar = main.querySelector('#recomendar');
  let pendente;
  let atraso;
  let descobertaPendente;
  const painelDescoberta = elemento('section', 'panel stack discovery',
    elemento('h2', '', 'Descobrir artistas'));
  const sugestoesArtistas = elemento('div', 'stack');
  painelDescoberta.append(sugestoesArtistas);
  main.append(painelDescoberta);

  async function descobrir() {
    descobertaPendente?.abort();
    if (!selecionados.size) {
      sugestoesArtistas.replaceChildren(mensagem('Escolha artistas para ver sugestões de quem costuma aparecer nas mesmas playlists.'));
      return;
    }
    const requisicao = descobertaPendente = new AbortController();
    sugestoesArtistas.replaceChildren(mensagem('Buscando artistas relacionados…'));
    try {
      const dados = await consultar('descoberta', parametrosArtistas(), requisicao.signal);
      if (requisicao.signal.aborted) return;
      sugestoesArtistas.replaceChildren(sql('Descoberta', dados));
      if (!dados.linhas.length) sugestoesArtistas.append(mensagem('Nenhum artista sugerido para esta seleção.'));
      else sugestoesArtistas.append(lista(dados.linhas, r => {
        const adicionar = botao('Adicionar', 'secondary', () => selecionar(r.artista));
        adicionar.setAttribute('aria-label', 'Adicionar ' + r.artista);
        adicionar.disabled = selecionados.size >= 20;
        return elemento('div', 'between discovery-row',
          elemento('div', '', botao(r.artista, 'artist-link', () => abrirArtista(r.artista)),
            elemento('p', 'meta', formatar.format(r.playlists_compartilhadas) + ' playlists compartilhadas')),
          adicionar);
      }, 'stack', 6));
    } catch (erro) {
      if (!requisicao.signal.aborted) sugestoesArtistas.replaceChildren(mensagem(erro.message, true),
        botao('Tentar novamente', 'secondary', descobrir));
    }
  }

  function exibirEscolhas() {
    const chips = [...selecionados].map(nome => {
      const chip = botao(nome + ' ×', '', () => {
        selecionados.delete(nome);
        exibirEscolhas();
        input.focus();
        agendarBusca();
      });
      chip.setAttribute('aria-label', 'Remover ' + nome);
      return chip;
    });
    escolhas.replaceChildren(...chips);
    if (!chips.length) escolhas.append(elemento('p', '', 'Nenhum artista selecionado.'));
    recomendar.disabled = !chips.length;
    descobrir();
  }

  function selecionar(nome) {
    if (selecionados.size >= 20) {
      status.textContent = 'Você pode selecionar até 20 artistas.';
      sugestoes.replaceChildren(mensagem(status.textContent));
      return;
    }
    selecionados.add(nome);
    input.value = '';
    agendarBusca();
    exibirEscolhas();
    input.focus();
    status.textContent = nome + ' adicionado.';
  }

  function agendarBusca() {
    clearTimeout(atraso);
    pendente?.abort();
    const termo = input.value.trim();
    sugestoes.hidden = !termo;
    sugestoes.replaceChildren();
    status.textContent = '';
    if (!termo) return;
    trace.replaceChildren();
    sugestoes.append(mensagem('Buscando artistas…'));
    atraso = setTimeout(async () => {
      pendente = new AbortController();
      try {
        const dados = await consultar('artistas', { q: termo }, pendente.signal);
        trace.replaceChildren(sql('C1', dados));
        const opcoes = dados.linhas.map(r => {
          const opcao = botao(r.artista, '', () => selecionar(r.artista));
          opcao.append(elemento('small', '', formatar.format(r.qtd_faixas) + ' faixas'));
          opcao.disabled = selecionados.has(r.artista);
          return opcao;
        });
        sugestoes.replaceChildren(...opcoes);
        if (!opcoes.length) sugestoes.append(mensagem('Nenhum artista encontrado.'));
        status.textContent = formatar.format(opcoes.length) + ' sugestões.';
      } catch (erro) {
        if (erro.name !== 'AbortError') sugestoes.replaceChildren(mensagem(erro.message, true));
      }
    }, 220);
  }

  sinal.addEventListener('abort', () => {
    clearTimeout(atraso);
    pendente?.abort();
    descobertaPendente?.abort();
  }, { once: true });

  input.addEventListener('input', agendarBusca);
  input.addEventListener('keydown', evento => {
    if (evento.key === 'ArrowDown') {
      const primeira = sugestoes.querySelector('button:enabled');
      if (primeira) {
        evento.preventDefault();
        primeira.focus();
      }
    }
    if (evento.key === 'Enter' && input.value.trim()) {
      evento.preventDefault();
      sugestoes.querySelector('button:enabled')?.click();
    }
  });
  main.querySelector('#exemplo').addEventListener('click', () => {
    selecionados.clear();
    ['Rihanna', 'Drake', 'The Weeknd'].forEach(nome => selecionados.add(nome));
    input.value = '';
    agendarBusca();
    exibirEscolhas();
    recomendar.focus();
  });
  main.querySelector('#busca-form').addEventListener('submit', evento => {
    evento.preventDefault();
    if (selecionados.size) location.hash = 'resultados';
  });
  exibirEscolhas();
}

function capa(id, nome) {
  const no = elemento('span', 'cover', Array.from(nome.trim()).slice(0, 2).join('').toUpperCase() || '♫');
  no.style.setProperty('--hue', [261, 330, 174, 40, 207, 291][id % 6]);
  no.setAttribute('aria-hidden', 'true');
  return no;
}

function barra(valor, maximo, rotulo) {
  const no = elemento('progress');
  no.max = Math.max(1, maximo);
  no.value = valor;
  no.setAttribute('aria-label', rotulo);
  return no;
}

function lista(linhas, criarLinha, classe, tamanho) {
  const conjunto = elemento('div', classe);
  const bloco = elemento('div', '', conjunto);
  const mais = botao('Mostrar mais', 'secondary more', exibirLote);
  let posicao = 0;
  bloco.append(mais);
  exibirLote();
  return bloco;

  function exibirLote() {
    const focado = document.activeElement === mais;
    const novos = linhas.slice(posicao, posicao + tamanho).map(criarLinha);
    conjunto.append(...novos);
    posicao += novos.length;
    mais.hidden = posicao >= linhas.length;
    if (focado) {
      const primeiro = novos[0];
      (primeiro?.querySelector('a, button') ?? primeiro)?.focus();
    }
  }
}

function hrefPlaylist(id) {
  return '#playlist/' + id;
}

function linhaPlaylist(registro, detalhe) {
  const no = link('', hrefPlaylist(registro.id), 'list-row');
  no.append(capa(registro.id, registro.playlist), elemento('span', '', registro.playlist),
    elemento('small', '', detalhe));
  no.addEventListener('click', () => {
    dialog.close();
    if (location.hash === no.hash) montarRota();
  });
  return elemento('div', 'row-actions', no, botaoFavorito(registro.id, registro.playlist));
}

function idValido(id) {
  return Number.isInteger(id) && id >= 0 && id <= 0xffffffff;
}

function lerFavoritos() {
  try {
    const dados = JSON.parse(localStorage.getItem(chaveFavoritos));
    return new Set(Array.isArray(dados) ? dados.filter(idValido) : []);
  } catch {
    return new Set();
  }
}

window.addEventListener('storage', evento => {
  if (evento.key !== chaveFavoritos && evento.key !== null) return;
  favoritos = lerFavoritos();
  if (location.hash === '#favoritos') montarRota();
  else sincronizarFavoritos();
});

function sincronizarFavoritos() {
  for (const botao of document.querySelectorAll('[data-favorito]')) atualizarFavorito(botao);
}

function atualizarFavorito(botao) {
  const marcado = favoritos.has(Number(botao.dataset.favorito));
  botao.textContent = marcado ? '♥' : '♡';
  botao.setAttribute('aria-pressed', String(marcado));
}

function botaoFavorito(id, nome = 'playlist', aoRemover) {
  const botao = elemento('button', 'icon-button favorite');
  botao.type = 'button';
  botao.dataset.favorito = id;
  botao.setAttribute('aria-label', 'Favorito · ' + nome);
  atualizarFavorito(botao);
  botao.addEventListener('click', () => {
    const novos = lerFavoritos();
    const remover = novos.has(id);
    if (remover) novos.delete(id);
    else novos.add(id);
    try {
      localStorage.setItem(chaveFavoritos, JSON.stringify([...novos]));
    } catch {
      const status = main.querySelector('#status-favoritos') ?? mensagem('', true);
      status.id = 'status-favoritos';
      status.textContent = 'Não foi possível salvar os favoritos neste navegador.';
      if (!status.isConnected) main.prepend(status);
      return;
    }
    favoritos = novos;
    main.querySelector('#status-favoritos')?.remove();
    sincronizarFavoritos();
    if (remover) aoRemover?.();
  });
  return botao;
}

function compatibilidade(registro) {
  return elemento('div', 'compatibility stack',
    elemento('div', 'between meta', 'Compatibilidade',
      elemento('strong', 'metric', percentual.format(registro.compatibilidade / 100))),
    barra(registro.compatibilidade, 100, 'Compatibilidade percentual'));
}

function cartao(r, metrica, detalhes = [], aoRemover) {
  const abrir = link('', hrefPlaylist(r.id), 'card-top');
  abrir.append(capa(r.id, r.playlist), elemento('div', '',
    elemento('h2', '', r.playlist), elemento('p', 'meta', metrica)));
  return elemento('article', 'panel card',
    elemento('div', 'between card-actions', abrir, botaoFavorito(r.id, r.playlist, aoRemover)),
    ...detalhes);
}

function quantidade(valor, unidade) {
  return formatar.format(valor) + ' ' + unidade;
}

function dataLocal(data) {
  return data.split('-').reverse().join('/');
}

const ordens = [
  ['ocorrencias', 'Ocorrências compatíveis'],
  ['compatibilidade', 'Compatibilidade'],
  ['seguidores', 'Seguidores'],
  ['duracao', 'Duração total', r => minutos.format(r.duracao_ms / 60000) + ' min'],
  ['faixas', 'Quantidade de faixas', r => quantidade(r.total_faixas, 'faixas')],
  ['diversidade', 'Diversidade de artistas', r => quantidade(r.diversidade, 'artistas distintos')],
  ['modificacao', 'Última modificação', r => 'Modificada em ' + dataLocal(r.modified_at)],
];

function campoFiltros(rotulo, controle) {
  return elemento('label', '', elemento('span', '', rotulo), controle);
}

function seletor(nome, opcoes) {
  const select = elemento('select');
  select.name = nome;
  for (const [valor, rotulo] of opcoes) {
    const opcao = elemento('option', '', rotulo);
    opcao.value = valor;
    select.append(opcao);
  }
  return select;
}

function campoNumero(nome, rotulo, maximo, passo = '1') {
  const input = elemento('input');
  Object.assign(input, { name: nome, type: 'number', min: '0', max: String(maximo), step: passo });
  return campoFiltros(rotulo, input);
}

async function resultados(sinal) {
  const titulo = elemento('h1', '', 'Resultados');
  const painel = elemento('section', '',
    elemento('header', 'page-header', titulo, link('Editar busca', '#buscar', 'secondary')));
  main.replaceChildren(painel);
  if (!selecionados.size) {
    painel.append(mensagem('Escolha pelo menos um artista para ver recomendações.'));
    return;
  }

  const ordem = seletor('ordem', ordens);
  const direcao = seletor('direcao', [['desc', 'Decrescente'], ['asc', 'Crescente']]);
  const campos = [];
  for (const [chave, rotulo, passo] of [
    ['duracao', 'Duração (min)', '0.000001'], ['faixas', 'Faixas'], ['seguidores', 'Seguidores'],
  ]) {
    campos.push(campoNumero(chave + '_min', rotulo + ' · mínimo', 0xffffffff, passo),
      campoNumero(chave + '_max', rotulo + ' · máximo', 0xffffffff, passo));
  }
  campos.push(campoNumero('compatibilidade_min', 'Compatibilidade mínima (%)', 100, '0.000001'),
    campoFiltros('Tipo de playlist', seletor('tipo', [
      ['todas', 'Todas'], ['colaborativas', 'Colaborativas'], ['nao-colaborativas', 'Não colaborativas'],
    ])),
    campoFiltros('Presença de artistas', seletor('presenca', [
      ['algum', 'Pelo menos um selecionado'], ['todos', 'Todos os selecionados'],
    ])));
  const aplicar = elemento('button', 'primary', 'Aplicar');
  aplicar.type = 'submit';
  const avancados = elemento('details', 'advanced',
    elemento('summary', '', 'Filtros avançados'), elemento('div', 'filter-grid', ...campos));
  const form = elemento('form', 'panel stack filters',
    elemento('div', 'filter-grid', campoFiltros('Ordenar por', ordem), campoFiltros('Direção', direcao)),
    avancados, elemento('div', 'actions', aplicar, botao('Limpar filtros', 'secondary', () => {
      for (const input of form.querySelectorAll('.advanced input')) input.value = '';
      for (const select of form.querySelectorAll('.advanced select')) select.selectedIndex = 0;
      carregar();
    })));
  const saida = elemento('div', 'stack');
  painel.append(elemento('p', 'selection-note', [...selecionados].join(', ')), form, saida);
  const padroes = { ordem: 'ocorrencias', direcao: 'desc', tipo: 'todas', presenca: 'algum' };
  for (const [nome, valor] of filtrosAtivos) {
    form.elements.namedItem(nome).value = valor;
    if (nome !== 'ordem' && nome !== 'direcao') avancados.open = true;
  }
  let pendente;
  sinal.addEventListener('abort', () => pendente?.abort(), { once: true });
  form.addEventListener('submit', evento => {
    evento.preventDefault();
    carregar();
  });
  await carregar();

  async function carregar() {
    pendente?.abort();
    const requisicao = pendente = new AbortController();
    const opcoes = [...new FormData(form)].filter(([nome, valor]) => valor !== '' && valor !== padroes[nome]);
    const criterio = ordem.value;
    saida.replaceChildren(mensagem('Buscando playlists…'));
    try {
      const dados = await consultar('recomendacoes', [...parametrosArtistas(), ...opcoes], requisicao.signal);
      if (requisicao.signal.aborted) return;
      filtrosAtivos = opcoes;
      saida.replaceChildren(mensagem(quantidade(dados.linhas.length, dados.linhas.length === 1 ? 'playlist encontrada' : 'playlists encontradas')),
        sql('C2 e métricas', dados));
      if (!dados.linhas.length) {
        saida.append(mensagem('Nenhuma playlist corresponde à seleção e aos filtros aplicados.'));
        return;
      }
      const maximo = Math.max(...dados.linhas.map(r => r.faixas_dos_artistas));
      const formatarOrdem = ordens.find(([valor]) => valor === criterio)[2];
      saida.append(lista(dados.linhas, r => cartao(r, quantidade(r.num_followers, 'seguidores'), [
        ...(formatarOrdem ? [elemento('p', 'meta', formatarOrdem(r))] : []),
        elemento('div', 'stack',
          elemento('div', 'between meta', 'Ocorrências compatíveis',
            elemento('strong', 'metric', formatar.format(r.faixas_dos_artistas))),
          barra(r.faixas_dos_artistas, maximo, 'Ocorrências compatíveis em relação ao maior resultado')),
        compatibilidade(r),
      ]), 'collection', 24));
    } catch (erro) {
      if (!requisicao.signal.aborted) saida.replaceChildren(mensagem(erro.message, true));
    }
  }
}

const categorias = [
  ['populares', 'Mais populares', r => quantidade(r.num_followers, 'seguidores')],
  ['longas', 'Mais longas', r => minutos.format(r.duracao_ms / 60000) + ' min'],
  ['diversificadas', 'Mais diversificadas', r => quantidade(r.diversidade, 'artistas distintos')],
  ['editadas', 'Mais editadas', r => quantidade(r.num_edits, 'edições')],
  ['recentes', 'Modificadas mais recentemente', r => 'Modificada em ' + dataLocal(r.modified_at)],
  ['colaborativas', 'Colaborativas', r => 'Colaborativa · ' + quantidade(r.num_followers, 'seguidores')],
  ['menos-conhecidas', 'Menos conhecidas', r => quantidade(r.num_followers, 'seguidores')],
];

function tituloPagina(titulo, descricao = '') {
  return elemento('header', 'page-header', elemento('div', '',
    elemento('h1', '', titulo), ...(descricao ? [elemento('p', '', descricao)] : [])));
}

async function explorar(sinal) {
  const painel = elemento('div', 'stack');
  main.replaceChildren(tituloPagina('Explorar',
    'Seguidores, edições e datas correspondem à coleta histórica do dataset.'), painel);
  painel.append(mensagem('Carregando categorias…'));
  const dados = await consultar('explorar', {}, sinal);
  if (sinal.aborted) return;
  painel.replaceChildren(sql('Categorias de playlists', dados));
  for (const [chave, titulo, formatarMetrica] of categorias) {
    const linhas = dados.linhas.filter(r => r.categoria === chave);
    const criar = r => cartao(r, formatarMetrica(r));
    const grade = elemento('div', 'collection', ...linhas.map(criar));
    const status = elemento('div', 'stack');
    let inicio = linhas.length;
    const mais = botao('Mostrar mais', 'secondary more', async () => {
      mais.disabled = true;
      status.replaceChildren(mensagem('Carregando playlists…'));
      try {
        const lote = await consultar('explorar', { categoria: chave, inicio }, sinal);
        if (sinal.aborted) return;
        const novos = lote.linhas.map(criar);
        grade.append(...novos);
        inicio += novos.length;
        const sqlLote = sql(titulo + ' · lote até ' + inicio, lote);
        historico.append(sqlLote);
        status.replaceChildren();
        mais.hidden = inicio >= (lote.linhas[0]?.total ?? inicio);
        novos[0]?.querySelector('a').focus();
      } catch (erro) {
        if (!sinal.aborted) status.replaceChildren(mensagem(erro.message, true));
      } finally {
        mais.disabled = false;
      }
    });
    mais.setAttribute('aria-label', 'Mostrar mais · ' + titulo);
    mais.hidden = inicio >= (linhas[0]?.total ?? 0);
    const historico = elemento('div', 'stack');
    const secao = elemento('section', 'category', elemento('h2', '', titulo));
    secao.append(linhas.length ? grade : mensagem('Nenhuma playlist nesta categoria.'), mais, status, historico);
    painel.append(secao);
  }
}

async function mostrarFavoritos(sinal) {
  const painel = elemento('div', 'stack');
  main.replaceChildren(tituloPagina('Favoritos', 'Playlists salvas neste navegador.'), painel);
  const ids = [...favoritos];
  if (!ids.length) {
    painel.append(mensagem('Nenhuma playlist favoritada.'));
    return;
  }
  painel.append(mensagem('Carregando favoritos…'));
  const dados = await consultar('favoritos', ids.map(id => ['id', id]), sinal);
  if (sinal.aborted) return;
  const porId = new Map(dados.linhas.map(r => [r.id, r]));
  painel.replaceChildren(sql('Playlists favoritas', dados), lista(ids, id => {
    const registro = porId.get(id);
    if (registro) return cartao(registro, quantidade(registro.num_followers, 'seguidores'), [], montarRota);
    const nome = 'Playlist ' + id;
    return elemento('article', 'panel card', elemento('div', 'between',
      elemento('div', '', elemento('h2', '', nome), elemento('p', 'meta', 'Playlist indisponível.')),
      botaoFavorito(id, nome, montarRota)));
  }, 'collection', 24));
}

function gerarCsv(faixas) {
  // Neutraliza fórmulas, inclusive após espaços ou controles iniciais.
  const texto = valor => {
    const seguro = /^[\s\p{Cf}\u0000-\u001f]*[=+\-@＝＋－＠]|^[\t\r\n]/u.test(valor)
      ? "'" + valor : valor;
    return '"' + seguro.replaceAll('"', '""') + '"';
  };
  const linhas = faixas.map(r => [r.num, texto(r.faixa), texto(r.artista), texto(r.album),
    Number(r.duracao_min).toFixed(2).replace('.', ',')].join(';'));
  return '\ufeff' + ['Posição;Nome da faixa;Artista;Álbum;Duração em minutos', ...linhas].join('\r\n') + '\r\n';
}

function exportarCsv(playlist, faixas) {
  const arquivo = new Blob([gerarCsv(faixas)], { type: 'text/csv;charset=utf-8' });
  const href = URL.createObjectURL(arquivo);
  const download = link('', href, '');
  const nome = Array.from(playlist.name.replace(/[^\p{L}\p{N}]+/gu, '-')).slice(0, 60).join('').replace(/^-|-$/g, '');
  download.download = 'sintonia-' + playlist.id + (nome ? '-' + nome : '') + '.csv';
  document.body.append(download);
  download.click();
  download.remove();
  setTimeout(() => URL.revokeObjectURL(href), 30000);
}

function tabelaFaixas(faixas) {
  const tabela = elemento('table');
  const thead = tabela.createTHead().insertRow();
  for (const texto of ['#', 'Faixa', 'Artista', 'Álbum', 'Duração (min)']) {
    const th = elemento('th', '', texto);
    th.scope = 'col';
    thead.append(th);
  }
  const posicoes = new Map();
  for (const faixa of faixas) {
    if (!posicoes.has(faixa.track_id)) posicoes.set(faixa.track_id, []);
    posicoes.get(faixa.track_id).push(faixa.num);
  }
  const tbody = tabela.createTBody();
  for (const r of faixas) {
    const linha = tbody.insertRow();
    const corresponde = selecionados.has(r.artista);
    if (corresponde) {
      linha.className = 'match';
    }
    linha.insertCell().append(String(r.num));
    const faixa = linha.insertCell();
    faixa.append(r.faixa);
    if (corresponde) faixa.append(elemento('span', 'visually-hidden', ' · Artista escolhido'));
    const outras = posicoes.get(r.track_id).filter(posicao => posicao !== r.num);
    if (outras.length) faixa.append(elemento('small', 'repeat', 'Também na posição ' + outras.join(', ')));
    linha.insertCell().append(botao(r.artista, 'artist-link', () => abrirArtista(r.artista)));
    linha.insertCell().append(r.album);
    linha.insertCell().append(minutos.format(r.duracao_min));
  }
  const regiao = elemento('div', 'table-wrap', tabela);
  regiao.tabIndex = 0;
  regiao.setAttribute('role', 'region');
  regiao.setAttribute('aria-label', 'Faixas em ordem de reprodução');
  return regiao;
}

async function detalhe(id, sinal) {
  main.replaceChildren(mensagem('Carregando playlist…'));
  const dados = await consultar('playlists/' + id, parametrosArtistas(), sinal);
  if (sinal.aborted) return;
  const p = dados.playlist;
  const faixas = dados.faixas.linhas;
  const total = Math.round(faixas.reduce((soma, faixa) => soma + faixa.duracao_ms, 0) / 60000);
  const data = dataLocal(p.modified_at);
  const metadados = [
    formatar.format(p.num_followers) + ' seguidores',
    formatar.format(faixas.length) + ' faixas',
    formatar.format(total) + ' min',
    formatar.format(p.num_edits) + ' edições',
    'Modificada em ' + data + ' · dados da coleta',
  ];
  if (p.collaborative) metadados.push('Colaborativa');
  const topo = elemento('header', 'panel playlist-hero',
    capa(p.id, p.name), elemento('div', '',
      elemento('h1', '', p.name), elemento('p', '', metadados.join(' · '))));
  const copiar = botao('Copiar link', 'secondary', async () => {
    try {
      await navigator.clipboard.writeText(new URL(hrefPlaylist(id), location.href).href);
      copiar.textContent = 'Link copiado';
    } catch {
      copiar.textContent = 'Use o endereço da página para compartilhar';
    }
  });
  copiar.setAttribute('aria-live', 'polite');
  topo.append(elemento('div', 'actions', copiar,
    botao('Exportar CSV', 'secondary', () => exportarCsv(p, faixas)),
    botaoFavorito(p.id, p.name)));

  const painelFaixas = elemento('section', 'panel stack',
    elemento('h2', '', 'Faixas'), sql('C3', dados.faixas), tabelaFaixas(faixas));
  const contribuicao = elemento('section', 'panel stack',
    elemento('h2', '', 'Por que recomendamos?'));
  if (dados.contribuicao) {
    contribuicao.append(compatibilidade(dados.compatibilidade),
      elemento('p', '', quantidade(dados.compatibilidade.faixas_dos_artistas, 'ocorrências compatíveis')),
      elemento('p', '', 'Ocorrências por artista escolhido nesta playlist.'));
    for (const r of dados.contribuicao.linhas) {
      contribuicao.append(elemento('div', 'stack',
        elemento('div', 'between', botao(r.artista, 'artist-link', () => abrirArtista(r.artista)),
          elemento('strong', 'metric', formatar.format(r.faixas_na_playlist))),
        barra(r.faixas_na_playlist, faixas.length, r.artista + ' · ocorrências na playlist')));
    }
    contribuicao.append(sql('C4', dados.contribuicao));
  } else {
    contribuicao.append(elemento('p', '', 'Escolha artistas na busca para comparar com esta playlist.'));
  }

  const parecidas = elemento('section', 'panel stack',
    elemento('h2', '', 'Playlists parecidas'),
    elemento('p', '', 'Ordenadas por faixas distintas em comum.'),
    sql('C6', dados.parecidas));
  parecidas.append(dados.parecidas.linhas.length
    ? lista(dados.parecidas.linhas, r => linhaPlaylist(r, formatar.format(r.faixas_em_comum) + ' em comum'), 'stack', 8)
    : mensagem('Nenhuma playlist com faixas em comum.'));

  main.replaceChildren(
    link('Voltar · ' + rotas[origem], '#' + origem, 'secondary'),
    topo, sql('Metadados da playlist', dados.metadados), elemento('div', 'detail-grid', painelFaixas,
      elemento('div', 'detail-side', contribuicao, parecidas))
  );
}

async function abrirArtista(nome) {
  consultaArtista?.abort();
  const requisicao = consultaArtista = new AbortController();
  const painel = dialog.querySelector('#artista-conteudo');
  dialog.querySelector('#artista-titulo').textContent = nome;
  painel.replaceChildren(mensagem('Buscando playlists do artista…'));
  if (!dialog.open) dialog.showModal();
  try {
    const dados = await consultar('playlists-do-artista', { nome }, requisicao.signal);
    painel.replaceChildren(
      mensagem(formatar.format(dados.linhas.length) + ' playlists · por seguidores'),
      sql('C5', dados));
    painel.append(dados.linhas.length
      ? lista(dados.linhas, r => linhaPlaylist(r, formatar.format(r.num_followers) + ' seguidores'), 'stack', 16)
      : mensagem('Nenhuma playlist encontrada para este artista.'));
  } catch (erro) {
    if (erro.name !== 'AbortError') painel.replaceChildren(mensagem(erro.message, true));
  }
}
dialog.addEventListener('close', () => consultaArtista?.abort());

async function montarRota() {
  navegacao?.abort();
  const { signal } = navegacao = new AbortController();
  if (dialog.open) dialog.close();
  const rota = location.hash.slice(1);
  const playlist = /^playlist\/([0-9]{1,10})$/.exec(rota);
  const pagina = playlist ? 'playlist' : Object.hasOwn(rotas, rota) ? rota : 'buscar';
  if (!playlist) origem = pagina;
  for (const item of document.querySelectorAll('nav a')) {
    if (item.dataset.page === pagina) item.setAttribute('aria-current', 'page');
    else item.removeAttribute('aria-current');
  }
  window.scrollTo(0, 0);
  main.focus({ preventScroll: true });
  try {
    if (playlist) await detalhe(playlist[1], signal);
    else if (pagina === 'resultados') await resultados(signal);
    else if (pagina === 'explorar') await explorar(signal);
    else if (pagina === 'favoritos') await mostrarFavoritos(signal);
    else busca(signal);
  } catch (erro) {
    if (erro.name !== 'AbortError' && !signal.aborted) {
      main.replaceChildren(mensagem(erro.message, true),
        botao('Tentar novamente', 'secondary', montarRota), ' ',
        link('Voltar à busca', '#buscar', 'secondary'));
    }
  }
}

window.addEventListener('hashchange', montarRota);
montarRota();
