# Visual claro padrão do MEU

O visual claro com dourado é aplicado automaticamente na página inicial e nos 11 módulos em `standalone/`, sem parâmetros na URL. Endereços antigos com `?preview=apple` continuam funcionando.

Textos, cálculos, categorias, integrações e armazenamento permanecem iguais. BRGX clássico e versões alternativas mantêm sua apresentação. O cache do aplicativo foi atualizado para incluir os arquivos do tema; o manifesto e a cor do navegador acompanham o fundo claro.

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


A primeira suíte verifica as 12 páginas em 390, 768 e 1440 px, conteúdo e armazenamento, navegação, links dinâmicos, abas e criação/exclusão de meta com confirmação. As capturas e o relatório de larguras são gravados em `../artifacts/`. A segunda verifica o contraste dos controles selecionados e das cores semânticas.

As verificações visuais isolam serviços externos. Chamadas de IA, áudio e o processamento de PDFs pelo CDN não são exercitados por essa suíte; os respectivos scripts e integrações permanecem originais.
