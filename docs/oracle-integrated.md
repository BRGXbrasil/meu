# Oráculo integrado — versão 1

Implementa inspirações de produto, sem acessar código, conteúdo privado ou serviços do The Pattern ou SAL.

- MEU: Memorial, reflexão por leitura e histórico local. Registros antigos são lidos sem serem regravados; os novos usam oracle-readings-v2, separados por data/modalidade. Exclusão usa marcador local, sem apagar o armazenamento legado.
- Chalita: motores reutilizados do projeto BRGXbrasil/mestrechalita para tiragens SHA-256, numerologia, efemérides e Human Design. Astronomy Engine mantém seu aviso MIT no arquivo distribuído. Casas iguais e nodos médios aproximados; interpretações simbólicas, não comprovação científica.
- Ciclos: ano, mês e dia pessoais (redução 1–9), claramente distintos de trânsitos astrológicos. Dados natais opcionais, com hora/fuso e coordenadas quando disponíveis.
- Continuidade: reflexão persistente e compartilhamento opcional de um resumo da leitura e do Memorial com o chat existente. O consentimento começa desmarcado; não há transmissão automática. A IA continua dependendo da configuração e implantação do backend existente. Nenhuma credencial é criada ou incluída aqui.
- Comparação: dicionário editorial de temas, contando fontes distintas. Repetição interna não aumenta concordância; pausa/ação é indicada como tensão. Não há pontuação de certeza.

A leitura diária mantém os modelos editoriais do MEU; isso não é aprendizado automático. A síntese usa os sorteios do Chalita. Não há calendário de trânsitos pessoais nem compatibilidade entre duas pessoas nesta versão.

Testes: `node tests/oracle-engine.cjs` e `python tests/oracle-browser.py` com servidor local em 127.0.0.1:3000 e Chromium. Não foram feitos pedidos reais a um provedor de IA.
