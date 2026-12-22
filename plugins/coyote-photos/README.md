# Coyote Photos 0.8.2

Corrija a iluminação por região, proteja rostos e compare versões da foto antes de exportar uma cópia.

**8 habilidades** · [Instalação e atualização](DISTRIBUICAO.md) · [Histórico](CHANGELOG.md)

## Como começar

Envie uma cópia autorizada da foto. Indique o que deseja melhorar e quais áreas devem permanecer intactas. Selecione **Coyote Photos** e use `/menu` para consultar os atalhos ou `/versao` para conferir a versão. Você também pode escrever o pedido em linguagem natural.

> /contraluz Clareie o assunto sem alterar o fundo nem clarear o cabelo. Mostre o antes e o depois.

## Funcionalidades

Use os [15 atalhos de edição e análise](skills/corrigir-fotos-fieis/references/comandos.md) conforme o objetivo. O [fluxo principal](skills/corrigir-fotos-fieis/SKILL.md) orienta a escolha das regiões e a comparação com o original.

| Objetivo | Atalhos | O que conferir |
|---|---|---|
| Examinar a imagem ou o relatório | `/diagnostico`, `/debug` | Defeito dominante, regiões afetadas e ajustes efetivos. |
| Escolher a intensidade | `/auto`, `/natural`, `/avancado`, `/maximo` | Ganho de definição sem halos, ruído excessivo ou perda de textura. |
| Corrigir a iluminação | `/contraluz`, `/noturna` | Assunto, fundo, reflexos e [áreas excluídas](skills/corrigir-fotos-fieis/references/contraluz.md). |
| Proteger pessoas | `/fiel`, `/retrato`, `/grupo` | Feições, tom da pele e limites de cada rosto. |
| Restaurar danos | `/hibrido`, `/reconstruir` | Autorização, área de intervenção e detalhes inferidos. |
| Selecionar e ampliar | `/comparar`, `/ampliar` | [Comparação das versões](skills/corrigir-fotos-fieis/references/selecao.md), dimensões e finalidade da cópia. |

## Resultados e limites

Confira a imagem em PNG, a comparação e o relatório de ajustes. Revise rostos, cabelo, textura da pele e fundo na escala original. Entre os seis níveis de proteção, F0 preserva os pixels das regiões marcadas na imagem decodificada. O modo geral usa F2+ convencional. A edição facial com IA exige autorização expressa. A edição convencional usa Python e Pillow para JPEG, PNG e WebP estáticos compatíveis. A restauração generativa depende de editor disponível e autorização. A reconstrução pode introduzir detalhes que não estavam visíveis no original.

## Estrutura e validação

Os scripts locais preservam o original e não identificam pessoas. A seleção automática exige revisão visual.

- [Perfis e modalidades](skills/corrigir-fotos-fieis/references/modos.md)
- [Parâmetros do processador](skills/corrigir-fotos-fieis/references/processador.md)
- [Proteção e limites](skills/corrigir-fotos-fieis/references/protecao-facial.md)
- [Fluxo híbrido](skills/corrigir-fotos-fieis/references/restauracao-generativa.md)
- [Testes e critérios](skills/corrigir-fotos-fieis/references/validacao.md)
- [Fontes](skills/corrigir-fotos-fieis/references/fontes.md)

Os testes do código usam dados sintéticos. A revisão visual e o teste do editor no ambiente de destino são etapas separadas. Não inclua fotos de clientes, relatórios de sessão ou dados pessoais no pacote.

Execute `python -B scripts/test_detalhes.py` e `python -B -m unittest discover -s tests` em `skills/corrigir-fotos-fieis` com Pillow disponível.

## Privacidade e uso seguro

Use arquivos locais regulares, sem atalhos ou links simbólicos. A edição convencional aceita até 50 MiB e 32 megapixels por entrada. Consulte os [limites das outras rotas](skills/corrigir-fotos-fieis/references/processador.md) e o [aviso de segurança sobre o Pillow](https://github.com/bcsouto/brunocsouto-chatgpt/blob/main/SECURITY.md#pillow). Para fluxos híbridos, gere a base e o relatório na mesma versão do processador.

Use dados fictícios ou previamente anonimizados. Trabalhe somente com fotos autorizadas. Remova EXIF, GPS e comentários nas cópias de distribuição. Antes de usar um editor externo, confirme a finalidade e o destino da imagem. Não identifique pessoas, infira atributos sensíveis nem crie um banco biométrico.

[Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) · [Licenças](LICENSE) · [Privacidade](PRIVACY.md) · [Distribuição](DISTRIBUICAO.md)
