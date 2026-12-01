/* Exibe índice JSON gerado a partir do feed oficial da Receita Federal.
   Não consulta serviços de terceiros nem inventa interpretações legais. */
(function () {
  'use strict';
  const cards = document.getElementById('rtb-noticias');
  if (!cards) return;
  const search = document.getElementById('rtb-busca');
  const filter = document.getElementById('rtb-categoria');
  const status = document.getElementById('rtb-status');
  const updated = document.getElementById('rtb-atualizacao');
  const previous = document.getElementById('rtb-anterior');
  const next = document.getElementById('rtb-proximo');
  const count = document.getElementById('rtb-pagina');
  const perPage = 8;
  let items = [], page = 0;

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function dateBR(iso) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || '')) return 'Data não informada';
    const [year, month, day] = iso.split('-');
    return `${day}/${month}/${year}`;
  }
  function render() {
    const term = search.value.trim().toLocaleLowerCase('pt-BR');
    const cat = filter.value;
    const visible = items.filter(n => (!cat || n.categoria === cat) && (!term || `${n.titulo} ${n.resumo} ${n.categoria}`.toLocaleLowerCase('pt-BR').includes(term)));
    const pages = Math.ceil(visible.length / perPage);
    page = Math.max(0, Math.min(page, Math.max(0, pages - 1)));
    cards.replaceChildren();
    visible.slice(page * perPage, (page + 1) * perPage).forEach(n => {
      const article = el('article', 'rtb-item');
      const meta = el('div', 'rtb-meta');
      meta.append(el('span', 'rtb-tag', n.categoria || 'Reforma Tributária'), el('time', '', dateBR(n.data)));
      const h = el('h3', '', n.titulo);
      const desc = el('p', '', n.resumo || 'Confira os detalhes na publicação original da Receita Federal.');
      const link = el('a', '', 'Ler publicação na Receita Federal ↗');
      link.href = n.url;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      article.append(meta, h, desc, link);
      cards.append(article);
    });
    if (!visible.length) cards.append(el('p', 'rtb-loading', 'Nenhuma notícia encontrada com esses filtros.'));
    status.textContent = `${visible.length} publicação(ões) no acervo`;
    count.textContent = pages ? `Página ${page + 1} de ${pages}` : 'Sem resultados';
    previous.disabled = page === 0;
    next.disabled = page + 1 >= pages;
  }
  search.addEventListener('input', () => { page = 0; render(); });
  filter.addEventListener('change', () => { page = 0; render(); });
  previous.addEventListener('click', () => { page--; render(); });
  next.addEventListener('click', () => { page++; render(); });

  fetch('dados/reforma-receita.json', {cache:'no-store'})
    .then(r => {if (!r.ok) throw new Error('Sem dados'); return r.json();})
    .then(data => {
      const trusted = u => {try {const x=new URL(u); return x.protocol === 'https:' && ['www.gov.br', 'gov.br'].includes(x.hostname) && x.pathname.includes('/receitafederal/');} catch (_) {return false;}};
      items = (data.noticias || []).filter(n => trusted(n.url)).sort((a,b) => (b.data || '').localeCompare(a.data || ''));
      [...new Set(items.map(n => n.categoria).filter(Boolean))].sort().forEach(c => {const opt=el('option','',c);opt.value=c;filter.append(opt);});
      if (data.atualizado_em) {
        const d = new Date(data.atualizado_em);
        updated.textContent = `Última coleta automática: ${d.toLocaleString('pt-BR', {timeZone:'America/Sao_Paulo',dateStyle:'short',timeStyle:'short'})}`;
      } else updated.textContent = 'Publicações iniciais verificadas; a coleta automática será ativada após a configuração no GitHub.';
      render();
    })
    .catch(() => {cards.replaceChildren(el('p','rtb-loading','Não foi possível carregar as notícias. Acesse o portal oficial da Receita Federal pelo link abaixo.')); updated.textContent='Atualização indisponível';});
})();
