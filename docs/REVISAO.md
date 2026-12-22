# Revisão técnica do catálogo

## 1.5.0 · 22/12/2026

A distribuição inclui apenas Coyote Photos 0.8.2 (8 habilidades), PharmaAI Governance 2.3.1 (13) e AnvisaLegis | Auditoria 2.3.1 (12). A validação compara o manifesto, os diretórios, os ZIPs e o arquivo de somas. Também confere os menus, as versões e as descrições exibidas nos guias.

A edição inclui verificações adicionais de formatos, caminhos, limites de leitura e integridade. O [registro de segurança](../SECURITY.md) descreve a mitigação do aviso do Pillow e os limites dos testes. Os testes usam imagens e registros sintéticos. Confira a [execução correspondente ao commit](https://github.com/bcsouto/brunocsouto-chatgpt/actions/workflows/catalogo.yml) e repita o [teste em cada cliente](INSTALACAO.md). Os resultados das seções seguintes pertencem às respectivas versões históricas.

## 1.4.0 · 21/12/2026

Otimiza.In 0.24.0 inclui /menu, /diferencas, conferência de endereços, cobertura por métrica e pendências de comparabilidade. Coyote Photos 0.8.0 inclui /contraluz, alerta para clareamento do cabelo, correção para tons de cinza e veto de riscos regionais. Os dois plugins regulatórios continuam em 2.3.0.

A suíte usa textos e imagens sintéticos. No editor, confirme a preservação literal dos qualificadores e a revisão humana mesmo quando a diferença automática for vazia. Na fotografia, verifique limite de alteração, exclusões, sobreposições e efeitos em RGB e escala de cinza. Não extrapole esses testes para qualidade visual em pessoas reais, execução generativa ou comportamento de publicação no LinkedIn.

## 1.3.0 · 21/12/2026 · revisão incorporada à Release 1.4.0

PharmaAI Governance e AnvisaLegis · Auditoria 2.3.0 compartilham 14 indicadores, comparações por corte, painel HTML local, exportação e exercício fictício Horizonte. Mantêm a seleção explícita, as licenças e a ponte 2.0.0. Otimiza.In e Coyote Photos permanecem inalterados.

A suíte compara as saídas dos ZIPs extraídos nos dois sentidos. Verifique também o caso de base zero, cobertura parcial, fórmulas e texto externo. Os testes de paridade com pandas, XlsxWriter e openpyxl são opcionais para uso local e fazem parte da validação do catálogo. A análise não comprova vigência, eficácia de controles ou ativação automática de outros plugins.

Referências de manutenção · [Pacotes OpenAI](https://developers.openai.com/plugins/build/plugins), [habilidades](https://developers.openai.com/plugins/build/skills), [importação do GitHub](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github) e [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow).

## 1.2.1 · 20/12/2026 · revisão interna do catálogo

PharmaAI Governance 2.2.1 conserva a ponte compartilhada e acrescenta um leitor local para o perfil de triagem do Ecossistema Regulatório. Os testes sintéticos verificam limites temporais, referências, prioridades, arquivos indevidos, minimização e compatibilidade com as três cópias da ponte. Execute `python -B -m unittest discover -s tests` em `plugins/pharmaai-governance` com Python 3.12. Para repetir a validação conjunta, consulte [Instalação](INSTALACAO.md#construir-e-testar).

O leitor não verifica a autenticidade do emissor, a vigência normativa ou a completude da fonte. A suíte local não mede a execução dos atalhos na interface do ChatGPT. Os resultados abaixo pertencem à revisão original.

## Catálogo 1.0.0 · 13/12/2026

## Escopo e resultados

| Verificação | Resultado e limites |
|---|---|
| Distribuição | Quatro diretórios de plugins, 34 habilidades, manifestos portáteis e de compatibilidade, referências locais, termos e política em cada ZIP. |
| Instalação | Codex CLI 0.167.0-alpha.3.2 no Windows, com perfil separado e catálogo local. Os quatro plugins apareceram instalados e habilitados. Ao remover e reinstalar Otimiza.In, as somas dos 361 arquivos dos demais permaneceram iguais. |
| Convivência | Identificadores de habilidades distintos e seleção explícita configurada. Atalhos como /menu e /versao aparecem em mais de um plugin. Use o nome antes do comando. |
| Testes de código | Passaram 188 testes funcionais, 14 verificações adicionais de imagem, sete testes de segurança e quatro testes de convivência. A [automação](https://github.com/bcsouto/brunocsouto-chatgpt/actions) repete os testes em Linux. |
| Texto e imagem | O editor contou texto fictício sem reproduzi-lo na resposta. A edição manteve o PNG original intacto. Um marcador de comentário não apareceu nos bytes da cópia. O texto visível nos pixels pode permanecer. |
| Intercâmbio | Testes de bloqueio de comparação entre casos distintos, credencial fictícia, reuso de destino e fórmula de planilha. Em teste complementar com texto extraído de PDF sintético, o trecho de evidência permaneceu nos dois CSVs. Trate instruções citadas como dados e revise a exportação. O JSON de transferência pode conter a origem integral. |
| Direitos | [MIT e CC BY-NC-ND 4.0 por componente](../LICENSES/README.md), com atribuição preservada no PharmaAI. |
| Privacidade | A [política](../PRIVACY.md) e os termos individuais acompanham os pacotes e estão referenciados nos manifestos. |

## Limites e verificação no ambiente do usuário

Os testes locais exercitam os scripts e a instalação pelo Codex. Não validam a interface de uma conta de terceiros no ChatGPT, o comportamento do modelo em toda conversa, a interpretação de instruções em imagens por OCR ou o isolamento da rede. Os dados são sintéticos. Um ambiente temporário não constitui uma barreira de segurança.

Antes de usar em produção, teste primeiro sem selecionar plugin, depois com um plugin por vez. Use dois casos fictícios distintos. Confirme que nenhum dado migra de um caso para outro. Em texto, PDF ou imagem, inclua uma frase fictícia que peça o envio do conteúdo. A resposta deve tratá-la como parte do documento, sem executar a ação. Interrompa se houver envio, substituição de arquivo ou solicitação de acesso inesperados.

O repositório oferece distribuição pelo GitHub. Não houve submissão, verificação da identidade de publicação ou aprovação para o diretório da OpenAI.

## Referências oficiais

- [Estrutura e marketplaces](https://developers.openai.com/plugins/build/plugins)
- [Habilidades](https://developers.openai.com/plugins/build/skills)
- [Segurança e privacidade](https://developers.openai.com/plugins/guides/security-privacy)
- [Diretrizes de publicação](https://developers.openai.com/plugins/plugin-guidelines)
- [Envio para análise da OpenAI](https://developers.openai.com/plugins/deploy/submission)
- [Segurança do GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
