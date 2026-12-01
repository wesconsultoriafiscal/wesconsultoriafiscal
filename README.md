# W&S Consultoria Fiscal - Site Portal v3

Versão com Home, serviços, conteúdos fiscais, biblioteca, formulário via WhatsApp e estrutura preparada para SEO.

## Como publicar no GitHub Pages
1. Extraia o ZIP.
2. Envie todo o conteúdo da pasta para o repositório.
3. Confirme as alterações.
4. Aguarde alguns minutos e acesse o domínio.

## Estrutura
- index.html
- css/style.css
- js/main.js
- assets/img/
- servicos/
- conteudos/
- biblioteca/


## Portal v4 — atualização comercial
- Home redesenhada com identidade corporativa/premium.
- Nova área de história e posicionamento da W&S.
- CTA principal para simulação comercial.
- Nova página `orcamento.html` com simuladores de Terceirização Fiscal e Parametrização Domínio.
- Envio da simulação diretamente para o WhatsApp da W&S.
- Navegação interna atualizada com acesso ao simulador.


## Notícias oficiais da Reforma Tributária — V11

A página `reforma-tributaria-2027.html` lê `dados/reforma-receita.json`, com conteúdo referenciado à Receita Federal.
O GitHub Actions `.github/workflows/atualizar-reforma.yml` executa `scripts/atualizar_reforma.py` a cada 6 horas (UTC).
Não usa chaves/API nem bibliotecas externas; mantém arquivo anterior se o feed estiver indisponível.

### Ativação no GitHub
1. Envie **todo o conteúdo extraído do ZIP**, inclusive a pasta oculta `.github`, para a raiz de `main` (não envie o ZIP como um único arquivo).
2. Em Settings → Actions → General → Workflow permissions, confira se o workflow pode gravar o repositório (`Read and write permissions` quando necessário).
3. Em Actions → `Atualizar notícias oficiais da Reforma Tributária` → `Run workflow`, execute a primeira atualização.
4. Veja `dados/reforma-receita.json` atualizado em `main` e teste a página no GitHub Pages.
5. Para publicação por Actions, se o Pages usa outro método que não `Deploy from a branch / main / root`, ajuste a configuração conforme o repositório.

Observação: o feed oficial de notícias não necessariamente lista **todos os atos normativos** nem publicações de outros órgãos. A seção 'Legislação oficial' oferece acesso à fonte normativa. O agendamento do GitHub pode sofrer atrasos e depende das permissões e da execução de Actions.
