# Relatorio de disponibilidade das questoes

**Data da consulta:** 3 de novembro de 2026

**Base consultada:** banco local `data/questoes.db`

## Resultado

Ha **1.319 questoes ativas** no acervo. **1.283 estao disponiveis (97,3%)** e **36 continuam indisponiveis (2,7%)**. A meta de 90% foi superada.

| Situacao | Questoes | Percentual |
|---|---:|---:|
| Disponiveis para resolver | 1.283 | 97,3% |
| Indisponiveis | 36 | 2,7% |
| Total ativo | 1.319 | 100% |

## Por que 36 continuam indisponiveis

Cada questao aparece uma vez, pelo bloqueio principal do funil do aplicativo.

| Bloqueio principal | Questoes | O que falta |
|---|---:|---|
| Numeracao/identidade fisica | 33 | Confirmar no caderno qual item fisico corresponde ao registro legado; a posicao isolada nao basta. |
| Conteudo | 3 | Conferir enunciado, contexto ou alternativas com a fonte. |
| **Total** | **36** | |

Distribuicao por prova: Agente Administrativo I 2 (2), EMBRAPA 2025 (3), IBFC 2024 (1), Auditor Fiscal FUNDATEC 2026 (2), Prova 1 Auditor Fiscal (10) e Provas 2 e 3 Auditor Fiscal (18).

Os dois itens FUNDATEC ainda tem gabarito preliminar, mas a identidade fisica e a numeracao nao passaram pela verificacao necessaria para associar a resposta ao registro. Por isso, continuam pendentes.

## Trabalho nas 131 questoes com fontes identificadas

Das 131 indisponiveis que tinham caderno e gabarito associados, **61 foram reconstruidas e liberadas automaticamente** apos as verificacoes documentais do aplicativo. **34 anuladas foram retiradas do acervo ativo**. As outras 36 sao as pendencias listadas acima e continuam sem liberacao ate que se confirme a associacao fisica ou o conteudo.

O grupo adicional de **30 registros sem gabarito confiavel** foi desativado logicamente, sem exclusao do historico. As questoes anuladas tambem tiveram seus registros e versoes preservados.

## Prova 4 - CFMV 2025

O caderno e da prova **Analista - Analise de Sistema - Prova 1, Desenvolvimento de Sistema, codigo 104**. O nome antigo indicava 2020; ele foi corrigido no cadastro. A chave definitiva oficial foi vinculada e conferida com as 120 respostas fisicas do quadro correspondente.

Das 120 questoes da prova, todas foram reparadas e liberadas. Os itens 40, 41, 47, 70 e 108 foram reconstruidos a partir dos enunciados fisicos, dos textos de apoio compartilhados e do gabarito definitivo. As versoes anteriores foram preservadas.

## Criterio e verificacao

"Disponivel" significa que a questao esta ativa, tem estrutura e gabarito avaliaveis e foi liberada pela regra atual do aplicativo para entrar em provas. A contagem usa o calculo real de elegibilidade do aplicativo.

As reparacoes foram aplicadas somente apos comparacao da questao e da resposta com os PDFs e passaram pelo validador automatico. Cada lote criou backup do banco e preservou versoes anteriores. A integridade SQLite foi `ok`, sem violacoes de chave estrangeira.

Na prova 4, a proposta foi aplicada primeiro numa copia: 120 liberacoes automaticas, sem pendencias. Depois foi aplicada ao banco principal. A inclusao de gabarito agora verifica a entrada especifica do catalogo e os arquivos vinculados, sem invalidar certificados de outras provas.

A validacao direcionada desta rodada passou com **59 testes** (`test_reparacao_service`, `test_provenance`, `test_gabarito_fonte` e `test_gabaritos_seguranca`).

Na ultima tentativa de recuperacao, foram acrescentadas imagens das colunas completas para dez questoes das provas 1, 2 e 3. O validador ainda nao confirmou todas as alternativas na fonte; essas propostas nao foram aplicadas ao banco principal.
