from hashlib import sha256

import pdfplumber

from src.importador.pdf_fonte import _dedupe_source_page
from src.importador import lote_verificado as importer
from src.db.database import init_db
from src.db.models import EvidenciaQuestao, RevisaoConteudo, RevisaoGabarito
from src.models import questoes_repo as repo
from src.models.provenance_service import assess_version
from src.ui.components.question_source_review import QuestionSourceReviewDialog
from tests.test_importacao_lote_verificado import _write_text_pdf
from tests.ui_wait import wait_ui_jobs


def test_pagina_fracionaria_nao_arredonda_recorte_para_fora(tmp_path):
    from src.ui.components.question_source_review import _PdfEvidencePane
    init_db(str(tmp_path / 'fractional-page.db'))
    path = _write_text_pdf(tmp_path / 'fractional.pdf', ['Original content'], page_size=(595.28, 841.89))
    pane = _PdfEvidencePane('Original', 'caderno_questoes')
    pane.load_path(str(path))
    pane.show()
    wait_ui_jobs()
    assert pane.bounds['x1'].value() == 595.28
    assert pane.bounds['y1'].value() == 841.89
    assert not pane.crop_view.original.isNull(), pane.crop_view.label.text()
    pane.clear_source()
    pane.close()


def test_dedupe_rapido_preserva_caracteres_e_ordem_do_original(tmp_path):
    path = _write_text_pdf(tmp_path / 'overprint.pdf', ['Repeated title', 'Second line'],
        graphics=b'BT /F1 10 Tf 50.1 740.1 Td (Repeated title) Tj ET\n')
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        expected = page.dedupe_chars(tolerance=.3)
        actual = _dedupe_source_page(page)
        assert len(actual.chars) < len(page.chars)
        assert actual.chars == expected.chars
        assert actual.extract_text() == expected.extract_text()


def test_reuso_de_recortes_revalida_pdf_imagem_e_edicao(tmp_path, monkeypatch):
    book, asset = tmp_path / 'book.pdf', tmp_path / 'crop.webp'
    book.write_bytes(b'original')
    asset.write_bytes(b'pixels')
    calls = []
    def extract(*args, **kwargs):
        calls.append(1)
        return {'questions': [{'numero': 1, 'assets': [{'path': str(asset),
            'sha256': sha256(asset.read_bytes()).hexdigest()}]}]}
    monkeypatch.setattr(importer, 'extract_pdf_source', extract)
    importer._cached_geometry.cache_clear()
    q = [{'numero': 1, 'enunciado': 'Original question'}]
    first = importer._extract_geometry(book, q, tmp_path)
    first['questions'].clear()
    assert importer._extract_geometry(book, [dict(q[0], gabarito='A')], tmp_path)['questions']
    assert len(calls) == 1
    q[0]['enunciado'] = 'Edited question'
    importer._extract_geometry(book, q, tmp_path)
    assert len(calls) == 2
    book.write_bytes(b'alterado')
    importer._extract_geometry(book, q, tmp_path)
    assert len(calls) == 3
    asset.write_bytes(b'changed')
    importer._extract_geometry(book, q, tmp_path)
    assert len(calls) == 4
    importer._cached_geometry.cache_clear()


def test_revisao_simples_exige_confirmacao_e_registra_cada_etapa(tmp_path):
    init_db(str(tmp_path / 'simple-review.db'))
    book = _write_text_pdf(tmp_path / 'book.pdf', ['Prova Teste', 'Cargo: Analista', 'Codigo A123', 'Tipo I',
        'QUESTAO 1', 'Complete statement for official question one.', 'A) Alpha option', 'B) Bravo option'])
    answer = _write_text_pdf(tmp_path / 'answer.pdf', ['Prova Teste', 'Cargo: Analista', 'Codigo A123', 'Tipo I',
        'GABARITO DEFINITIVO', '1 A'])
    qid = repo.criar_questoes_em_lote([{'numero': 1, 'tipo': 'multipla_escolha',
        'enunciado': 'Complete statement for official question one.', 'gabarito': 'A',
        'alternativas': [{'letra': 'A', 'texto': 'Alpha option'}, {'letra': 'B', 'texto': 'Bravo option'}]}],
        source_path=str(book))[0]
    dialog = QuestionSourceReviewDialog(qid)
    dialog.show()
    assert not dialog.work_tabs.isTabVisible(1)
    assert dialog.comparison_text.isHidden()
    dialog._confirm_step()
    assert not EvidenciaQuestao.select().count()
    dialog.confirmation.setChecked(True)
    dialog._confirm_step()
    assert not EvidenciaQuestao.select().count()
    from PySide6.QtWidgets import QPlainTextEdit
    assert not any(w.placeholderText() in ('Nome declarado de quem conferiu', 'Justificativa curta da decisão')
                   for w in dialog.findChildren(QPlainTextEdit))
    for field, value in ((dialog.proof_identity, 'Prova Teste'), (dialog.scope_cargo, 'Analista'),
                         (dialog.scope_code, 'A123'), (dialog.scope_version, 'Tipo I')):
        field.setPlainText(value)
    dialog.confirmation.setChecked(True)
    dialog._confirm_step()
    assert RevisaoConteudo.select().where(RevisaoConteudo.decisao == 'conferido').count() == 1, dialog.pending_action.text()
    record = RevisaoConteudo.select().where(RevisaoConteudo.decisao == 'conferido').get()
    assert record.responsavel_declarado == 'Usuário local'
    assert 'conteúdo' in record.justificativa.casefold()
    assert not RevisaoGabarito.select().where(RevisaoGabarito.decisao == 'definitivo_confirmado').count()
    assert not dialog.confirmation.isChecked()
    dialog.sources.setCurrentIndex(1)
    before = EvidenciaQuestao.select().count()
    dialog.confirmation.setChecked(True)
    dialog._confirm_step()  # PDF do gabarito ainda não selecionado: rollback.
    assert EvidenciaQuestao.select().count() == before
    assert not RevisaoGabarito.select().where(RevisaoGabarito.decisao == 'definitivo_confirmado').count()
    dialog.answer_pdf.load_path(str(answer))
    for field, value in ((dialog.proof_identity, 'Prova Teste'), (dialog.scope_cargo, 'Analista'),
                         (dialog.scope_code, 'A123'), (dialog.scope_version, 'Tipo I')):
        field.setPlainText(value)
    dialog.answer_status.setCurrentIndex(dialog.answer_status.findData('definitivo'))
    dialog.proof_identity.setPlainText('Outra prova')
    dialog.confirmation.setChecked(True)
    dialog._confirm_step()
    assert EvidenciaQuestao.select().count() == before
    assert not RevisaoGabarito.select().where(RevisaoGabarito.decisao == 'definitivo_confirmado').count()
    dialog.proof_identity.setPlainText('Prova Teste')
    dialog.confirmation.setChecked(True)
    dialog._confirm_step()
    assert RevisaoGabarito.select().where(RevisaoGabarito.decisao == 'definitivo_confirmado').count() == 1, dialog.pending_action.text()
    assert assess_version(dialog.version_id)['liberada']
    wait_ui_jobs()
    dialog.close()
