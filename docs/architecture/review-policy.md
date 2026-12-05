---
title: Review Policy
description: Política de revisão técnica e evolução incremental do Deep Agents Copilot
version: "1.0.0"
status: PROPOSED
---

# Review Policy — Deep Agents Copilot

## 1. Objetivo

Estabelecer uma política comum para revisão de planos, propostas
arquiteturais, implementações e Pull Requests do Deep Agents Copilot.

A revisão deve garantir qualidade técnica, segurança, determinismo,
previsibilidade e manutenção, sem introduzir complexidade
desproporcional ao problema tratado.

O objetivo de uma revisão não é alcançar perfeição teórica,
mas assegurar que a solução seja suficientemente correta,
segura, simples e adequada ao seu propósito.

Esta política complementa as regras de governança existentes.
Não substitui contratos, invariantes, controles de segurança
ou regras canônicas obrigatórias do projeto.

---

## 2. Princípios fundamentais

Toda revisão deve observar os seguintes princípios:

| Princípio | Diretriz |
| --- | --- |
| Simplicidade | Preferir a menor solução que resolva corretamente o problema. |
| Determinismo | Tornar decisões objetivas previsíveis e reproduzíveis. |
| Previsibilidade | Evitar comportamentos implícitos, ambíguos ou surpreendentes. |
| Evolução incremental | Entregar melhorias independentes e proporcionais à necessidade atual. |
| Performance | Considerar latência, processamento, I/O, memória e consumo de tokens. |
| Manutenção | Reduzir duplicação, acoplamento e complexidade desnecessária. |
| Compatibilidade | Preservar funcionalidades e contratos existentes. |
| Segurança | Preservar controles obrigatórios e limites de autorização. |
| Testabilidade | Favorecer comportamentos verificáveis por testes objetivos. |
| Proporcionalidade | Adequar o rigor da revisão ao risco e ao impacto da alteração. |
| Evidência | Fundamentar conclusões em fatos verificáveis. |
| Pragmatismo | Priorizar valor funcional sobre perfeição arquitetural. |

Uma solução mais sofisticada não deve ser considerada superior
apenas por possuir mais abstrações, mecanismos de controle,
validações ou cobertura de cenários hipotéticos.

---

## 3. Filosofia arquitetural

O Deep Agents Copilot é um framework de desenvolvimento multiagente
com governança determinística.

Não deve evoluir, sem necessidade comprovada, para uma plataforma
universal de auditoria transacional, segurança distribuída ou
controle físico de todas as operações executadas por agentes.

### 3.1. Governança determinística

Devem permanecer determinísticos, conforme os contratos existentes:

- Seleção de workflows.
- Compilação de pipelines.
- Classificação de risco.
- Seleção de agentes e capabilities.
- Carregamento de skills obrigatórias.
- Contratos de entrada e saída.
- Gates e aprovações aplicáveis.
- Validação estrutural de receipts.
- Progressão de etapas.
- Persistência de estado.
- Controle de concorrência aplicável.
- Proteção contra replay indevido.
- Verificação de dependências obrigatórias.

### 3.2. Responsabilidade dos hosts

A execução das ferramentas e a aplicação das permissões devem
respeitar as capacidades reais de cada host e adapter.

Incluem-se, entre outros:

- Copilot no VS Code.
- Copilot no IntelliJ IDEA.
- Headless Runner.
- Local Chat Gateway.
- SDKs integrados.
- Servidores MCP.

Não exigir equivalência física entre hosts quando suas interfaces
não oferecem capacidades equivalentes.

Não atribuir ao runtime garantias que dependem de mecanismos
indisponíveis no ambiente de execução.

Limitações devem ser explicitadas, sem fabricar evidências ou
enfraquecer controles de segurança para contorná-las.

### 3.3. Preservação das invariantes

A simplificação arquitetural não deve violar:

- Graph-First.
- Capability-First.
- Flat Delegation.
- Least-Tools.
- Zero Discovery.
- Context Firewall.
- Contratos canônicos de agentes e workflows.
- Aprovação humana quando obrigatória.
- Controles de autorização existentes.
- Integridade do estado.
- Limites operacionais estabelecidos.

Alterações nessas invariantes exigem decisão arquitetural explícita
e aprovação conforme a governança vigente.

---

## 4. Escopo da revisão

A revisão deve permanecer limitada ao objetivo da mudança.

Antes de iniciar, identificar:

1. Qual problema está sendo resolvido.
2. Qual resultado é esperado.
3. Quais contratos são afetados.
4. Quais componentes são diretamente impactados.
5. Quais regressões são plausíveis.
6. Quais requisitos são obrigatórios.
7. Quais evidências são suficientes.

A revisão pode investigar dependências externas ao diff quando
necessário para confirmar impactos reais.

Entretanto, descobrir um problema adjacente não significa que
ele precise ser corrigido no mesmo Pull Request.

### 4.1. Defeitos preexistentes

Defeitos preexistentes devem ser diferenciados de regressões
introduzidas pela alteração revisada.

Um defeito preexistente deve bloquear a entrega somente quando:

- Impede o atendimento de um requisito obrigatório.
- É agravado pela alteração.
- Torna a solução proposta incorreta ou insegura.
- Compromete materialmente a funcionalidade entregue.

Caso contrário, deve ser registrado separadamente e encaminhado
para backlog.

### 4.2. Expansão de escopo

Não exigir no mesmo incremento:

- Refatorações adjacentes sem necessidade funcional.
- Correções de problemas independentes.
- Generalizações para consumidores inexistentes.
- Preparação antecipada de funcionalidades futuras.
- Novas abstrações motivadas apenas por possibilidades.
- Paridade entre componentes não afetados.
- Cobertura de cenários sem impacto material demonstrado.

Quando uma ampliação for indispensável, justificar seu impacto
e submetê-la à governança aplicável.

---

## 5. Critério de necessidade arquitetural

Antes de recomendar uma nova abstração, componente, mecanismo
de controle ou camada de infraestrutura, avaliar:

1. Qual problema concreto será resolvido?
2. Existe um consumidor real dessa funcionalidade?
3. O problema foi observado ou é apenas hipotético?
4. Existe uma solução mais simples?
5. É possível reutilizar componentes existentes?
6. O benefício justifica o custo de manutenção?
7. Existe impacto negativo na performance?
8. A melhoria precisa ser implementada agora?
9. Pode ser entregue posteriormente sem prejuízo material?

Uma proposta deve possuir justificativa proporcional à sua
complexidade.

### 5.1. Ordem de preferência

Priorizar soluções nesta ordem:

1. Reutilizar mecanismos existentes.
2. Corrigir pontualmente o comportamento.
3. Estender um contrato existente.
4. Consolidar duplicação comprovada.
5. Refatorar componentes diretamente afetados.
6. Introduzir nova abstração, quando necessária.
7. Introduzir nova infraestrutura, como último recurso.

Não inverter essa ordem sem justificativa técnica.

### 5.2. Indicadores de overengineering

Considerar sinais de complexidade excessiva:

- Abstrações sem consumidor concreto.
- Interfaces genéricas com uma única implementação sem
  necessidade comprovada de substituição.
- Máquinas de estados paralelas.
- Duplicação de políticas de autorização.
- Novos serviços para operações simples.
- Camadas adicionais de evidência sem benefício funcional.
- Configurações para cenários ainda inexistentes.
- Validações redundantes que não representam controles
  independentes necessários.
- Fragmentação excessiva de responsabilidades.
- Mecanismos de recuperação mais complexos que o problema.
- Dependências artificiais entre entregas independentes.
- Documentação desproporcional à funcionalidade.

Esses indicadores devem motivar análise contextual.

Não constituem findings automaticamente.

---

## 6. Classificação de findings

Todo finding deve possuir severidade proporcional ao impacto
real da deficiência identificada.

| Severidade | Classificação | Tratamento padrão |
| --- | --- | --- |
| P0 | Critical | Bloqueia a entrega. |
| P1 | High | Bloqueia a entrega quando material e pertencente ao escopo. |
| P2 | Medium | Avaliar impacto, risco e necessidade de correção imediata. |
| P3 | Low | Normalmente não bloqueante. |
| P4 | Suggestion | Melhoria opcional ou backlog. |

A severidade técnica não substitui a avaliação de
bloqueio do incremento.

Um finding deve informar explicitamente se é bloqueante.

### 6.1. P0 — Critical

Aplicável a problemas como:

- Vulnerabilidade crítica de segurança.
- Bypass de autorização obrigatória.
- Perda ou corrupção relevante de dados.
- Execução destrutiva indevida.
- Exposição de informações sensíveis.
- Comprometimento grave de invariantes fundamentais.

Exige correção antes da entrega, conforme a governança aplicável.

### 6.2. P1 — High

Aplicável a problemas como:

- Regressão funcional relevante.
- Violação de requisito obrigatório.
- Progressão inválida de workflow.
- Execução de capability não autorizada.
- Quebra material de compatibilidade.
- Falha significativa de integridade de estado.
- Comportamento incorreto em caminho operacional suportado.
- Ausência de teste indispensável para uma garantia crítica.

Exige correção antes da aprovação quando o problema compromete
materialmente o objetivo ou a segurança da entrega.

### 6.3. P2 — Medium

Aplicável a problemas como:

- Cobertura insuficiente de comportamento relevante.
- Tratamento incompleto de falhas plausíveis.
- Inconsistência de contrato com impacto limitado.
- Regressão de performance relevante.
- Duplicação que dificulta manutenção.
- Deficiência operacional recuperável.

Não deve bloquear automaticamente.

A decisão depende do impacto, da frequência, do risco e do custo
da correção.

### 6.4. P3 — Low

Aplicável a problemas como:

- Pequenas inconsistências documentais.
- Melhorias pontuais de legibilidade.
- Nomenclatura pouco clara.
- Simplificações localizadas.
- Cobertura adicional de baixo risco.

Normalmente deve ser tratado como ressalva não bloqueante.

### 6.5. P4 — Suggestion

Aplicável a:

- Melhorias arquiteturais futuras.
- Refatorações opcionais.
- Otimizações ainda não justificadas por medições.
- Generalizações para novos consumidores.
- Funcionalidades complementares.
- Cenários hipotéticos sem impacto material confirmado.

Deve ser encaminhado para backlog.

Não bloqueia a entrega.

---

## 7. Qualidade dos findings

Um finding válido deve ser:

- Específico.
- Objetivo.
- Fundamentado.
- Reproduzível quando aplicável.
- Proporcional ao impacto.
- Acionável.
- Relacionado ao escopo da revisão.

### 7.1. Estrutura mínima

Cada finding deve informar:

| Campo | Conteúdo |
| --- | --- |
| ID | Identificador único. |
| Severidade | P0, P1, P2, P3 ou P4. |
| Bloqueante | Sim ou não, com justificativa quando necessário. |
| Localização | Arquivo, função ou linha relevante. |
| Evidência | Comportamento observado ou contrato violado. |
| Impacto | Consequência concreta. |
| Recomendação | Menor correção suficiente. |

A reprodução executável é desejável quando necessária para
confirmar o comportamento, mas não deve ser exigida para
problemas demonstráveis diretamente pelo código.

### 7.2. Findings inválidos

Não registrar como defeitos confirmados:

- Preferências pessoais de implementação.
- Suposições sem suporte no código.
- Cenários impossíveis pelos contratos existentes.
- Ausência de uma abstração opcional.
- Falta de funcionalidade não solicitada.
- Divergências sem impacto material.
- Riscos puramente especulativos.
- Otimizações sem benefício demonstrado.
- Ausência de evidências desproporcionais à garantia oferecida.

Quando não houver evidência suficiente, classificar como hipótese,
limitação ou oportunidade de investigação.

Não apresentar hipótese como defeito confirmado.

---

## 8. Revisão de planos

A revisão de um plano deve verificar sua capacidade de orientar
uma implementação correta, previsível e proporcional.

### 8.1. Critérios obrigatórios

Verificar, conforme aplicabilidade:

- Clareza do problema e do objetivo.
- Aderência ao código e à arquitetura atuais.
- Escopo delimitado.
- Requisitos coerentes.
- Dependências identificadas.
- Sequência de implementação viável.
- Contratos afetados.
- Compatibilidade.
- Riscos relevantes.
- Estratégia de testes.
- Critérios de aceite verificáveis.
- Estratégia de rollback proporcional.
- Autorizações e gates exigidos pela governança.

### 8.2. Planejamento incremental

Preferir planos que:

- Entreguem valor funcional independente.
- Possam ser implementados em pequenas etapas.
- Mantenham o projeto utilizável entre incrementos.
- Permitam validar resultados progressivamente.
- Evitem dependências desnecessárias.
- Adiem decisões que não são necessárias no momento.

O roadmap macro deve permanecer em alto nível.

O detalhamento técnico deve concentrar-se na próxima entrega
selecionada para implementação.

Não detalhar antecipadamente todas as funcionalidades futuras
sem necessidade concreta.

### 8.3. Microtarefas

Microtarefas devem possuir granularidade suficiente para:

- Implementação objetiva.
- Identificação de dependências.
- Verificação de resultado.
- Revisão e rollback proporcionais.

Evitar fragmentação artificial para aumentar rastreabilidade
sem melhorar a execução.

Não utilizar quantidade de tarefas como indicador de qualidade.

### 8.4. Aprovação do plano

Aprovar quando:

- O objetivo estiver corretamente compreendido.
- A solução for tecnicamente viável.
- Os requisitos obrigatórios estiverem contemplados.
- Os riscos materiais estiverem tratados.
- A implementação puder ser executada com previsibilidade.
- Não existirem defeitos bloqueantes.

Melhorias opcionais não devem impedir a aprovação.

A aprovação técnica da revisão não substitui os gates formais
de aprovação definidos pela governança do projeto.

---

## 9. Revisão de implementações e Pull Requests

A revisão deve considerar o código efetivamente alterado,
os contratos relacionados e seus caminhos operacionais.

### 9.1. Verificações essenciais

Avaliar conforme o escopo:

- Correção funcional.
- Aderência ao plano aprovado.
- Compatibilidade retroativa.
- Segurança.
- Autorização e território.
- Integridade de estado.
- Tratamento de falhas relevantes.
- Determinismo.
- Performance.
- Legibilidade.
- Acoplamento.
- Duplicação.
- Testes.
- Documentação necessária.

### 9.2. Aderência ao plano

Distinguir:

- Requisito obrigatório não atendido.
- Decisão de implementação equivalente.
- Melhoria opcional.
- Alteração material de escopo.
- Limitação previamente conhecida.

Não exigir fidelidade literal a uma abordagem de implementação
quando uma solução mais simples satisfaz corretamente
o mesmo contrato.

Mudanças materiais continuam sujeitas às regras de aprovação
e território existentes.

### 9.3. Revisão baseada no código

Sempre que possível:

- Identificar o HEAD efetivamente revisado.
- Identificar a baseline de comparação.
- Inspecionar o diff.
- Examinar produtores e consumidores relevantes.
- Conferir testes relacionados.
- Verificar os checks disponíveis.
- Identificar limitações da própria revisão.

Não aprovar ou reprovar exclusivamente com base na descrição
do Pull Request.

Não afirmar que testes foram executados quando apenas seus
resultados foram consultados.

---

## 10. Evidências proporcionais ao risco

A profundidade das evidências deve ser proporcional:

- À natureza da alteração.
- Ao impacto de uma falha.
- À criticidade do contrato.
- À possibilidade de regressão.
- À garantia que a funcionalidade oferece.

Utilizar os perfis FAST, STANDARD e STRICT existentes.

Não introduzir outro sistema paralelo de classificação
de risco exclusivamente para revisão.

### 10.1. FAST

Priorizar:

- Inspeção objetiva do código.
- Validação de contratos aplicáveis.
- Testes direcionados.
- Checks existentes.
- Evidência mínima suficiente.

Não exigir auditorias profundas ou campanhas extensas para
alterações simples e de baixo risco.

### 10.2. STANDARD

Priorizar:

- Testes positivos e negativos relevantes.
- Validação dos fluxos afetados.
- Compatibilidade.
- Verificação das dependências necessárias.
- CI aplicável.
- Evidência objetiva de atendimento aos requisitos.

### 10.3. STRICT

Ampliar a profundidade conforme os riscos concretos.

Pode exigir:

- Testes de integração.
- Testes de concorrência.
- Testes de recuperação.
- Provas de autorização.
- Verificação de efeitos observáveis.
- Benchmark direcionado.
- Revisão independente.
- Homologação específica de host.

Essas evidências devem ser exigidas quando necessárias,
não como checklist universal de todas as alterações.

### 10.4. Controles obrigatórios

Nenhum perfil pode dispensar:

- Autorizações obrigatórias.
- Controles de segurança aplicáveis.
- Restrições territoriais.
- Gates canônicos.
- Integridade de estado necessária.
- Contratos obrigatórios.
- Evidência indispensável à garantia oferecida.

Proporcionalidade não significa enfraquecimento de segurança.

---

## 11. Procedência e autoridade das evidências

Distinguir explicitamente:

| Categoria | Significado |
| --- | --- |
| DECLARED | Informação declarada pelo agente. |
| VALIDATED | Informação que passou por validação objetiva aplicável. |
| OBSERVED | Resultado observado por componente confiável. |
| AUTHORIZED | Operação permitida por autoridade válida. |
| UNKNOWN | Informação ou efeito ainda não confirmado. |

Essas categorias são conceitos de revisão.

Não implicam criação automática de novos campos,
schemas, serviços ou protocolos no runtime.

### 11.1. Regras fundamentais

- Uma declaração não comprova automaticamente um efeito.
- Uma autorização não comprova execução.
- Um teste criado não comprova que foi executado.
- Um resultado simulado não comprova homologação nativa.
- Um receipt válido não substitui autorização obrigatória.
- Uma operação confirmadamente negada não deve ser
  contabilizada como executada com sucesso.
- Ausência de evidência física não deve ser confundida com
  prova de que a operação falhou.
- Uma evidência incerta deve permanecer identificada como tal.

### 11.2. Profundidade de observação

Não exigir observação física individual de todas as ferramentas
como regra geral.

Preferir mecanismos já disponíveis:

- Receipts.
- Git diff.
- Arquivos produzidos.
- Testes.
- CodeGraph.
- Resultados do CI.
- Retornos confiáveis das ferramentas.
- Eventos disponibilizados pelos hosts.

Quando o contrato exigir efeito observado, não substituir
essa garantia por uma declaração do agente.

Quando a garantia não exigir observação física, utilizar
a menor evidência suficiente.

### 11.3. Limitações de host

Quando um host não disponibilizar determinada capacidade:

1. Identificar a limitação objetiva.
2. Descrever o impacto funcional.
3. Preservar os controles existentes.
4. Manter caminhos seguros disponíveis.
5. Registrar a funcionalidade não demonstrada.
6. Avaliar alternativa somente quando houver necessidade.

Não transformar automaticamente toda limitação de host
em obrigação de criar infraestrutura própria.

A limitação só deve bloquear quando comprometer um requisito
obrigatório da entrega.

---

## 12. Estratégia de testes

Os testes devem comprovar comportamentos relevantes,
não aumentar artificialmente métricas de cobertura.

### 12.1. Prioridades

Priorizar:

1. Regressões de defeitos confirmados.
2. Caminho positivo da funcionalidade.
3. Caminhos negativos relevantes.
4. Preservação dos contratos existentes.
5. Integrações diretamente afetadas.
6. Casos de segurança aplicáveis.
7. Casos de recuperação proporcionais ao risco.

### 12.2. Reutilização

Antes de exigir novos testes:

- Verificar a cobertura existente.
- Reutilizar fixtures adequadas.
- Estender testes quando suficiente.
- Evitar cenários duplicados.
- Preferir os mecanismos de teste já adotados.

### 12.3. Testes de integração

Exigir testes de integração quando testes isolados não
comprovarem o comportamento necessário.

Não exigir testes end-to-end completos para toda alteração
de função, configuração ou documentação.

Mocks, fixtures e executores controlados são válidos quando
compatíveis com o objetivo da prova.

Suas limitações devem ser respeitadas.

### 12.4. TDD e regressões

Para defeitos confirmados, favorecer:

1. Reprodução do comportamento incorreto.
2. Correção mínima.
3. Teste de regressão.
4. Execução das suítes aplicáveis.

Não exigir evidência histórica extensa do processo RED/GREEN
quando o teste de regressão e o resultado atual forem
suficientes, salvo exigência canônica aplicável.

### 12.5. Testes preexistentes

Não enfraquecer, remover ou desabilitar testes para
obter CI verde.

Falhas preexistentes devem ser identificadas e diferenciadas
das regressões introduzidas.

A existência de um teste falho na baseline não autoriza
ignorar seu impacto sobre a entrega atual.

---

## 13. Performance e eficiência

A performance é parte da qualidade arquitetural do projeto.

Avaliar, quando relevante:

- Latência de resposta dos MCPs.
- Quantidade de chamadas de ferramentas.
- Subprocessos.
- Operações de I/O.
- Consumo de CPU.
- Consumo de memória.
- Consultas ao armazenamento.
- Tamanho dos payloads.
- Consumo de tokens.
- Contexto enviado aos agentes.
- Recomputações desnecessárias.
- Eficiência dos caches existentes.

### 13.1. Benchmark proporcional

Utilizar benchmarks quando:

- A alteração afeta caminhos críticos.
- Existe uma regressão suspeita ou observada.
- A funcionalidade possui objetivo explícito de performance.
- A solução introduz custo operacional relevante.
- Uma decisão arquitetural depende de medição.

Preferir:

- Smoke benchmarks.
- Comparações direcionadas.
- Métricas existentes.
- Workloads representativos.
- Medições reproduzíveis.

Campanhas extensas devem ser reservadas para alterações
cujo risco ou objetivo justifique seu custo.

### 13.2. Otimização baseada em evidência

Não recomendar otimizações complexas exclusivamente
por benefício teórico.

Considerar:

- Custo da implementação.
- Custo de manutenção.
- Ganho observado.
- Impacto nos caminhos mais utilizados.
- Possíveis regressões funcionais.

Otimizações especulativas devem ser encaminhadas para backlog.

---

## 14. Processo de revisão

### Etapa 1 — Compreensão

Identificar o objetivo, escopo, baseline, requisitos
e critérios de aceite.

### Etapa 2 — Inspeção

Examinar o plano ou código relevante, contratos afetados,
dependências e evidências existentes.

### Etapa 3 — Validação

Conferir comportamento esperado, testes, compatibilidade,
segurança e performance aplicáveis.

### Etapa 4 — Classificação

Separar:

- Defeitos confirmados.
- Limitações.
- Ressalvas.
- Hipóteses.
- Melhorias opcionais.
- Problemas preexistentes.

### Etapa 5 — Proporcionalidade

Para cada finding, verificar:

- Existe impacto material?
- O problema pertence ao escopo?
- A correção é necessária agora?
- A recomendação é a menor suficiente?
- O finding realmente deve bloquear?

### Etapa 6 — Veredito

Emitir decisão objetiva, com os problemas confirmados
e as limitações relevantes.

### Etapa 7 — Encerramento

Quando os requisitos estiverem atendidos e não existirem
findings materiais bloqueantes, aprovar.

Não iniciar novas rodadas apenas para procurar melhorias
adicionais.

---

## 15. Revisões subsequentes

Em uma nova revisão do mesmo plano ou Pull Request:

1. Identificar a revisão anteriormente avaliada.
2. Identificar o novo HEAD ou snapshot.
3. Conferir os findings anteriores.
4. Analisar o diff corretivo.
5. Verificar regressões introduzidas pelas correções.
6. Consultar as evidências atualizadas.
7. Encerrar findings efetivamente tratados.
8. Atualizar o veredito.

### 15.1. Estabilidade dos critérios

Não alterar arbitrariamente os critérios de aceite entre
rodadas de revisão.

Não reabrir findings resolvidos sem evidência nova.

Não transformar sugestões anteriores em requisitos
obrigatórios sem justificativa material.

Não aumentar o escopo de testes apenas porque o autor
implementou corretamente a correção solicitada.

### 15.2. Novos findings

Novos findings podem ser registrados quando:

- Introduzidos pela correção.
- Revelados por evidência nova.
- Necessários para evitar regressão material.
- Relacionados a risco relevante não identificado anteriormente.

Não omitir um defeito real apenas para encerrar rapidamente
uma revisão.

Entretanto, não utilizar novas oportunidades de melhoria
como justificativa para prolongar artificialmente o processo.

### 15.3. Encerramento das rodadas

O objetivo é alcançar uma decisão técnica suficiente,
não uma implementação teoricamente perfeita.

Uma entrega pode ser aprovada com melhorias futuras
identificadas e devidamente classificadas.

Respeitar os limites de revisão e escalada estabelecidos
pela governança vigente.

---

## 16. Vereditos

Os seguintes vereditos representam decisões conceituais
de revisão técnica.

Devem ser mapeados para os valores canônicos do contrato
aplicável, sem introduzir novos enums ou estados no runtime.

| Veredito | Significado |
| --- | --- |
| PASS | Requisitos atendidos, sem findings materiais. |
| PASS_WITH_NITS | Requisitos atendidos, com ressalvas não bloqueantes. |
| REQUEST_CHANGES | Existem defeitos materiais que exigem correção. |
| BLOCKED | Não há condição suficiente para concluir ou prosseguir com segurança. |

### 16.1. PASS

Aplicável quando:

- Os requisitos obrigatórios foram atendidos.
- Não existem defeitos materiais identificados.
- As evidências são suficientes.
- Os controles aplicáveis foram preservados.

### 16.2. PASS_WITH_NITS

Aplicável quando:

- A entrega está funcionalmente correta.
- Não existem bloqueadores.
- Existem ajustes menores ou sugestões opcionais.
- As limitações residuais não comprometem o objetivo.

As ressalvas podem ser tratadas posteriormente.

### 16.3. REQUEST_CHANGES

Aplicável quando existe problema material confirmado
que impede a aprovação.

Deve informar exatamente:

- O que está incorreto.
- Onde está incorreto.
- Qual o impacto.
- Qual a menor correção suficiente.

Não utilizar REQUEST_CHANGES para impor melhorias opcionais.

### 16.4. BLOCKED

Aplicável quando uma condição indispensável impede
a avaliação ou continuidade segura.

Exemplos:

- Evidência obrigatória indisponível.
- Autoridade necessária não demonstrada.
- Contrato crítico não verificável.
- Dependência indispensável indisponível.

Diferenciar bloqueio operacional de defeito de implementação.

---

## 17. Definition of Done

Uma entrega pode ser considerada tecnicamente concluída quando,
conforme aplicabilidade:

- O problema funcional foi resolvido.
- Os requisitos obrigatórios foram atendidos.
- Os contratos existentes foram preservados.
- Os controles de segurança foram preservados.
- Os testes relevantes foram executados.
- O CI aplicável está verde.
- Não existem regressões materiais conhecidas.
- As limitações relevantes estão documentadas.
- Existe estratégia de rollback proporcional.
- Não existem findings materiais bloqueantes.

Os gates formais definidos pela governança continuam aplicáveis.

Não exigir por padrão:

- Cobertura exaustiva de cenários hipotéticos.
- Campanhas quantitativas extensas.
- Homologação de todos os hosts.
- Novos manifestos criptográficos.
- Novos sistemas de evidência.
- Matrizes documentais excessivas.
- Refatorações não relacionadas.
- Implementação antecipada de backlog.
- Novas abstrações sem benefício comprovado.

---

## 18. Formato do relatório de revisão

O relatório deve ser objetivo e proporcional à complexidade
da entrega.

### Identificação

- Artefato revisado.
- HEAD ou revisão analisada.
- Baseline, quando aplicável.
- Objetivo e escopo.

### Veredito

- Resultado da revisão.
- Quantidade de findings por severidade.
- Condições materiais para aprovação, se existentes.

### Findings

Informar:

- Identificador.
- Severidade.
- Localização.
- Evidência.
- Impacto.
- Correção mínima.
- Caráter bloqueante.

### Evidências

Resumir:

- Testes examinados.
- Testes efetivamente executados, quando houver.
- Checks consultados.
- Resultados observados.
- Limitações da validação.

### Conclusão

Informar objetivamente:

- Se a entrega está aprovada.
- Se pode avançar para os gates formais seguintes.
- Quais correções ainda são necessárias.
- Quais melhorias foram encaminhadas para backlog.

Não gerar relatórios extensos quando uma revisão curta
for suficiente.

---

## 19. Prompt corretivo para implementação

Quando houver necessidade de correção, fornecer um prompt
objetivo para o agente implementador.

O prompt deve conter:

1. Identificação do artefato e revisão.
2. Findings confirmados que exigem correção.
3. Evidências e impactos relevantes.
4. Resultado esperado.
5. Restrições de escopo.
6. Testes necessários.
7. Critérios de aceite.

### Regras

- Limitar o prompt aos problemas confirmados.
- Não incluir sugestões opcionais como obrigatórias.
- Não solicitar refatoração ampla sem necessidade.
- Não introduzir novas funcionalidades.
- Não alterar contratos não relacionados.
- Não exigir provas desproporcionais.
- Não antecipar entregas futuras.
- Preservar os controles existentes.

Quando não houver correções obrigatórias, não gerar
prompt corretivo desnecessário.

---

## 20. Backlog e evolução futura

Melhorias não essenciais devem ser encaminhadas ao backlog,
quando possuírem benefício suficiente para justificar seu registro.

Cada item deve indicar minimamente:

- Problema ou oportunidade.
- Benefício esperado.
- Motivação.
- Condição para priorização.

Evitar backlog excessivamente detalhado para funcionalidades
ainda não selecionadas.

A priorização deve considerar:

- Frequência do problema.
- Impacto funcional.
- Risco.
- Custo de manutenção.
- Ganho de performance.
- Demanda real.
- Disponibilidade de capacidades nos hosts.

Uma melhoria adiada não representa automaticamente
uma deficiência da entrega atual.

---

## 21. Antipadrões de revisão

Os revisores devem evitar:

### Perfeccionismo

Bloquear uma solução adequada por existir uma solução
teoricamente superior.

### Expansão contínua de escopo

Adicionar novos requisitos a cada rodada sem necessidade
material.

### Governança excessiva

Exigir mecanismos de autorização, validação, evidência ou
persistência mais complexos que a funcionalidade demanda.

### Testes desproporcionais

Exigir cobertura exaustiva de cenários sem relação
com o risco da alteração.

### Abstração prematura

Recomendar componentes genéricos para funcionalidades
ou consumidores ainda inexistentes.

### Paridade artificial

Exigir equivalência entre hosts com capacidades
fundamentalmente diferentes.

### Evidência artificial

Confundir quantidade de documentos, logs, hashes ou
manifestos com qualidade da prova.

### Findings especulativos

Apresentar hipóteses como defeitos comprovados.

### Revisão interminável

Continuar solicitando correções depois que os requisitos
obrigatórios já foram satisfeitos.

### Aprovação superficial

Aprovar apenas porque os testes passaram, sem considerar
os contratos e comportamentos relevantes.

### Simplificação insegura

Remover controles obrigatórios sob a justificativa
de reduzir complexidade.

---

## 22. Checklist final do revisor

Antes de emitir o veredito, verificar:

- [ ] Compreendi o objetivo da alteração.
- [ ] Avaliei o código ou plano efetivamente revisado.
- [ ] Considerei os contratos afetados.
- [ ] Fundamentei os findings em evidências.
- [ ] Diferenciei regressões de problemas preexistentes.
- [ ] Classifiquei severidade e impacto adequadamente.
- [ ] Exigi evidências proporcionais ao risco.
- [ ] Preservei os controles obrigatórios.
- [ ] Evitei expansão desnecessária de escopo.
- [ ] Recomendei a menor correção suficiente.
- [ ] Separei sugestões opcionais de bloqueadores.
- [ ] Registrei as limitações relevantes da revisão.
- [ ] Estou aprovando quando não existem bloqueadores materiais.

Este checklist é uma orientação de revisão.

Não exige um novo mecanismo de persistência, receipt,
manifesto ou framework de validação.

---

## 23. Regra fundamental

Uma revisão de qualidade deve reduzir riscos e melhorar
a confiabilidade da solução, sem criar complexidade
desnecessária.

Quando uma implementação:

- Resolve o problema solicitado.
- Preserva os contratos e controles existentes.
- Possui evidências suficientes.
- Não introduz regressões materiais.
- Não possui defeitos bloqueantes.

Ela deve ser aprovada tecnicamente.

Melhorias adicionais devem evoluir por demanda,
em incrementos independentes e proporcionais ao risco.

O objetivo não é construir a solução mais sofisticada possível.

O objetivo é construir a solução mais simples que seja
correta, segura, determinística, eficiente e sustentável.
