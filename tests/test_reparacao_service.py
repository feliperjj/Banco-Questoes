from src.models.reparacao_service import _legacy_match, _ordered_complete_options, _same_fields, _structured


def test_legacy_match_collapses_dense_overprinted_glyphs_and_trims_next_question():
    old = {
        "id": 472,
        "enunciado": "IInnddiiqquuee aa aalltteerrnnaattiivvaa qquuee ccoonnttéémm uummaa ppaallaavvrraa qquuee ppoossssuuii oo mmeessmmoo nnúúmmeerroo ddee lleettrraass ee ddee ffoonneemmaass..",
        "alternativas": [
            {"letra": "A", "texto": "Chuva"},
            {"letra": "B", "texto": "Livro"},
            {"letra": "C", "texto": "Samba"},
            {"letra": "D", "texto": "Carroça"},
        ],
    }
    source = {
        "numero": 7,
        "enunciado": (
            "7) Indique a alternativa que contém uma palavra que possui o mesmo "
            "número de letras e de fonemas.\na) Chuva\nb) Livro\nc) Samba\n"
            "d) Carroça\n8) Assinale a alternativa correta:"
        ),
    }

    match, error = _legacy_match(source, [old])

    assert error is None
    assert match["id"] == 472


def test_legacy_match_uses_unique_official_number_to_break_content_tie():
    source = {
        "numero": 39,
        "enunciado": "Considerando a organização dos dados administrativos, escolha a alternativa que descreve corretamente o procedimento adequado para essa situação.",
    }
    exact = {"id": 230, "numero_oficial": 39, "enunciado": source["enunciado"], "alternativas": []}
    duplicate = {"id": 229, "numero_oficial": None, "enunciado": source["enunciado"], "alternativas": []}

    match, error = _legacy_match(source, [duplicate, exact])

    assert error is None
    assert match["id"] == 230


def test_structured_question_stops_before_next_numbered_marker():
    source = {
        "numero": 13,
        "tipo": "multipla_escolha",
        "enunciado": (
            "13) Enunciado da questão.\na) Primeira opção\n"
            "b) Segunda opção\nc) Terceira opção\n"
            "d) Quarta opção\n14) Próxima questão."
        ),
    }

    structured = _structured(source)

    assert structured["numero_oficial"] == 13
    assert [item["letra"] for item in structured["alternativas"]] == ["A", "B", "C", "D"]
    assert "Próxima questão" not in structured["enunciado"]


def test_complete_options_are_restored_in_expected_label_order():
    options = [
        {"letra": "A", "texto": "Primeira"},
        {"letra": "C", "texto": "Terceira"},
        {"letra": "B", "texto": "Segunda"},
        {"letra": "D", "texto": "Quarta"},
    ]

    ordered = _ordered_complete_options(options, list("ABCD"))

    assert [option["letra"] for option in ordered] == list("ABCD")
    assert [option["texto"] for option in ordered] == ["Primeira", "Segunda", "Terceira", "Quarta"]


def test_incomplete_or_duplicate_options_are_not_reordered():
    options = [
        {"letra": "A", "texto": "Primeira"},
        {"letra": "B", "texto": "Segunda"},
        {"letra": "B", "texto": "Duplicada"},
        {"letra": "D", "texto": "Quarta"},
    ]

    assert _ordered_complete_options(options, list("ABCD")) is None


def test_same_fields_compares_labeled_options_independently_of_storage_order():
    current = {
        "enunciado": "Questão",
        "alternativas": [
            {"letra": "A", "texto": "Uma"},
            {"letra": "C", "texto": "Três"},
            {"letra": "B", "texto": "Duas"},
        ],
    }
    expected = {
        "enunciado": "Questão",
        "alternativas": [
            {"letra": "A", "texto": "Uma"},
            {"letra": "B", "texto": "Duas"},
            {"letra": "C", "texto": "Três"},
        ],
    }

    assert _same_fields(current, expected)
