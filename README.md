# Jurisprudência TCU e TCE-ES

Pesquise por assunto ou número de decisão nos boletins do Tribunal de Contas da União e do Tribunal de Contas do Estado do Espírito Santo desde 2021. O serviço é independente, público e somente de leitura.

[Pesquisar nos boletins](https://thiagoprimovv.github.io/juris-tcu-tcees/) · [Conectar à IA](https://thiagoprimovv.github.io/juris-tcu-tcees/#conectar) · [Guia do MCP](https://y2ctrp.easypanel.host/juris-tcu-tcees/) · [TCU](https://www.tcu.gov.br/) · [TCE-ES](https://www.tcees.tc.br/)

## Pesquisar no navegador

Abra a [página de consulta](https://thiagoprimovv.github.io/juris-tcu-tcees/), digite um assunto como **qualificação técnica** ou um número como **2595/2021** e selecione **Pesquisar**. Para refinar a busca, escolha o tribunal julgador e o ano do boletim. A página consulta o mesmo MCP público que os assistentes usam. Você pode ler os enunciados, acessar as fontes oficiais e conferir as contagens por série em **Acervo**.

## Conectar um assistente

Copie o endereço abaixo. Se o cliente pedir o transporte, selecione **Streamable HTTP**. Selecione **Sem autenticação**. A conexão usa HTTPS.

```text
https://y2ctrp.easypanel.host/juris-tcu-tcees/mcp
```

1. Em [Plugins do ChatGPT](https://chatgpt.com/plugins), abra **Adicionar** e escolha **Adicionar servidor MCP personalizado**, se essa opção estiver disponível na sua conta.
2. Informe o nome **Jurisprudência TCU e TCE-ES**, selecione **URL do servidor** e cole o endereço.
3. Selecione **Sem autenticação**, confira as informações e conclua a conexão. Em um novo chat, digite `@Jurisprudência` e selecione o conector.

Ao abrir o endereço MCP em um navegador, você verá o guia de conexão. O serviço também funciona em outros clientes que aceitam Streamable HTTP.

## Exemplos de consulta

- Quais são os cinco boletins mais recentes do TCE-ES disponíveis na base?
- Busque decisões sobre qualificação técnica em licitações. Traga uma do TCU e uma do TCE-ES, com data, referência e link oficial quando disponível.
- Localize o Acórdão 2595/2021 do Plenário do TCU e informe em que boletim ele foi citado.
- Informe a última atualização do índice, o total de registros por série e os limites da cobertura.

## Ferramentas de leitura

| Ferramenta | Retorno |
| --- | --- |
| `consultar_cobertura` | Data de atualização, séries, contagens e pendências do índice |
| `listar_publicacoes` | Boletins e links por tribunal publicador, até 50 por página |
| `listar_temas` | Identificadores de temas e contagens da classificação automática |
| `buscar_jurisprudencia` | Busca híbrida, textual ou semântica, até 20 resultados por página |
| `obter_entendimento` | Texto extraído, páginas e referências de um resultado pelo identificador |

A cobertura se limita às decisões selecionadas nos boletins. Um tribunal pode publicar uma decisão de outro órgão. O filtro `tribunal` identifica o julgador e `publicador` identifica a origem do boletim. O ano se refere ao boletim. Uma data de cabeçalho pode diferir da data de julgamento ou publicação. Confira o inteiro teor nas fontes oficiais.

Use apenas termos públicos nas consultas. Evite dados pessoais, senhas e documentos internos. O servidor aceita até 500 caracteres por consulta e limita as chamadas das ferramentas a 36 por minuto, compartilhadas entre os usuários da instância pública. Se atingir o limite, aguarde um minuto antes de tentar novamente.

## Testar o serviço

Use Python 3.13 em um ambiente virtual. Os testes locais utilizam dados fictícios. O teste de integração consulta as cinco ferramentas pelo endereço público, sem credenciais.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python verificar.py
```

## Escopo do código

Este projeto reúne o servidor MCP de leitura, o [site estático](docs/index.html), o guia e os testes. A coleta, a construção do índice e a API que fornece os registros são serviços separados. Para consultar a instância pública, basta usar o endereço acima.

Para hospedar outra instância, configure uma API HTTPS compatível e defina as variáveis abaixo no ambiente do servidor. O usuário do MCP público não precisa dessas configurações.

| Variável | Função |
| --- | --- |
| `PUBLIC_HOST` | Nome de domínio externo, sem protocolo ou caminho |
| `SOURCE_API` | Endereço HTTPS da API de origem |
| `SOURCE_TOKEN_FILE` | Caminho de arquivo de credencial de leitura, protegido e fora do repositório |

A origem deve aceitar `GET /cobertura`, `GET /temas`, `GET /publicacoes`, `GET /entendimentos/{id}` e `POST /buscar`. Os campos usados por operação estão em `servidor.py`. Para desenvolvimento local, inicie com `python -m uvicorn servidor:app --host 127.0.0.1 --port 8091 --no-access-log`. Em produção, use um proxy HTTPS com limites de volume, concorrência e tamanho das requisições.

O GitHub Pages publica a pasta `docs` da branch `main`. Para hospedar o site em outro domínio, ajuste a origem `PAGINA` do servidor, o endereço no guia e no HTML e a diretiva `connect-src` da página. Mantenha as credenciais exclusivamente no servidor.
