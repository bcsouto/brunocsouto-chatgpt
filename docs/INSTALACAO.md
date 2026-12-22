# Instalação e atualização

## Pacotes do catálogo 1.5.0

| Plugin | Arquivo individual | Primeiro teste |
|---|---|---|
| [Coyote Photos](../plugins/coyote-photos) | `coyote-photos-0.8.2.zip` | Peça `/diagnostico` em uma paisagem autorizada e confira se o original foi preservado. |
| [PharmaAI Governance](../plugins/pharmaai-governance) | `pharmaai-governance-2.3.1.zip` | Use `/riscos` para separar controles propostos e testados em um caso fictício. |
| [AnvisaLegis \| Auditoria](../plugins/anvisalegis-auditoria) | `anvisalegis-auditoria-2.3.1.zip` | Use `/extrair` em um ato público e confira o fundamento de cada requisito. |

## Verificar o download

1. Abra as [versões do GitHub](https://github.com/bcsouto/brunocsouto-chatgpt/releases) e localize a edição desejada. Os arquivos **Source code** contêm o catálogo inteiro. Se o ZIP individual da tabela ainda não estiver disponível, siga [Construir e testar](#construir-e-testar).
2. Baixe o ZIP e `SHA256SUMS.txt` da mesma edição em uma pasta separada. No PowerShell, execute `Get-FileHash -Algorithm SHA256 .\*.zip` e compare o resultado com a linha do mesmo arquivo. No Linux com GNU coreutils, use `sha256sum --check --strict --ignore-missing SHA256SUMS.txt` e confirme um resultado `OK` para **cada** ZIP escolhido.
3. Se faltar a linha correspondente ou a soma divergir, interrompa a instalação. Confira a origem e repita o download.

## ChatGPT

Na área de plugins, escolha a opção de enviar um ZIP, se disponível. Selecione o arquivo individual sem descompactá-lo e confira a conta ou o espaço de destino. Para atualizar uma cópia pessoal, abra o plugin existente e use a opção de edição ou atualização disponível na conta. Preserve uma cópia do que personalizou antes de substituir arquivos. Uma importação por ZIP não recebe atualizações automáticas do GitHub.

Selecione o plugin, peça `/versao` e `/menu` e compare o resultado com o pacote escolhido. Os [recursos do ChatGPT](https://help.openai.com/pt-br/articles/20001256-plugins-in-chatgpt) variam conforme plano, cliente e permissões.

## Importação administrada do GitHub

Na gestão de plugins do espaço, informe `https://github.com/bcsouto/brunocsouto-chatgpt`, deixe o caminho vazio e escolha `main` quando solicitado. Confira os três nomes do [manifesto](../.agents/plugins/marketplace.json) e as permissões antes de importar. Use a sincronização manual para antecipar a próxima verificação. Retirar um item do catálogo não exclui uma cópia já importada no espaço. Consulte a [documentação da OpenAI](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Codex

Siga os [comandos de instalação](../README.md#como-instalar). Confira a sintaxe da versão local com `codex plugin --help` e `codex plugin marketplace --help`. Em clientes compatíveis, consulte o catálogo com `codex plugin list -m brunocsouto-chatgpt` e atualize a origem com `codex plugin marketplace upgrade brunocsouto-chatgpt`. Confira a versão efetivamente instalada após a atualização.

## Exercício Horizonte

Selecione PharmaAI Governance ou AnvisaLegis e peça `/indicadores Compare as duas rodadas fictícias de Horizonte.` Confira se a proporção de sistemas avaliados passa de 50% para 100%. Com `/dashboard`, examine as bases de cálculo e os itens indeterminados. Nenhum agendamento é criado.

Para executar localmente, entre em `plugins/pharmaai-governance/skills/relatar-governanca` ou `plugins/anvisalegis-auditoria/skills/exportar-auditoria`. Use uma pasta nova fora do catálogo como destino.

```bash
python -B scripts/analytics.py assets/rodada-1.json assets/rodada-2.json --saida ../../../../ensaio-horizonte
```

A execução básica usa a biblioteca padrão. Para `--xlsx`, use XlsxWriter e openpyxl. Para `--reconciliar`, use pandas. As dependências da suíte completa estão em requirements.txt. Esses testes locais não comprovam a disponibilidade do executor na conta.

Para uma triagem, anexe um registro fictício compatível e peça `/evidencias Confira o corte e liste as hipóteses pendentes do Ecossistema Regulatório.` O resultado deve separar prioridade e confirmação. Consulte o [procedimento](../plugins/pharmaai-governance/skills/auditar-evidencias/references/INTERCAMBIO.md) para validação local.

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

A pasta `dist` recebe os três ZIPs e `SHA256SUMS.txt`. Use uma pasta de saída nova para cada versão. A automação não publica no diretório da OpenAI.


## Publicação pelo mantenedor

Confira se os nomes da tabela coincidem com os manifestos, o fluxo de publicação e as somas. Após a validação da branch `main`, abra [Validação do catálogo](https://github.com/bcsouto/brunocsouto-chatgpt/actions/workflows/catalogo.yml) e confira a versão de destino antes de marcar a publicação manual. A opção desmarcada executa apenas os testes. Use uma nova tag para cada edição e mantenha os arquivos das anteriores.
