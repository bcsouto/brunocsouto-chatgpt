# Instalação e manutenção

## Editor e fotografia

O catálogo 1.4.0 contém `otimiza-in-0.24.0.zip` e `coyote-photos-0.8.0.zip` quando distribuído por ZIP. Confira os arquivos na [página de versões](https://github.com/bcsouto/brunocsouto-chatgpt/releases). Se ainda não estiverem publicados, use o catálogo da branch main ou siga [Construir e testar](#construir-e-testar). Confira /versao com cada plugin selecionado.

- No Otimiza.In, compare “Pode revisar até 10/01” e “Deve revisar até 11/01” com /diferencas. Confira modalidade, prazo e necessidade de validação.
- No Coyote Photos, use /contraluz com uma foto autorizada e o assunto indicado. Confira o resultado nas áreas excluídas e na escala nativa. Não envie fotos pessoais ao repositório.

## Análise 2.3.0

Use a branch `main` do catálogo ou procure `pharmaai-governance-2.3.0.zip` e `anvisalegis-auditoria-2.3.0.zip` nas [versões do GitHub](https://github.com/bcsouto/brunocsouto-chatgpt/releases). Se os ZIPs da versão 2.3.0 ainda não estiverem disponíveis, siga [Construir e testar](#construir-e-testar) nesta revisão. Não use um ZIP anterior para testar os atalhos novos.

Selecione cada plugin e envie `/versao` e `/menu`. Confira 2.3.0, 13 módulos no PharmaAI Governance e 12 no AnvisaLegis. Peça `/indicadores Compare as rodadas fictícias de Horizonte.` A proporção de sistemas avaliados passa de 50% para 100%. O painel não cria agendamentos.

Para executar localmente, entre em `plugins/pharmaai-governance/skills/relatar-governanca` ou `plugins/anvisalegis-auditoria/skills/exportar-auditoria`. Use uma pasta nova fora do catálogo como destino.

```bash
python -B scripts/analytics.py assets/rodada-1.json assets/rodada-2.json --saida ../../../../ensaio-horizonte
```

A execução básica usa a biblioteca padrão. Para `--xlsx` use XlsxWriter e openpyxl. Para `--reconciliar` use pandas. As dependências da suíte completa estão em requirements.txt. Esses testes locais não comprovam a disponibilidade do executor na conta.

Para uma triagem, anexe um registro fictício compatível e peça `/evidencias Confira o corte e liste as hipóteses pendentes do Ecossistema Regulatório.` O resultado deve separar prioridade e confirmação. Consulte o [procedimento](../plugins/pharmaai-governance/skills/auditar-evidencias/references/INTERCAMBIO.md) para validação local.

## ChatGPT na web

1. Baixe o ZIP do plugin na [página de versões](https://github.com/bcsouto/brunocsouto-chatgpt/releases). O arquivo de código-fonte do GitHub contém o catálogo inteiro e não serve como ZIP individual.
2. Confira o nome e compare a soma com SHA256SUMS.txt. No PowerShell, use `Get-FileHash -Algorithm SHA256 .\*.zip`. No Linux, com os quatro arquivos e a lista juntos, use `sha256sum -c SHA256SUMS.txt`. A soma detecta alteração do arquivo. Verifique também a origem do download.
3. Se o recurso de upload estiver disponível, abra Plugins no ChatGPT, selecione o envio de ZIP e escolha o arquivo individual. Confira o nome e a versão. O envio cria uma cópia na conta ou no espaço escolhido. Uma cópia pessoal não acompanha automaticamente as atualizações do repositório.
4. Para atualizar, selecione o plugin existente e a opção de atualização por ZIP quando disponível. Confira o destino antes de confirmar. Evite substituir um plugin pessoal de mesmo identificador sem uma cópia de segurança.

Consulte os [recursos e limites no ChatGPT](https://help.openai.com/pt-br/articles/20001256-plugins-in-chatgpt). Alguns recursos variam por plano, plataforma e permissão do espaço.

## Importação administrada do GitHub

Na gestão de plugins, use a importação de marketplace do GitHub. Informe apenas a URL do repositório, deixe Path vazio e selecione a branch main, quando solicitado. O catálogo usa `.agents/plugins/marketplace.json`. O administrador controla instalação e autenticação. A [documentação de sincronização](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github) descreve a sincronização diária, a atualização manual e a gestão de permissões. Não exclua a origem para tentar atualizá-la.

## Codex

Veja os [comandos de instalação](../README.md#como-adicionar). Use `codex plugin list -m brunocsouto-chatgpt` para conferir versões e `codex plugin marketplace upgrade brunocsouto-chatgpt` para atualizar a origem. Para remover uma cópia instalada por esse catálogo, use por exemplo `codex plugin remove otimiza-in@brunocsouto-chatgpt`. Confira a origem antes de remover.

## Primeiro teste

Escolha o plugin nominalmente. Para Otimiza.In, peça a revisão de um post fictício. Para Coyote Photos, compare cópias de uma paisagem autorizada. Para PharmaAI Governance, avalie uma política fictícia. Para AnvisaLegis, extraia prazos de um trecho público. Use uma conversa por caso e revise os dados da saída. Não envie informações de pacientes, credenciais, documentos de identidade ou anexos privados.

## Construir e testar

Em uma cópia limpa, use Python 3.12 em ambiente virtual fora da pasta do projeto. O empacotamento usa apenas a biblioteca padrão. O Coyote requer Pillow. A validação opcional de esquemas no AnvisaLegis pode usar jsonschema. Leia a origem das dependências antes da instalação.

```bash
python -B tools/pacotes.py
python -B tools/pacotes.py --verificar
python -B tools/test_seguranca.py
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python -B tools/test_convivencia.py
python -B tools/testar.py
```

A pasta dist recebe os quatro ZIPs e SHA256SUMS.txt. Use uma pasta de saída nova para cada versão. A automação não publica no diretório da OpenAI.
