# Revisão técnica do catálogo

## 1.2.1 · 20/12/2026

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
