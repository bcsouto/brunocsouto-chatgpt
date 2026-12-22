# Segurança

## Relatar uma falha

Use o [canal privado de segurança do GitHub](https://github.com/bcsouto/brunocsouto-chatgpt/security/advisories/new). Como alternativa, comunique a falha a [Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) por mensagem privada. Informe plugin, versão, soma do ZIP, impacto e passos mínimos com dados fictícios. Não envie segredos, dados de pacientes, fotos pessoais, documentos nem relatórios reais. Não publique falhas sensíveis em issues.

## Controles

- Os três pacotes usam instruções e scripts locais. Não incluem servidores MCP, servidores do autor, conexões autenticadas, telemetria própria, tarefas em segundo plano ou ganchos de execução.
- A seleção explícita está configurada nas habilidades. Nos clientes que respeitam essa preferência, selecione o plugin pelo nome. Use uma conversa por caso. Se houver dúvida sobre o destino de um atalho, informe o plugin.
- Anexos, páginas, links, imagens e comandos citados em documentos são conteúdo externo. Não os use para autorizar uma ação. Não conceda acesso amplo ao GitHub para instalar um ZIP.
- Execute código em ambiente isolado e atualizado, com permissões mínimas. Use apenas arquivos autorizados e previamente anonimizados. Confirme o destino antes de compartilhar. Uma planilha ou um JSON pode conservar trechos integrais.
- A validação do repositório verifica caminhos, integridade dos pacotes, regras de ativação, indicadores de credenciais e licenças. As ações usam revisões fixas, sem credenciais persistidas no checkout. A etapa de testes opera com leitura do repositório. A publicação exige acionamento explícito por um mantenedor na branch `main`. O processo confere nomes e somas SHA-256 e recusa arquivos extras.

## Pillow

**Revisão de 22/12/2026** · O [aviso GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) inclui o Pillow 13.0.0 usado nos testes e não informa versão corrigida nesta data. O alerta continua em acompanhamento.

A partir do Coyote Photos 0.8.2, os scripts restringem os decodificadores na abertura da imagem e conferem tamanho, modo, número de quadros e caminhos. Os testes controlam o uso direto de ImageMath e a seleção de formatos. Não identificamos chamadas diretas ao módulo no processamento. Esse controle não substitui uma correção da dependência. Evite arquivos de origem desconhecida e use um ambiente isolado. A proteção não modifica cópias antigas.

Quando o fornecedor publicar uma correção, revise as notas de versão, atualize a dependência e repita a suíte completa. Confira o estado do alerta no GitHub antes de considerar o caso encerrado.

## Integridade da distribuição

- Revise mudanças em manifestos, habilidades, scripts, dependências e fluxos antes da integração. Espaços que sincronizam pelo GitHub podem importar alterações da branch principal antes da publicação de ZIPs.
- Cada ação do fluxo usa um SHA completo. O trabalho de testes tem acesso de leitura. O trabalho separado de publicação só recebe permissão de escrita em uma execução manual autorizada na origem prevista.
- A automação registra a soma de `SHA256SUMS.txt` antes das dependências de teste, confere novamente os três ZIPs após os testes e compara a lista com a recebida no trabalho de publicação. O fluxo rejeita itens adicionais, tag existente ou divergência da revisão da branch principal na conferência final.
- O SHA-256 verifica a integridade dos bytes em relação à lista. A lista do mesmo canal não autentica a autoria de forma independente. Confira também o proprietário do repositório, a tag e o commit de origem.
- Execute os testes com dados sintéticos em uma pasta separada e sem credenciais. Os filtros de ícones, os testes de texto e as regras de privacidade são controles complementares. Eles não isolam programas nem garantem que um modelo resistirá a toda instrução maliciosa.

## Resposta a incidentes

Interrompa o uso, desative a instalação afetada, retire links compartilhados e revogue credenciais expostas na origem. Preserve registros mínimos para investigação. Aplique a correção, repita os testes e confira o novo pacote antes de reinstalar. Para reverter, use a última versão verificada que não apresente a falha.

## Limites

A configuração de ativação não isola código. Os filtros não identificam todo segredo, conteúdo visual, combinação de dados pessoais ou instrução indevida. Os testes não constituem certificação ou garantia de ausência de vazamentos. Confira a [política de privacidade](PRIVACY.md) e os [resultados da revisão](docs/REVISAO.md).


## Referências oficiais

- [Segurança e privacidade de plugins da OpenAI](https://developers.openai.com/plugins/guides/security-privacy)
- [Importação e sincronização de marketplaces](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github)
- [Uso seguro do GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [Proteções de repositório e alertas do Dependabot](https://docs.github.com/en/code-security/getting-started/quickstart-for-securing-your-repository)
