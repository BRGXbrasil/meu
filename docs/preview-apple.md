# Prévia visual clara do MEU

Acrescente `?preview=apple` ao endereço da página inicial ou de qualquer módulo em `standalone/`. A navegação entre essas páginas conserva a prévia. Acesse novamente sem esse parâmetro para usar a apresentação original.

A prévia usa fundo claro, cartões brancos, tipografia de sistema e dourado nas ações. Não altera textos, cálculos, categorias, integrações nem o armazenamento. As ações continuam usando os dados reais do navegador onde o app estiver aberto. BRGX clássico e versões alternativas mantêm a apresentação atual.

## Desenvolvimento e verificação

Sem novas dependências para executar o aplicativo:

```sh
python -m http.server 3000 --bind 0.0.0.0
```

Os testes de navegador usam Python Playwright e Chromium já disponíveis no ambiente de desenvolvimento:

```sh
python tests/apple-preview.py
python tests/preview-contrast.py
```

Antes do merge, `MEU_BASE_REF=origin/main python tests/apple-preview.py` também compara os arquivos HTML com a base original, aceitando apenas o carregador da prévia e o sufixo de navegação do Dashboard.

A primeira suíte verifica as 12 páginas em 390, 768 e 1440 px, conteúdo e armazenamento, navegação, links dinâmicos, abas e criação/exclusão de meta com confirmação. As capturas e o relatório de larguras são gravados em `../artifacts/`. A segunda verifica o contraste dos controles selecionados e das cores semânticas.

As verificações visuais isolam serviços externos. Chamadas de IA, áudio e o processamento de PDFs pelo CDN não são exercitados por essa suíte; os respectivos scripts e integrações permanecem originais.
