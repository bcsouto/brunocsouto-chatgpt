# Plugins para ChatGPT e Codex

Catálogo independente de [Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) com ferramentas em português para edição de fotos, governança de inteligência artificial e auditoria de normas sanitárias.

**Catálogo 1.5.0** · 3 plugins · 33 habilidades · [Instalação e atualização](docs/INSTALACAO.md) · [Versões e downloads](https://github.com/bcsouto/brunocsouto-chatgpt/releases)

## Escolha um plugin

| Plugin | Habilidades | O que você pode fazer |
|---|---:|---|
| [Coyote Photos 0.8.1](plugins/coyote-photos) | 8 | Corrija a iluminação por região, proteja rostos e compare versões da foto antes de exportar uma cópia. |
| [PharmaAI Governance 2.3.1](plugins/pharmaai-governance) | 13 | Avalie riscos de IA, examine evidências e acompanhe indicadores de governança no setor farmacêutico e em outras áreas. |
| [AnvisaLegis \| Auditoria 2.3.1](plugins/anvisalegis-auditoria) | 12 | Consulte atos da Anvisa, reconstrua a redação aplicável em uma data e organize requisitos e prazos por dispositivo. |

## Primeiros passos

Selecione o plugin pelo nome e descreva a tarefa. Use `/menu` para ver os atalhos ou `/versao` para conferir a versão instalada. Os atalhos valem para o plugin selecionado.

- **Coyote Photos** · `/contraluz` Clareie o assunto sem alterar o fundo nem clarear o cabelo. Mostre o antes e o depois.
- **PharmaAI Governance** · `/fornecedor` Revise este contrato fictício e indique quais controles de retenção e exclusão de dados ainda precisam de evidências.
- **AnvisaLegis | Auditoria** · `/vigencia` Reconstrua a redação deste artigo na data indicada. Cite os atos que o alteraram e destaque as fontes pendentes.

Para passar de uma auditoria normativa à avaliação de controles, peça `/transferir` no AnvisaLegis. Revise o registro, anexe-o ao PharmaAI Governance e use `/evidencias`. A transferência é manual.

Os dois plugins regulatórios oferecem 14 indicadores, comparação de rodadas, painel HTML local e exportação em JSON e CSV. O formato XLSX requer bibliotecas adicionais. Pratique com [o caso fictício Horizonte](docs/INSTALACAO.md#exercício-horizonte).

## Como instalar

- **ChatGPT** · Na [página de versões](https://github.com/bcsouto/brunocsouto-chatgpt/releases), escolha o ZIP individual e o arquivo de somas da mesma edição. [Confira a integridade](docs/INSTALACAO.md#verificar-o-download) antes de importar o ZIP, se a opção estiver disponível na sua conta.
- **Espaço de trabalho** · Para importar o [marketplace](.agents/plugins/marketplace.json) pelo GitHub, siga as [orientações para administradores](docs/INSTALACAO.md#importação-administrada-do-github).
- **Codex** · Adicione o catálogo e execute apenas as linhas dos plugins desejados. Confira os comandos disponíveis com `codex plugin --help`.

```bash
codex plugin marketplace add bcsouto/brunocsouto-chatgpt
codex plugin add coyote-photos@brunocsouto-chatgpt
codex plugin add pharmaai-governance@brunocsouto-chatgpt
codex plugin add anvisalegis-auditoria@brunocsouto-chatgpt
```

## Limites e privacidade

Use fotos autorizadas e documentos anonimizados. A pesquisa, a leitura de arquivos, a execução de código e a edição de imagens dependem do ambiente. As análises exigem revisão humana. O catálogo não representa a Anvisa. A distribuição pelo GitHub é independente do diretório oficial da OpenAI.

## Documentação

- [Instalação, atualização e testes](docs/INSTALACAO.md) · [Histórico](CHANGELOG.md) · [Revisão técnica](docs/REVISAO.md)
- [Segurança](SECURITY.md) · [Privacidade](PRIVACY.md) · [Validação automática](https://github.com/bcsouto/brunocsouto-chatgpt/actions/workflows/catalogo.yml)
- [Termos do catálogo](LICENSE) · [Licenças e avisos por componente](LICENSES/README.md)

O código segue a licença [MIT](LICENSES/MIT.txt). As instruções, os textos e as imagens autorais seguem a [CC BY-NC-ND 4.0](LICENSES/CC-BY-NC-ND-4.0.txt). Preserve os avisos de terceiros e confira os termos de cada pacote.
