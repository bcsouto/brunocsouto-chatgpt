# Privacidade dos plugins do catálogo

**Catálogo público 1.5.0 · 22/12/2026 · Bruno Corrêa Souto**

Os pacotes reúnem instruções e scripts para a tarefa escolhida. Não incluem serviço do autor, telemetria própria, autenticação, cópia automática para o GitHub ou base compartilhada entre usuários. O autor não recebe automaticamente as conversas nem os arquivos.

| Plugin | Entrada mínima e finalidade | O que verificar na saída |
| --- | --- | --- |
| Coyote Photos | Cópia autorizada da imagem necessária à edição | Rostos, placas, localização, reflexos e metadados podem identificar alguém. |
| PharmaAI Governance | Trechos anonimizados de políticas e evidências | Revise nomes, segredos comerciais e trechos integrais no JSON, no painel e nas planilhas. |
| AnvisaLegis \| Auditoria | Ato público ou recorte normativo sem dados pessoais | O JSON de transferência pode incluir a fonte integral. Revise também matrizes, planilhas e painéis. |

## Antes da entrada

Não forneça documentos de identidade, CPF, dados de cartão, senhas, chaves, códigos de autenticação ou informações identificáveis de saúde. Use exemplos sintéticos ou material anonimizado previamente. Evite dados de menores, material de terceiros sem autorização e anexos desnecessários.

## Destinos, prazos e controle

- **Autor** · Não há canal de coleta embutido ou armazenamento no servidor do autor. O prazo de retenção pelo autor por esse mecanismo é zero.
- **ChatGPT ou Codex** · A plataforma processa o que for enviado. O prazo varia conforme produto, tipo de conversa, configurações e política do espaço. Consulte os [controles de dados](https://help.openai.com/en/articles/7730893-data-controls-faq) e a [retenção de conversas e arquivos](https://help.openai.com/en/articles/8983778-chat-and-file-retention-policies-in-chatgpt). Exclua conversas, arquivos e cópias separadamente nos respectivos controles.
- **Arquivos gerados** · Ficam no ambiente de execução ou no destino escolhido até a limpeza desse ambiente ou exclusão por quem o controla. Ao concluir, apague cópias temporárias, exportações e links compartilhados que não sejam mais necessários. Desinstalar o plugin não apaga esses itens.
- **Serviços externos** · Uma consulta, imagem ou link pode revelar termos ao destinatário. Use somente com finalidade definida, autorização específica e dados mínimos. Consulte a política e o prazo do serviço antes de prosseguir. Sem autorização, limite-se à análise do material fornecido.
- **Repositório** · Não anexe casos, fotos, evidências ou dados de clientes a commits, testes, relatórios de erro ou discussões. O GitHub publica o código, o histórico, os pacotes de versão e os registros de execução conforme as configurações da plataforma. Comentários em áreas públicas também ficam visíveis. Os arquivos de versões públicas podem ser copiados por terceiros. Consulte a [política do GitHub](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement).

Para dúvidas, contate [Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) sem enviar dados privados. Consulte a [versão vigente](https://github.com/bcsouto/brunocsouto-chatgpt/blob/main/PRIVACY.md).
