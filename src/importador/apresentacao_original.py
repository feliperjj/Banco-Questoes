"""Apresentação do PDF independente da confirmação das respostas."""
import json
import re


def preparar_apresentacoes(geometry, questions, assets=None):
    by_number = {q['numero']: q for q in geometry.get('questions', [])}
    result = {}
    for question in questions:
        number = question.get('numero')
        source = by_number.get(number, {})
        issues = list(source.get('issues', []))
        for issue in geometry.get('issues', []):
            numbered = re.fullmatch(r'(?:ancora_nao_encontrada|marcador_duplicado):(\d+)', issue)
            if numbered is None or int(numbered.group(1)) == number:
                issues.append(issue)
        checks = source.get('checks', {})
        if not all(checks.get(key) for key in ('anchor_confirmed', 'region_valid', 'alternatives_complete')):
            issues.append('recorte_nao_confirmado')
        media = (assets or {}).get(number) if assets is not None else {
            'questao': source.get('assets', []), 'contexto': source.get('context_assets', [])}
        if not media or not media.get('questao'):
            issues.append('recorte_ausente')
        compact = re.sub(r'\s+', '', question.get('enunciado') or '').casefold()
        refers_to_support = any(term in compact for term in (
            'considerandootexto', 'deacordocomotexto', 'apartirdotexto',
            'combasenotexto', 'textoanterior', 'textoacima', 'readthetext'))
        if (question.get('texto_apoio') or refers_to_support) and not (media or {}).get('contexto'):
            issues.append('texto_apoio_sem_recorte')
        if media:
            media = {key: sorted(media.get(key, []), key=lambda asset: asset.get('region_index', 0))
                     for key in ('questao', 'contexto')}
        result[str(number)] = {'pendencias': sorted(set(issues)), 'apresentacao': media,
                               'regioes': source.get('regions', []),
                               'regioes_apoio': source.get('context_regions', [])}
    return result


def carregar_apresentacao(version, *, permitir_pendente=False):
    """Revalida o vínculo da versão, da fonte e dos recursos preservados."""
    from src.models.provenance_service import verify_source, _resource_path, _hash_file
    if not version.execucao_extracao_id or not version.documento_fonte_id:
        return None
    try:
        parameters = json.loads(version.execucao_extracao.parametros_json or '{}')
        record = parameters.get('apresentacao_original', {})
        if record.get('sha256') != version.documento_fonte.sha256:
            return None
        number = json.loads(version.conteudo_json).get('numero_oficial')
        item = record.get('questoes', {}).get(str(number), {})
        media = item.get('apresentacao')
        if (item.get('pendencias') and not permitir_pendente) or not media or not media.get('questao'):
            return None
        if not verify_source(version.documento_fonte_id)['integro']:
            return None
        for asset in media['questao'] + media.get('contexto', []):
            path = _resource_path(asset.get('path'))
            if not path or not path.is_file() or _hash_file(path) != asset.get('sha256'):
                return None
        return dict(media, modo='facsimile',
                    verificacao='previa_pendente' if item.get('pendencias') else 'recorte_documental',
                    pendencias=list(item.get('pendencias', [])))
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None
