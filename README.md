# Banco de Questões

Aplicação desktop local para transformar provas de concursos em um banco de estudos pesquisável, reutilizável e orientado à prática.

O projeto importa provas em PDF/DOCX, interpreta questões e gabaritos, permite revisão humana, cria simulados e registra desempenho e revisão espaçada em SQLite.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-PySide6-41CD52?logo=qt&logoColor=white)
![Banco](https://img.shields.io/badge/Banco-SQLite-003B57?logo=sqlite&logoColor=white)
![Testes](https://img.shields.io/badge/Testes-66%20aprovados-2ea44f)

## O problema que o projeto resolve

Quem estuda por provas anteriores normalmente precisa copiar questões, separar alternativas, procurar gabaritos, classificar assuntos e acompanhar erros manualmente. O Banco de Questões concentra esse trabalho em um fluxo local:

```text
PDF/DOCX → extração → parser → conferência → banco → prova → desempenho → revisão
```

O objetivo não é fingir que todo PDF possui o mesmo formato. O objetivo é automatizar o máximo possível, indicar incertezas e manter a conferência humana onde o documento exigir.

## Funcionalidades atuais

- Importação de questões em PDF e DOCX.
- Extração de texto com tratamento de cabeçalhos, rodapés, marcas d’água, colunas e texto rotacionado.
- Reconhecimento de questões de múltipla escolha e certo/errado.
- Extração de gabaritos textuais, tabelados e, quando disponível, OCR.
- OCR CPU com RapidOCR, detecção de grades/células por OpenCV e templates específicos para layouts dos samples.
- Validação de vínculo por número, cargo/prova e quantidade, com pendências separadas para revisão manual.
- Número oficial só é preenchido quando aparece explicitamente na fonte; a ordem visual é um localizador separado e nunca desloca vínculos de gabarito.
- Catálogo versionado de associações e diagnóstico não destrutivo de cobertura por arquivo.
- Aplicação de gabarito e classificação por intervalos.
- Edição e exclusão lógica de questões.
- Revisão guiada das pendências da lista, com original e conteúdo salvo lado a lado, instruções por motivo e navegação entre questões.
- Correção manual de um campo por vez e releitura textual opcional de um recorte do PDF, com nova versão pendente de conferência.
- Busca por enunciado, disciplina, categoria, banca e tipo.
- Geração de provas aleatórias em uma tela própria, com filtros e limite de tempo.
- Lista separada de provas importadas, com indicação de gabarito pronto e acesso direto para resolvê-las na ordem original.
- Fontes PDF identificadas por SHA-256, versões imutáveis de questões e registro separado de evidências e revisões de conteúdo/gabarito.
- Novos recortes em WebP sem perdas, mantendo os pixels do original e a compatibilidade com recursos PNG existentes.
- O funil apresenta etapa principal e todos os motivos, mantém conteúdo e gabarito como decisões independentes e exige evidência por parte antes de aprovar.
- Novas provas usam versões liberadas pela política: revisão humana documentada ou verificação automática rastreável contra o PDF, com fonte íntegra, identidade, número, conteúdo, contexto, alternativas e gabarito conferidos. Preliminar, conflitante ou desconhecido não libera. A verificação automática fica identificada e não cria decisões humanas.
- Execução com timer, alternativas responsivas e proteção contra finalização duplicada.
- Histórico de provas concluídas, estatísticas e revisão espaçada.
- Banco local, sem necessidade de servidor.

## Documentação do projeto

- [Caderno técnico](docs/CADERNO_TECNICO.md): evolução, conceito, arquitetura, banco de dados e decisões de código.
- [Cérebro operacional](docs/PROJECT_BRAIN.md): contratos, checklist de regressão, riscos e matriz de validação.
- [Plano do funil de análises](docs/PLANO_ACAO_FUNIL_ANALISES_LUNA.md) e [relatório da execução](docs/RELATORIO_FUNIL_ANALISES_LUNA.md): decisões, validações, estado do acervo e pendências humanas.
- [Reparação automática do acervo](docs/RELATORIO_REPARACAO_AUTOMATICA_2026-10-27.md): resultado atualizado por prova, limites da verificação e backups.
- [Relatório de reimportação](docs/RELATORIO_REIMPORTACAO_SAMPLES.md): resultado por sample, bancas, disciplinas, gabaritos e pendências.
- [Acervo após a reimportação completa](docs/RELATORIO_REIMPORTACAO_ATIVAS_2026-11-04.md): quantidade pronta para resolver e pendências atuais.
- [Disponibilidade em 3 de novembro](docs/RELATORIO_DISPONIBILIDADE_QUESTOES_2026-11-03.md): registro anterior à importação manual e à reimportação completa.
- [Screenshots das telas](docs/screenshots/): referência visual da interface.

O caderno explica por que as decisões foram tomadas. O cérebro operacional deve ser consultado antes de modificar uma regra existente.

## Fluxo recomendado

1. Abra **Importar** e selecione o PDF/DOCX das questões.
2. Confira a prévia, especialmente os itens com confiança média ou baixa.
3. Se houver gabarito, selecione o PDF correspondente ou cole a sequência de respostas.
4. Classifique blocos por disciplina e categoria quando o PDF não trouxer esses metadados.
5. Salve o lote como pendente. A liberação pode ocorrer pela verificação automática documentada contra a fonte ou pela ação **Conferir com originais**, com decisões separadas sobre conteúdo e gabarito.
6. A composição completa fica disponível quando todas as questões estão liberadas. Em uma prova parcial, **Resolver N verificadas** cria um treino identificado com apenas os itens elegíveis, preservando a ordem e as versões.
7. Em **Gerar Prova**, monte simulados com questões aleatórias e filtros do banco.
8. Em **Provas importadas**, escolha uma prova pronta para resolver a composição original.
9. Resolva a prova e confira resultado, estatísticas e revisão.

Para revisar pendências já salvas, abra **Questões**, ajuste a busca/filtro e clique em
**Revisar pendências da lista**. Selecione o motivo, compare o recorte com o conteúdo
salvo e registre as decisões em **Conteúdo e decisões**. **Corrigir somente este campo**
permite reler o recorte e salvar uma correção sem importar toda a prova novamente.
A página inteira continua acessível na aba **Página completa**.

Se o gabarito puder ser colado manualmente:

```text
A D B C E A B D C E ...
```

> PDFs de bancas diferentes podem misturar colunas, instruções, textos-base, tabelas e imagens. Sempre confira a prévia antes de salvar. A banca e a disciplina só serão preenchidas automaticamente quando houver evidência reconhecível no documento.

## Telas

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### Banco de questões

![Questões](docs/screenshots/questoes.png)

### Importação e classificação em lote

![Importação](docs/screenshots/importar.png)

### Geração de provas

![Gerar prova](docs/screenshots/gerar-prova.png)

### Modo prova

![Modo prova](docs/screenshots/modo-prova.png)

### Estatísticas

![Estatísticas](docs/screenshots/estatisticas.png)

### Revisão espaçada

![Revisão](docs/screenshots/revisao.png)

## Arquitetura resumida

```text
main.py
  └── ui/                 PySide6, páginas, navegação e QSS
        └── models/       regras de prova, persistência e revisão
              └── db/     Peewee, modelos e SQLite

importador/extrator.py    PDF/DOCX/OCR → texto
importador/parser.py      texto → questões estruturadas
importador/templates.py   templates de layout dos gabaritos
importador/validacao.py   número, cargo, quantidade e pendências
importador/lote.py        tokens/blocos → gabarito/classificação
```

As dependências seguem uma direção simples: a UI chama serviços e repositórios; o parser não conhece widgets; o banco não conhece a UI.

## Estrutura do repositório

```text
.
├── main.py                       # Entrada da aplicação
├── requirements.txt              # Dependências Python
├── data/                         # Banco e logs locais, ignorados pelo Git
├── docs/
│   ├── CADERNO_TECNICO.md        # História, arquitetura e decisões
│   ├── PROJECT_BRAIN.md          # Contratos e prevenção de regressões
│   └── screenshots/              # Referências visuais
├── scripts/
│   └── reimportar_samples.py     # Reimportação local explicitamente manual
├── src/
│   ├── db/                       # Peewee, modelos e inicialização SQLite
│   ├── importador/               # Extração, OCR, parser e operações em lote
│   ├── models/                   # Repositórios e serviços de domínio
│   └── ui/                       # Janela, páginas e estilos
└── tests/                        # Testes de parser, banco, lote e UI
```

## Instalação

Requisito: Python 3.12 ou superior.

### Windows

```powershell
git clone https://github.com/feliperjj/Banco-Questoes.git
cd Banco-Questoes
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

### Linux ou macOS

```bash
git clone https://github.com/feliperjj/Banco-Questoes.git
cd Banco-Questoes
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

O OCR utiliza dependências Python do projeto. PDFs escaneados podem exigir mais tempo de processamento e revisão manual.

O relatório histórico dos samples registrava 551/979 (56,28%) vínculos. Após
catalogar correspondências explícitas adicionais e fortalecer texto/tabelas, o
diagnóstico não destrutivo com os 23 PDFs reais encontrou 820/979 (83,76%):
ganho de 269 questões e 27,48 pontos percentuais. Uma reimportação completa
posterior reproduziu os mesmos 820 vínculos no banco local, confirmando que a
cobertura não estava limitada ao relatório diagnóstico.

### Meta prioritária

A meta inicial de pelo menos 80% foi atingida com 820/979 (83,76%). O próximo
trabalho deve reduzir duplicidades de numeração e catalogar os cadernos ainda
sem correspondência. “Associação confirmada” significa que caderno, cargo e
tipo foram identificados explicitamente; alguns arquivos-fonte são gabaritos
preliminares e continuam sujeitos ao resultado definitivo após recursos.

## Dados locais

O banco é criado automaticamente em `data/questoes.db`. Questões, alternativas, provas, tentativas, respostas, revisões e logs ficam no computador local. O diretório `data/` não deve ser commitado.

Operações de limpeza ou reimportação são destrutivas para os dados locais e só devem ser executadas quando solicitadas. Para testes, prefira `init_db(caminho_temporario)`.

## Desenvolvimento e validação

Executar a suíte:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Gerar o diagnóstico dos samples sem abrir ou alterar o banco:

```powershell
.venv\Scripts\python.exe scripts\diagnosticar_samples.py
# Rodada opcional mais lenta para completar apenas números faltantes:
.venv\Scripts\python.exe scripts\diagnosticar_samples.py --ocr
```

Os relatórios são gravados em `reports/diagnostico_samples.json` e
`reports/diagnostico_samples.md`. O percentual só é conclusivo quando os PDFs
correspondentes estão presentes em `samples/`.

Verificar compilação:

```powershell
.venv\Scripts\python.exe -m compileall -q src tests
```

Smoke test da UI em ambiente sem monitor:

```powershell
$env:QT_QPA_PLATFORM='offscreen'
.venv\Scripts\python.exe -c "from PySide6.QtWidgets import QApplication; from src.ui.main_window import MainWindow; app=QApplication([]); w=MainWindow(); assert w.minimumWidth() >= 960; print('UI smoke OK')"
```

Antes de alterar comportamento existente, consulte o [cérebro operacional](docs/PROJECT_BRAIN.md). Para entender a lógica e a evolução, consulte o [caderno técnico](docs/CADERNO_TECNICO.md).

## Estado atual e limitações conhecidas

- A extração de banca depende de evidência no texto do arquivo; nomes de arquivos ainda não são uma fonte universal de metadados.
- PDFs com layouts muito diferentes podem exigir uma nova heurística e um caso de teste específico.
- Tentativas interrompidas podem ser retomadas pelo botão **Retomar prova**, com respostas, questão atual e tempo ativo salvos. O tempo com o aplicativo fechado não é contabilizado.
- A revisão humana continua necessária quando o PDF não contém texto confiável ou quando o gabarito é ambíguo.
- Questões antigas recebem snapshots com origem e revisão desconhecidas; elas não são liberadas automaticamente após a migração. O script `scripts/diagnosticar_confiabilidade.py` produz inventário somente leitura e mantém explícita a diferença entre ID, posição e número oficial.

## Licença

Este projeto ainda não possui uma licença pública definida. Consulte o autor antes de redistribuir o código, os PDFs ou as imagens de provas.

## Melhorias de edição e retomada

O editor permite cadastrar e editar alternativas A–E, manter questões sem gabarito
ou anuladas e alterar os campos exibidos sem apagar cargo, órgão ou comentário.
O gerador conta apenas as questões elegíveis para seleção.

O progresso é gravado localmente a cada resposta, mudança de questão e segundo
ativo. A retomada reutiliza a tentativa aberta; os rascunhos não entram nas
estatísticas e são removidos ao finalizar. Uma queda abrupta pode perder a fração
de segundo desde a última gravação. A tabela de progresso é criada automaticamente
sem apagar as tabelas existentes.

As dependências diretas estão fixadas em `requirements.txt`. Para reproduzir também
as versões transitivas do ambiente Windows validado, use:

```powershell
python -m pip install -r requirements-lock.txt
```

O lock registra o ambiente local; a compatibilidade Linux continua sendo verificada
pelo CI. O projeto usa `opencv-python`, também requerido pelo RapidOCR, evitando
instalar simultaneamente duas distribuições que fornecem o módulo `cv2`.

## Reimportação verificada — setembro de 2026

A reimportação dos 23 PDFs atingiu **909/984 vínculos (92,38%)**, superando o
baseline reproduzido de 820/979 (83,76%) em 89 vínculos e 8,62 pontos percentuais.
A contagem foi confirmada no SQLite, com zero divergências por ID e gabarito.
Também foram corrigidas 56 respostas do MPO associadas ao bloco errado.

A métrica mede cobertura das questões extraídas; ainda existem cadernos com
extração parcial e 75 questões sem gabarito. Veja as evidências, limitações,
backup e comparação por arquivo no [relatório de match](docs/RELATORIO_MATCH_90.md).

## Interface reformulada

A importação agora segue três etapas: **Arquivo → Gabarito → Revisão**.
Na revisão, filtre questões sem gabarito, corrija o texto e classifique intervalos
pelo número oficial. As edições permanecem no rascunho ao mudar de questão ou aba.
Os botões de salvar ficam fora da área de rolagem; salvar uma questão e depois
o restante do mesmo lote não duplica os itens já salvos. Reimportar PDFs com o
mesmo conteúdo reutiliza a prova existente; para conteúdo corrigido, a revisão
permite criar explicitamente uma nova versão, preservando versões usadas em tentativas.

O acervo e a importação usam o mesmo editor, com abas de conteúdo e classificação.
O acervo oferece busca e filtros por situação do gabarito. Falhas e cancelamentos
seguros de leitura ou gravação preservam a revisão atual. Rascunhos de importação
são salvos localmente com hashes das fontes, permitem fechar e retomar a etapa e
recusam a retomada quando um arquivo mudou ou desapareceu.

Após ler o gabarito, selecione nas listas o cargo, código e versão reconhecidos
quando houver várias opções. A escolha divergente do caderno bloqueia o vínculo.
Em PDFs mistos, use **Conferir leitura por página** para corrigir o leitor de cada
página. Um documento sem questões reconhecidas mantém esse diagnóstico e pode
ser retomado pelo rascunho. Após salvar, **Abrir prova e pendências** abre a
conferência e oferece a prova original ou o treino parcial identificado; o botão
**Gerar simulado aleatório** leva ao gerador com seus filtros e quantidades.

A base continua em PySide6, sem nova dependência visual. Os testes de regressão
estão em `tests/test_ui_reforma.py`. Para gerar capturas com banco temporário:

```powershell
python -m scripts.verificar_ui_reforma --output outputs/ui
$env:QT_SCALE_FACTOR='1.25'
python -m scripts.verificar_ui_reforma --output outputs/ui-125
```


### Importação híbrida por formato

O importador combina perfis especializados, segmentação geral e revisão de conflitos. Consulte [formatos, limites e diagnóstico](docs/IMPORTACAO_HIBRIDA.md). O comando `python scripts/diagnosticar_formato.py caderno.pdf --saida diagnostico.json` permite inspecionar a extração sem gravar no banco.

A integração de dois funis documentais ainda está em validação; perfis reconhecidos não garantem que o conteúdo esteja elegível. Consulte o [relatório de execução e pendências](docs/RELATORIO_DOIS_FUNIS_ESPECIALIZADOS_LUNA.md).

Para comparar uma nova extração dos PDFs locais com o acervo sem aplicar alterações, execute `python scripts/reimportar_samples.py`. A proposta não atualiza o banco; diferenças e correspondências por ordem continuam pendentes de conferência.
# Caso real validado: EPAGRI/S201

Os dois PDFs enviados pelo usuário foram importados e resolvidos pela interface
em banco isolado: 50 questões, 50 respostas associadas, 46 elegíveis e quatro
anulações preservadas (16, 18, 19 e 36). Treino parcial com retomada e simulado
aleatório concluíram com 46/46 acertos. A consulta mantém a composição de 50
itens e informa explicitamente o treino parcial.

O relatório `docs/RELATORIO_DOIS_FUNIS_ESPECIALIZADOS_LUNA.md` distingue esse
resultado do aceite irrestrito do catálogo e da generalização, que não foram comprovados.
Os PDFs têm conteúdo equivalente a um par conhecido; não são uma avaliação
independente de generalização. O banco de uso real não foi reimportado.

## Fechamento real dos dois funis — 28/10

Três famílias passaram pela interface em bancos isolados: EPAGRI/S201 (50 itens/46 elegíveis), Morungaba com rótulos QUESTÃO (40/38) e EMBRAPA/Sistemas C/E com texto compartilhado (100/94). Os itens restantes são anulados. Composições completas preservadas; treinos parciais com retomada e simulados aleatórios concluídos com 46/46, 38/38 e 94/94.

Dataprev tipo 4: 70 respostas conferidas no quadro da página 14; tipo 3 recusado. O gabarito é preliminar e a identidade impressa é insuficiente para certificação independente. São 70 questões para conferência e zero elegíveis, sem simulado. O código no nome do arquivo não substitui comprovação documental. Permanecem necessários gabarito definitivo e identidade verificável/revisão humana efetiva.

Apoios relativos e recursos compartilhados foram preservados. Cabeçalhos/rodapés saem do corpo mantendo banca/ano documentais; números internos não sobrescrevem a disciplina de questões anteriores. O relatório de execução reúne evidências, limites e validações finais. Os três pares conhecidos e a Dataprev ajustada não comprovam generalização cega. OCR de digitalização real também não foi comprovado.

### Desempenho e leitura da prova

A contagem de questões e a abertura de provas mostram o carregamento sem bloquear a navegação. Mudar somente a quantidade não repete a conferência do acervo. A tela de resolução conserva o PDF em tamanho legível, com respostas ao lado em telas largas e A–E numa faixa compacta em telas menores. Veja as medições e os limites em [relatório de desempenho](docs/RELATORIO_PERFORMANCE_UI_2026-10-28.md).
