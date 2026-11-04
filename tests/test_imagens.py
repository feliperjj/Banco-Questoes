from src.importador.imagens import _limites_horizontais, _pdf_tem_duas_colunas


def test_algarismo_sobrescrito_nao_interrompe_recorte_de_imagens():
    class Page:
        width = 600
        height = 800

        def extract_words(self):
            return [
                {"text": "01", "x0": 100, "top": 40, "bottom": 50},
                {"text": "²", "x0": 305, "top": 60, "bottom": 70},
                {"text": "02", "x0": 305, "top": 80, "bottom": 90},
            ]

    page = Page()
    assert _limites_horizontais(page, {"x0": 100}) == (0, 600)
    assert not _pdf_tem_duas_colunas(type("PDF", (), {"pages": [page]})())
