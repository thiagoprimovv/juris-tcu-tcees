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
| `obter_entendimento` | Texto e fontes pelo ID. Use `compacto=true` para receber enunciado e metadados sem o corpo integral |
| `consultar_novidades` | Eventos de incorporação, alteração e retificação, com cursor e filtros |
| `consultar_status_atualizacao` | Última execução e sucesso, contagens, erros resumidos, próxima previsão e últimas edições |
| `consultar_pendencias` | Itens sem data, referência, ano, identificação, link direto ou ausentes na última coleta rejeitada |
| `comparar_atualizacoes` | Diferenças entre gerações ou intervalo de datas e lista das dez gerações mais recentes |

## Datas e pesquisa

O campo legado `data_publicacao` mantém somente a publicação oficial do boletim. O alias `data_publicacao_boletim` vale nulo quando desconhecido. `data_referencia` usa essa publicação ou a `data_cabecalho`, que pode ser o fim de um período. Veja `origem_data_referencia`. A data de criação do arquivo PDF não determina o ano da edição. `data_publicacao_decisao` e `data_julgamento` pertencem à deliberação.

Use `data_publicacao_inicio/fim`, `data_referencia_inicio/fim` ou `data_coleta_inicio/fim` em AAAA-MM-DD. Os parâmetros de início e fim são independentes e inclusivos. Use `sem_referencia=true` ou `sem_publicacao=true` para os casos desconhecidos. `edicao`, `serie` e `publicador` podem ser combinados. Exemplo para um informativo específico, sem agrupar teses iguais, em `buscar_jurisprudencia`.

```json
{"publicador":"TCE-ES","edicao":140,"agrupar":false,"data_referencia_inicio":"2026-12-01"}
```

A busca textual percorre o texto completo. A busca semântica usa janelas sobrepostas no título e enunciado. Para restringir a uma frase use `expressao_exata`. Confira os fatos antes de concluir que há divergência, distinção ou superação. Links de outros boletins e normas ficam em `urls_complementares`.

## Atualizações sem repetição

O marco inicial incorpora o acervo já conhecido. Para itens históricos, `data_primeira_coleta` é a observação mais antiga comprovada pelos índices preservados. Consulte `origem_primeira_coleta`. Alterações relevantes modificam `data_ultima_atualizacao` e `hash_conteudo`. O cursor cresce um por evento. O serviço é de leitura e cada cliente guarda seu próprio cursor.

1. Verifique `consultar_status_atualizacao`. Se houver erro ou atraso, registre a ocorrência e não avance o cursor. A previsão pode indicar o início da janela diária.
2. Chame `consultar_novidades` com `apos_cursor` igual ao último cursor salvo, inicialmente 0, e `ate_cursor` igual ao cursor atual. Mantenha os limites fixos em todas as páginas. Datas opcionais selecionam o dia da incorporação em Brasília. Há filtros de série, tribunal, publicador, tema, menção à lei e tipo (`novo`, `atualizado`, `retificado`).
3. Leia até `mais_resultados=false`. Consulte os IDs com `obter_entendimento` e `compacto=true`. A referência retornada é a versão corrente. Consulte `comparar_atualizacoes` com `geracao_inicial` e `geracao_final` para conferir o período. A primeira é exclusiva e a última inclusiva.
4. Salve o cursor superior somente depois da entrega confirmada. Se falhar, repita o intervalo. Identifique um evento pelo cursor e o ID. Para acompanhar o acervo inteiro, evite filtros que escondam novidades.

Uma coleta que perde itens é rejeitada. Consulte `consultar_pendencias` com `motivo="ausente"` quando o estado indicar perda. A ausência não comprova revogação. O catálogo de pendências também aceita `sem_ano`, `sem_data_publicacao`, `sem_referencia`, `sem_link_decisao`, `sem_deliberacao`, `sem_data_julgamento`, `sem_publicacao_decisao`, `conferir_links` e `fonte_complementar`.


A cobertura se limita às decisões selecionadas nos boletins. Um tribunal pode publicar uma decisão de outro órgão. O filtro `tribunal` identifica o julgador e `publicador` identifica a origem do boletim. O ano se refere ao boletim. Uma data de cabeçalho pode diferir da data de julgamento ou publicação. Confira o inteiro teor nas fontes oficiais.

Use apenas termos públicos nas consultas. Evite dados pessoais, senhas e documentos internos. O servidor aceita até 500 caracteres por consulta e limita as chamadas das ferramentas a 36 por minuto, compartilhadas entre os usuários da instância pública. Se atingir o limite, aguarde um minuto antes de tentar novamente.

## Testar o serviço

Use Python 3.13 em um ambiente virtual. Os testes locais utilizam dados fictícios. O teste de integração consulta as nove ferramentas pelo endereço público, sem credenciais.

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

A origem deve aceitar `GET /cobertura`, `GET /temas`, `GET /publicacoes`, `GET /entendimentos/{id}`, `GET /status`, `POST /buscar`, `POST /novidades`, `POST /pendencias` e `POST /comparar`. Os campos usados por operação estão em `servidor.py`. Para desenvolvimento local, inicie com `python -m uvicorn servidor:app --host 127.0.0.1 --port 8091 --no-access-log`. Em produção, use um proxy HTTPS com limites de volume, concorrência e tamanho das requisições.

O GitHub Pages publica a pasta `docs` da branch `main`. Para hospedar o site em outro domínio, ajuste a origem `PAGINA` do servidor, o endereço no guia e no HTML e a diretiva `connect-src` da página. Mantenha as credenciais exclusivamente no servidor.
