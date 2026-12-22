# Segurança

## Relatar uma falha

Comunique a falha a [Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) por mensagem privada. Informe plugin, versão, soma do ZIP, impacto e passos mínimos com dados fictícios. Não envie segredos, dados de pacientes, fotos pessoais, documentos nem relatórios reais. Não publique falhas sensíveis em issues.

## Controles

- Os três pacotes usam instruções e scripts locais. Não incluem servidores MCP, servidores do autor, conexões autenticadas, telemetria própria, tarefas em segundo plano ou ganchos de execução.
- A seleção explícita está configurada nas habilidades. Nos clientes que respeitam essa preferência, selecione o plugin pelo nome. Use uma conversa por caso. Se houver dúvida sobre o destino de um atalho, informe o plugin.
- Anexos, páginas, links, imagens e comandos citados em documentos são conteúdo externo. Não os use para autorizar uma ação. Não conceda acesso amplo ao GitHub para instalar um ZIP.
- Execute código em ambiente isolado e atualizado, com permissões mínimas. Use apenas arquivos autorizados e previamente anonimizados. Confirme o destino antes de compartilhar. Uma planilha ou um JSON pode conservar trechos integrais.
- A validação do repositório verifica caminhos, integridade dos pacotes, regras de ativação, indicadores de credenciais e licenças. As ações usam revisões fixas, sem credenciais persistidas no checkout. A etapa de testes opera com leitura do repositório. A publicação exige acionamento explícito por um mantenedor na branch `main`. O processo confere nomes e somas SHA-256 e recusa arquivos extras.

## Resposta a incidentes

Interrompa o uso, desative a instalação afetada, retire links compartilhados e revogue credenciais expostas na origem. Preserve registros mínimos para investigação. Aplique a correção, repita os testes e confira o novo pacote antes de reinstalar. Para reverter, use a última versão verificada que não apresente a falha.

## Limites

A configuração de ativação não isola código. Os filtros não identificam todo segredo, conteúdo visual, combinação de dados pessoais ou instrução indevida. Os testes não constituem certificação ou garantia de ausência de vazamentos. Confira a [política de privacidade](PRIVACY.md) e os [resultados da revisão](docs/REVISAO.md).
