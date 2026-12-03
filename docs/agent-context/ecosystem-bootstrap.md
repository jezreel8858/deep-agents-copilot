# Ecosystem Bootstrap Engine

O bootstrap compartilha a mesma entrada para inicialização, registro de projetos e atualização de integrações. Requer Node.js, Git, Python 3.12 com PyYAML e uma instalação local do `@optave/codegraph` para construir grafos. Use `DAC_PYTHON` para selecionar o Python da máquina. O CLI emite JSON versionado.

## Inicialização e diagnóstico

```sh
node tools/bootstrap/cli.js status
node tools/bootstrap/cli.js dry-run --client vscode
node tools/bootstrap/cli.js reconcile --allow-root "/caminho/para/repos"
node tools/bootstrap/cli.js full --allow-root "/caminho/para/repos"
node tools/bootstrap/cli.js repair --allow-root "/caminho/para/repos"
```

Para um checkout novo, `reconcile` publica o estado local. A execução marca `COLD` na primeira publicação e `WARM` quando existe estado anterior. `status` e `dry-run` fazem verificações de leitura e retornam os escopos previstos. `full` e `repair` auditam a integridade dos grafos já publicados e reprocessam a descoberta. A política de CAs usa a verificação TLS padrão e, quando necessário, `NODE_EXTRA_CA_CERTS` deve apontar para a cadeia corporativa instalada no ambiente do cliente.

## Provisionamento local de MCPs

A inspeção de MCP cobre os perfis IDEA, VS Code e Cline. O `governance-receipt` local responde a `initialize` e `tools/list`. Outros servidores ficam com a disponibilidade na IDE como `NOT_VERIFIED` até uma verificação no cliente. Serviços opcionais com credencial ausente retornam `AUTH_REQUIRED` quando o perfil declara a chave. O resultado geral permanece `DEGRADED` enquanto a IDE estiver sem verificação. Fluxos que precisam de um serviço devem verificar sua disponibilidade no cliente ativo.

O comando de provisionamento prepara pacotes npm selecionados em um prefixo local. A primeira execução emite a proposta de escopo e o token. Somente a chamada confirmada inicia o npm.

```sh
node tools/bootstrap/cli.js setup-mcp --server codegraph --server context-mode --client idea
node tools/bootstrap/cli.js setup-mcp --server codegraph --server context-mode --client idea --confirmed --approval-token TOKEN
```

O perfil gerado fica em .context/bootstrap/mcp e preserva os servidores já definidos nesse arquivo. CodeGraph recebe um registro dedicado, atualizado pelo próximo reconcile. Playwright e Tavily podem ser selecionados no mesmo fluxo. Os perfis da IDE ativa são carregados separadamente pelo cliente.

## Projetos e autorizações

```sh
node tools/bootstrap/cli.js add --id backend --path "/caminho/para/repos/backend" --allow-root "/caminho/para/repos" --origin "https://backend.example.invalid"
node tools/bootstrap/cli.js add --id backend --path "/caminho/para/repos/backend" --allow-root "/caminho/para/repos" --origin "https://backend.example.invalid" --confirmed --approval-token TOKEN
node tools/bootstrap/cli.js remove --id backend --allow-root "/caminho/para/repos"
node tools/bootstrap/cli.js remove --id backend --allow-root "/caminho/para/repos" --confirmed --approval-token TOKEN
```

Repita `--allow-root` para cada raiz aprovada, inclusive as de projetos já registrados. A reexecução confirmada verifica o token contra o conteúdo atual do overlay. O registro usa `.github/projects.local.yaml`, que aceita os aliases legados `path`, `description` e `adapter`. O Gateway mantém seu mapeamento de caminhos do host para o container. Defina `--branch` quando a referência de trabalho não estiver em uma branch local, ou para indexar outra branch.

Os grafos e as evidências usam commits Git. A working tree pode conter alterações que só entram na publicação depois do commit. O bootstrap prepara filtros e aliases em um snapshot temporário com templates existentes. O arquivo CodeGraph do projeto pode fornecer opções de análise de caminho compatíveis. A execução grava os grafos em `.context/bootstrap/graphs` e o catálogo e registro federados em `.context/bootstrap/state.json`. Remover um binding retira a relação publicada. A limpeza de gerações locais retiradas é uma operação separada.

O lock de operação é mantido pelo processo. A publicação usa troca atômica de arquivo e os grafos usam o mecanismo de geração do Gateway. Se houver interrupção entre a publicação derivada e a gravação do overlay, `repair` reconcilia esse overlay. Consultas verificam os commits publicados antes de exibir vínculos. Mantenha uma cópia do overlay se quiser restaurar manualmente um registro removido. Adapters existentes podem ser referenciados por `adapter_local`. Adapters novos continuam disponíveis pelo materializador de adapters.

## Integrações e consultas

```sh
node tools/bootstrap/cli.js connect --allow-root "/caminho/para/repos"
node tools/bootstrap/cli.js query --allow-root "/caminho/para/repos" --project backend
node tools/bootstrap/cli.js query --allow-root "/caminho/para/repos" --project backend --symbol BackendController
node tools/bootstrap/cli.js connect --allow-root "/caminho/para/repos" --approve-integration ID
node tools/bootstrap/cli.js connect --allow-root "/caminho/para/repos" --approve-integration ID --confirmed
```

Uma relação REST confirmada depende de método, rota, origem registrada e evidência nos dois projetos. Use http_rewrites com origin, external_prefix e service_prefix para declarar reescritas conhecidas. Rotas relativas geram candidatos. Relações ambíguas exigem investigação. A aprovação é registrada no catálogo e vinculada aos commits da evidência. `manifesto.boundaries` aplica políticas arquiteturais e continua sob seu próprio fluxo de governança.

O visualizador usa a publicação corrente por padrão quando ela existe. Os argumentos explícitos do visualizador continuam disponíveis para catálogos e bases legados. Os contratos JSON estão em `.github/schemas`.

## Descoberta em execução

Execute `reconcile` para atualizar o catálogo estático. Em seguida, importe uma captura OTLP/JSON de um ambiente autorizado:

```sh
node tools/bootstrap/cli.js query --allow-root "/repos" --trace-file .context/trace.json --environment staging
```

O arquivo deve conter o envelope `resourceSpans`. Cada serviço precisa declarar `service.name`, `deployment.environment.name` e o SHA Git em `vcs.ref.head.revision` ou `service.version`. O nome do serviço usa o ID do projeto por padrão. Use `trace_services` no overlay para declarar aliases. Aliases ambíguos e revisões divergentes ficam sem correlação.

A consulta correlaciona cliente/servidor em HTTP e gRPC, e produtor/consumidor em mensageria por span pai ou links. Para HTTP, a rota é o molde observado no servidor (`http.route`). A evidência inclui o hash da captura, o ambiente, a contagem e, quando presentes, os timestamps. Corpos, cabeçalhos, URLs completas e demais atributos ficam fora do resultado. As relações observadas são efêmeras e não se tornam aprovações persistidas. Rotas dinâmicas passam a ser visíveis quando uma captura contém os dois lados. [OTLP/JSON](https://opentelemetry.io/docs/specs/otlp/)

## Mensageria e RPC

O catálogo lê `asyncapi.json`, `asyncapi.yaml` e `asyncapi.yml` v2/v3. Usa direção, broker, identidade do servidor, endereço do canal e nome da mensagem. O arquivo deve declarar identificadores literais. Operações com variáveis indeterminadas ou referências externas não são resolvidas. Uma mensagem sem nome comum gera vínculo candidato quando o destino é conhecido. [AsyncAPI 3](https://www.asyncapi.com/docs/reference/specification/v3.0.0)

Para gRPC, registre as associações de implantação e aponte para o `.proto` versionado. O arquivo `grpc-contracts.json` fica no repositório registrado:

```json
{
  "bindings": [
    {
      "role": "client",
      "method": "orders.v1.Orders/GetOrder",
      "proto": "contracts/orders.proto",
      "target": "orders.staging.example.invalid:443"
    }
  ]
}
```

O provedor declara o mesmo destino e método com `role: server`. O bootstrap verifica a declaração do método no arquivo indicado. Quando mais de um projeto declara o mesmo destino gRPC, as relações ficam ambíguas. A associação também pode ser observada pelo fluxo OTLP.

## Compatibilidade entre revisões

```sh
node tools/bootstrap/cli.js contracts --allow-root "/repos" --baseline-ref origin/develop
node tools/bootstrap/cli.js contracts --project orders --allow-root "/repos" --baseline-ref origin/develop --fail-unverified
```

A comparação usa commits locais, não busca remotos durante a análise e reconstrói as relações estáticas em ambas as revisões. Cada resultado inclui os projetos potencialmente afetados encontrados nas evidências, inclusive quando a remoção apaga uma relação da revisão atual.

| Contrato | Cobertura |
| --- | --- |
| OpenAPI | Oasdiff em `PATH` classifica operações, parâmetros, requests, responses e demais regras do analisador. Referências locais internas são aceitas. |
| Protobuf/gRPC | Buf em `PATH`, com regras `FILE`, compara os arquivos versionados. Usa configuração isolada e dependências presentes no snapshot. |
| AsyncAPI | Detecta remoção, alteração de destino, mudança de formato e mudanças direcionais em um subconjunto explícito de JSON Schema, com objetos, arrays, tipos, enums e propriedades obrigatórias. Para Avro inline, cobre records, defaults, enums, fixed, arrays, mapas, uniões e promoção de tipos. |

O código de saída é `1` para quebra detectada e `2` para análise inconclusiva com `--fail-unverified`. Após uma comparação concluída sem quebra, o código é `0`. Sem a opção estrita, casos inconclusivos também retornam `0` e ficam explícitos no JSON. Avisos do Oasdiff são classificados como POTENTIAL_BREAKING. Referências externas, regras semânticas que não aparecem no contrato, schemas fora do subconjunto suportado e ferramentas ausentes exigem validação adicional. [Oasdiff](https://www.oasdiff.com/) · [Buf](https://buf.build/docs/breaking/) · [Avro](https://avro.apache.org/docs/1.12.0/specification/#schema-resolution)

## Limitações atuais

- O bootstrap inspeciona receitas de MCP existentes. O provisionamento npm gera um perfil local mediante aprovação. Instalações reais, provisionamento de ferramentas Python e verificação do cliente ativo exigem validação específica.
- A descoberta de execução consome capturas OTLP/JSON autorizadas. Cobertura depende da instrumentação, dos projetos registrados e do tráfego observado. O bootstrap não se conecta a brokers ou coletores remotos.
- O índice federado é estrutural e contratual. Indexação no Context Mode e publicação por hooks ainda são operações separadas. O Gateway mantém seu próprio mecanismo de disparo de refresh por commit.
- A configuração de análise é aplicada no snapshot. A criação de configuração e adapter persistentes em repositórios externos é uma etapa separada, sujeita a autorização.
