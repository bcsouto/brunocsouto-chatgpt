# Contagem e validação | helper 2.2.1

Aplique a prioridade definida no SKILL.md. Execução é opcional e depende do host; Chat continua capaz de produzir texto sem script. Não use EXACT quando só houver estimativa.

## Condição para declarar EXACT

Declare EXACT somente depois de uma chamada de execução concluída nesta sessão que calcule o texto final e retorne o resultado. Disponibilidade de ferramenta, cálculo mental, estimativa visual ou mera afirmação de ter contado não bastam. Se não executou a contagem, use ESTIMATED, mesmo para uma frase curta aparentemente fácil de contar. Não reutilize recibo de outra versão. Essa condição vale também para a tabela de /debug e a seção Verificado de /revisar.

## Unidade e escopo

A unidade local é ponto de código Unicode (len da string em Python 3). Inclua o texto publicável completo: espaços, quebras, referências destinadas à publicação, assinatura, hashtags e URLs. Inclua também os marcadores • e as linhas em branco. Exclua curadoria, painel, cercas do bloco, identificador text e comentários externos. FORMATO-POSTAGEM.md define a apresentação; o arquivo de contagem e ultimo_post recebem somente o conteúdo do bloco, preservando seus caracteres. Passe um arquivo contendo somente o texto publicável; o helper não tenta separar automaticamente comentários de um documento misto.

Sem normalização: é conta 1; e + acento combinante conta 2; 😀 conta 1; emoji com modificador/ZWJ pode contar vários; CRLF conta 2 e LF conta 1. Bytes não são caracteres; clusters visuais não são esta unidade. Arquivos são UTF-8, BOM inicial é assinatura de codificação excluída; quebras e espaços finais restantes são preservados. Não remova silenciosamente uma quebra final: ela entra se estiver no texto.

O estado 2.2.0 não limita o armazenamento de ultimo_post. O limite editorial é validado separadamente para prontidão. O método local não foi homologado com o contador/interface de publicação do LinkedIn; não afirme equivalência. 2.900 é limite editorial interno.

## Uso com executor

Os caminhos abaixo são relativos à raiz do pacote. Se somente a pasta da habilidade estiver disponível, use scripts/editorial_helper.py a partir dela. Com executor sem acesso aos scripts, pode-se calcular a extensão diretamente sobre o texto final pela mesma definição Unicode. Informe só o que foi executado. A validação de estado exige os esquemas corretos. Sem cálculo verificável, siga a seção Sem executor.

Com Python 3.8 ou posterior, a partir da raiz do pacote:

```text
python skills/instructions/scripts/editorial_helper.py count post.txt
python skills/instructions/scripts/editorial_helper.py validate-state estado.json
python skills/instructions/scripts/editorial_helper.py migrate-state estado-antigo.json
```

Cada argumento de entrada pode ser um arquivo ou o marcador `-` para dados UTF-8 pela entrada padrão, no máximo uma vez por chamada. Não acrescente uma quebra ao enviar o texto. A opção count --limit N permite conferir um limite positivo já solicitado sem alterar o padrão. Quando o pedido remover o teto numérico, use count --no-limit. O recibo continua registrando o comparativo com o padrão.

Helper usa somente biblioteca padrão; nenhum acesso de rede, API key ou instalação de dependência. Resolve schemas pela própria localização. Aplica os termos estruturais usados pelos dois schemas incluídos, sem ser implementador genérico Draft 2020-12; termos desconhecidos falham explicitamente. Saída JSON UTF-8; código 0 válido, 1 inválido, 2 erro de leitura/execução.

count retorna count_mode EXACT, character_count, unidade e SHA-256 dos bytes UTF-8 do texto decodificado. É recibo técnico local; apresente ao usuário a contagem e seu método em linguagem simples, sem entregar esse recibo como auditoria JSON. Hash vincula versão textual, não verdade factual.

validate-state valida o estado e o comprimento contra limite_editorial quando a prontidão é declarada, preservando rascunhos longos. Sem opções, count usa o padrão de 2.900 em seu recibo; esse indicador isolado não substitui uma exceção explicitamente solicitada.

Após qualquer alteração publicável, conte novamente e regenere recibo/auditoria; não reutilize contagem de versão anterior. Um ajuste de comentário externo não muda a contagem do post, mas deve continuar separado.

## Sem executor

Continue criação/revisão com ESTIMATED e margem conservadora; busque no máximo 2.600 na estimativa e reduza se houver dúvida. Declare estimativa quando informar número. Não prometa limite garantido nem validação automatizada. Se a estimativa superar o limite aplicável, marque FALHA e revisão mesmo sem contagem exata. Os 2.600 estimados são margem para o padrão de 2.900; uma exceção explícita segue seu próprio limite e deve manter margem conservadora.

Campos textuais obrigatórios devem conter ao menos um caractere não branco; schema e helper rejeitam conteúdo composto apenas de espaços.

## Contratos e testes

Estado atual 2.2.0 e auditoria interna 2.1.0. Estados 1.3.0, 2.0.0 e 2.1.0 admitem migração. O helper compara a quantidade de hashtags com a lista de idiomas quando ambas são declaradas. Não classifica idiomas automaticamente. No contrato de auditoria 2.1.0, EXACT exige o `sha256_utf8` do recibo da redação auditada e o texto correspondente. ESTIMATED omite o hash. Arquivos históricos sem hash só permitem conferir a extensão do texto apresentado; a identidade da redação original permanece desconhecida. Validação legada retorna aviso de compatibilidade e não comprova prontidão atual. Migração de estado preserva os dados sem avaliação automática. Veja [testes e ativação](ATIVACAO-TESTES.md) e execute a suíte incluída antes de distribuir alterações no helper ou nos schemas.

O comando validate-audit e os arquivos post-audit permanecem apenas para manutenção, testes de coerência de veredictos e leitura histórica. O comando valida um arquivo existente; não gera auditorias. Não crie um JSON intermediário de auditoria para uma tarefa editorial. O fluxo de /debug e /revisar entrega texto, e somente a exportação de estado solicitada entrega JSON.
