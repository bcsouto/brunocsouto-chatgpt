# Marketplace de plugins de Bruno Corrêa Souto · [in/brunocsouto](https://www.linkedin.com/in/brunocsouto)

Catálogo independente de plugins para ChatGPT e Codex. Os quatro plugins reúnem 34 habilidades em português do Brasil.

## Plugins

| Plugin | Categoria | O que faz |
|---|---|---|
| [Otimiza.In](plugins/otimiza-in) · [ZIP 0.23.0](https://github.com/bcsouto/brunocsouto-chatgpt/releases/download/catalogo-v1.2.0/otimiza-in-0.23.0.zip) | Comunicação técnica | Onze comandos para criar, revisar e comparar posts técnicos no LinkedIn. Avalia estilo e autenticidade, atualiza fontes, verifica limites do feed, prepara carrosséis e analisa métricas fornecidas. A publicação fica a cargo do autor. |
| [Coyote Photos](plugins/coyote-photos) · [ZIP 0.7.3](https://github.com/bcsouto/brunocsouto-chatgpt/releases/download/catalogo-v1.2.0/coyote-photos-0.7.3.zip) | Fotografia | Diagnostica ruído, iluminação e danos, ajusta regiões da foto e oferece proteção facial, ampliação e comparação de versões. Trabalha em cópias. O processamento local requer Python e Pillow. A restauração generativa depende de um editor de imagens disponível. |
| [PharmaAI Governance 2.3.0](plugins/pharmaai-governance) · [Instalação](docs/INSTALACAO.md#análise-230) | Regulatório e governança de IA | Apoia equipes de saúde e do setor farmacêutico na análise de normas, evidências e estudos. Inclui 72 perguntas do NIST AI RMF 1.0 e conferência de evidências. Avalia riscos, impacto de IA, segurança, fornecedores, políticas e controles. Recebe triagens do Ecossistema Regulatório e prepara relatórios com fontes e pendências. |
| [AnvisaLegis · Auditoria 2.3.0](plugins/anvisalegis-auditoria) · [Instalação](docs/INSTALACAO.md#análise-230) | Auditoria regulatória | Consulta atos da Anvisa, reconstrói a vigência em uma data, compara versões, confere anexos, remissões e prazos e extrai requisitos. Confere transições do SNCR e divergências entre listas. Organiza matrizes e exporta evidências para revisão. A verificação de fontes atualizadas depende do acesso aos documentos oficiais. |

### Indicadores e séries históricas · catálogo 1.3.0

Em PharmaAI Governance ou AnvisaLegis, selecione o plugin e peça `/dashboard Compare as duas rodadas fictícias de Horizonte e explique os itens indeterminados.` Os módulos oferecem 14 indicadores, exportação JSON e CSV e painel HTML local. O XLSX requer bibliotecas opcionais. Consulte os guias de [governança](plugins/pharmaai-governance/skills/relatar-governanca/references/ANALISE.md) e [auditoria](plugins/anvisalegis-auditoria/skills/exportar-auditoria/references/ANALISE.md).

## Como adicionar

**ChatGPT na web** · Use o ZIP individual da versão desejada. Para os dois plugins 2.3.0, confira a [instalação](docs/INSTALACAO.md#análise-230). Em Plugins, escolha a opção de envio de arquivo ZIP, se estiver disponível para sua conta. Selecione o arquivo sem descompactá-lo. Use o nome do plugin antes de um atalho como `/menu` ou `/versao`. A disponibilidade de pesquisa, execução de código e edição de imagens varia por ambiente.

**Espaços de trabalho com importação do GitHub** · O administrador pode importar o marketplace pela URL `https://github.com/bcsouto/brunocsouto-chatgpt`, com o campo de caminho vazio. Confira os quatro plugins e configure as permissões de instalação do espaço.

**Codex** · Adicione o catálogo e execute apenas as linhas de instalação desejadas.

```bash
codex plugin marketplace add bcsouto/brunocsouto-chatgpt
codex plugin add otimiza-in@brunocsouto-chatgpt
codex plugin add coyote-photos@brunocsouto-chatgpt
codex plugin add pharmaai-governance@brunocsouto-chatgpt
codex plugin add anvisalegis-auditoria@brunocsouto-chatgpt
```

## Atualizações

As [versões no GitHub](https://github.com/bcsouto/brunocsouto-chatgpt/releases) trazem ZIPs individuais e somas SHA-256 por edição. Confira se a versão do ZIP coincide com a do catálogo na branch `main`. Para cópias importadas por ZIP, siga o [guia de atualização](docs/INSTALACAO.md). No Codex, atualize o catálogo com `codex plugin marketplace upgrade brunocsouto-chatgpt` e confira a versão instalada. Em espaços com sincronização pelo GitHub, a atualização depende da configuração do administrador.

## Desenvolvimento

- [Manifesto do marketplace](.agents/plugins/marketplace.json) e [instruções de instalação e testes](docs/INSTALACAO.md).
- [Validação automática](.github/workflows/catalogo.yml) de estrutura, licenças, integridade e funcionamento com dados sintéticos.
- [Segurança](SECURITY.md), [privacidade](PRIVACY.md), [revisão técnica](docs/REVISAO.md) e [histórico](CHANGELOG.md).

Este catálogo é mantido pelo autor no GitHub. A distribuição pelo repositório é independente da análise para o diretório oficial da OpenAI. As análises regulatórias exigem conferência humana e não representam orientação oficial da Anvisa.

## Licença

Código sob [MIT](LICENSES/MIT.txt). Instruções, textos e imagens autorais sob [CC BY-NC-ND 4.0](LICENSES/CC-BY-NC-ND-4.0.txt). Você pode baixar e usar os pacotes para fins não comerciais e compartilhar o conteúdo autoral sem alterações, com atribuição. Consulte o [LICENSE](LICENSE) e os termos individuais de cada plugin. Avisos de terceiros são preservados.

Bruno Corrêa Souto · [in/brunocsouto](https://www.linkedin.com/in/brunocsouto)
