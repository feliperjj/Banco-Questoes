from hashlib import sha256

from PIL import Image

from src.db.database import init_db
from src.db.models import QuestaoVersao
from src.importador.lote_verificado import salvar_lote_verificado
from src.models.questoes_repo import _apresentacao_fonte
from src.models.provenance_service import assess_version
from src.ui.components.question_editor import QuestionEditor
from tests.test_importacao_lote_verificado import _write_text_pdf


def test_recorte_pendente_nao_substitui_apoio_ausente_e_ordena_continuacao():
    from src.importador.apresentacao_original import preparar_apresentacoes
    question = {'numero': 1, 'enunciado': 'Considerand o o t e x t o acima, responda.'}
    source = {'numero': 1, 'issues': [], 'checks': {'anchor_confirmed': True,
        'region_valid': True, 'alternatives_complete': True},
        'assets': [{'path': 'second', 'region_index': 1}, {'path': 'first', 'region_index': 0}]}
    result = preparar_apresentacoes({'questions': [source], 'issues': []}, [question])['1']
    assert result['pendencias'] == ['texto_apoio_sem_recorte']
    assert [asset['path'] for asset in result['apresentacao']['questao']] == ['first', 'second']


def test_importacao_pdf_mostra_imagem_e_resposta_preservando_metadados():
    dados = {'numero': 1, 'original_pdf': True, 'tipo': 'multipla_escolha',
        'enunciado': 'Enunciado para pesquisa.', 'gabarito': 'B',
        'alternativas': [{'letra': 'A', 'texto': 'Primeira'}, {'letra': 'B', 'texto': 'Segunda'}]}
    editor = QuestionEditor(import_mode=True)
    editor.load(dados)
    assert editor.tabs.isTabVisible(0)
    assert not editor.tabs.isTabVisible(1)
    assert not editor.tabs.isTabVisible(2)
    assert editor.gabarito_input.currentData() == 'B'
    assert editor.data()['alternativas'] == dados['alternativas']
    editor.gabarito_input.setCurrentIndex(editor.gabarito_input.findData('A'))
    assert editor.data()['gabarito'] == 'A'
    assert editor.data()['enunciado'] == dados['enunciado']
    editor.load(dict(dados, original_pdf=False))
    assert editor.tabs.isTabVisible(1)  # DOCX continua com a revisão textual.
    editor.close()


def test_importacao_sem_gabarito_preserva_original_e_compartilha_apoio(tmp_path, monkeypatch):
    init_db(str(tmp_path / 'original.db'))
    book = _write_text_pdf(tmp_path / 'book.pdf', ['QUESTAO 1', 'Texto da primeira questao.'])
    def image(name, color):
        path = tmp_path / name
        Image.new('RGB', (100, 80), color).save(path)
        return {'path': str(path), 'sha256': sha256(path.read_bytes()).hexdigest(), 'region_index': 0}
    support = image('support.png', 'blue')
    questions = [{'numero': n, 'enunciado': f'Enunciado da questao {n}', 'texto_apoio': 'Apoio compartilhado',
                  'tipo': 'multipla_escolha', 'alternativas': [{'letra': 'A', 'texto': 'Primeira'},
                  {'letra': 'B', 'texto': 'Segunda'}], 'gabarito': 'A'} for n in (1, 2)]
    geometry = {'issues': [], 'questions': [{'numero': n, 'assets': [image(f'q{n}.png', 'white')],
        'context_assets': [support], 'issues': [], 'checks': {'anchor_confirmed': True,
        'region_valid': True, 'alternatives_complete': True}} for n in (1, 2)]}
    monkeypatch.setattr('src.importador.lote_verificado._extract_geometry', lambda *args: geometry)
    result = salvar_lote_verificado(questions, caminho_caderno=str(book), caminho_gabarito=None, nome_prova='Original')
    versions = [QuestaoVersao.get(QuestaoVersao.questao == qid) for qid in result['ids']]
    media = [_apresentacao_fonte(version) for version in versions]
    assert all(item['questao'] and item['contexto'] for item in media)
    assert media[0]['contexto'][0]['path'] == media[1]['contexto'][0]['path']
    assert media[0]['questao'][0]['path'] != media[1]['questao'][0]['path']
    assert not result['certificadas']  # A apresentação não confirma respostas.
    editor = QuestionEditor()
    editor.load(dict(questions[0], original_pdf=True, apresentacao_fonte=media[0]))
    from PySide6.QtWidgets import QApplication
    for width, height in ((960, 640), (1240, 800)):
        editor.resize(width, height)
        editor.show()
        QApplication.processEvents()
        assert editor.minimumSizeHint().width() <= width
    assert editor.tabs.currentIndex() == 0
    assert len(editor.original_view.images) == 1
    editor.set_editable(False)
    assert not editor.enunciado_input.isEnabled()
    assert editor.support_button.isEnabled()
    editor.support_button.click()
    assert editor.support_button.isChecked()
    assert editor.original_view.images[0][1].toImage().pixelColor(0, 0).blue() == 255
    assert editor.data()['texto_apoio'] == 'Apoio compartilhado'
    editor.close()
    import json
    from src.models import questoes_repo as repo
    from src.importador.apresentacao_original import carregar_apresentacao
    extraction = versions[0].execucao_extracao
    parameters = json.loads(extraction.parametros_json)
    parameters['apresentacao_original']['questoes']['1']['pendencias'] = ['alternativas_incompletas']
    extraction.parametros_json = json.dumps(parameters)
    extraction.save()
    versions[0] = QuestaoVersao.get_by_id(versions[0].id)
    assert _apresentacao_fonte(versions[0]) is None
    preview = repo.consultar_questoes_importadas(questao_ids=[versions[0].questao_id])[0]
    assert preview['previa_original']['pendencias'] == ['alternativas_incompletas']
    assert not assess_version(versions[0].id)['liberada']
    from pathlib import Path
    Path(media[0]['contexto'][0]['path']).write_bytes(b'changed')
    assert _apresentacao_fonte(versions[0]) is None
    assert carregar_apresentacao(versions[0], permitir_pendente=True) is None
    assert 'recorte_original_pendente' in {p['codigo'] for p in assess_version(versions[0].id)['pendencias']}
