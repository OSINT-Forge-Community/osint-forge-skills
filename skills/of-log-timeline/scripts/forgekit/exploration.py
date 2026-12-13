from __future__ import annotations

from itertools import combinations
import re
import unicodedata

from .casefiles import load_case
from .csvio import strict_csv
from .exchange import source
from .investigation import investigation_status
from .public_imports import strict_json
from .review import checked_analysis, current, records
from .safeio import MAX_JSON, checkpoint, digest, json_bytes, read_bytes, relative_path, require
from .snapshot import read_operation

KINDS = ('record_comparison', 'hypothesis_matrix', 'source_impact', 'portable_review',
         'review_preview', 'similar_texts', 'organization_candidates')


def fingerprint(case):
    root, info, evidence, claims = load_case(case)
    ledger = records(root, info)
    return digest(json_bytes({'case': info, 'evidence': evidence, 'claims': claims, 'review': ledger}))


def result(case, kind, **fields):
    value = {'analysis_type': kind, 'exploration_version': 1, 'case_fingerprint': fingerprint(case),
             'network_calls': False, 'case_modified': False, 'semantic_validation': 'not_performed', **fields}
    require(len(json_bytes(value)) <= MAX_JSON, 'ANALYSIS_OUTPUT_TOO_LARGE')
    return value


def selection(values, maximum=50):
    require(isinstance(values, list) and 0 < len(values) <= maximum
            and all(isinstance(v, str) and v for v in values)
            and len(set(values)) == len(values), 'INVALID_EXPLORATION_SELECTION')
    return values


@read_operation
def compare_records(case, left, right, key, columns=None):
    require(isinstance(key, str) and key and left != right, 'INVALID_RECORD_KEY')
    inputs, tables, headers = [], [], []
    for identifier in (left, right):
        provenance, data = source(case, identifier)
        require(len(data) <= 200000, 'RECORD_COMPARISON_LIMIT')
        names, rows = strict_csv(data.decode('utf-8-sig'))
        require(key in names, 'RECORD_KEY_MISSING')
        indexed = {}
        for index, row in enumerate(rows):
            checkpoint()
            require(bool(row[key].strip()), 'RECORD_KEY_EMPTY')
            require(row[key] not in indexed, 'RECORD_KEY_DUPLICATE')
            indexed[row[key]] = (index, row)
        inputs.append(provenance)
        headers.append(names)
        tables.append(indexed)
    selected = selection(columns, 100) if columns is not None else [c for c in headers[0] if c != key]
    require(bool(selected) and key not in selected and all(c in h for c in selected for h in headers),
            'COMPARISON_COLUMNS_MISMATCH')
    require(columns is not None or set(headers[0]) == set(headers[1]), 'COMPARISON_COLUMNS_MISMATCH')
    changes, column_bytes = [], 0
    for value in sorted(set(tables[0]) | set(tables[1])):
        checkpoint()
        a, b = tables[0].get(value), tables[1].get(value)
        fields = [c for c in selected if a is None or b is None or a[1][c] != b[1][c]]
        if not fields:
            continue
        column_bytes += sum(len(c) for c in fields)
        require(column_bytes <= MAX_JSON, 'ANALYSIS_OUTPUT_TOO_LARGE')
        changes.append({'key': value, 'kind': 'added' if a is None else 'absent_from_right' if b is None else 'modified',
                        'left_record': a[0] if a else None, 'right_record': b[0] if b else None,
                        'cells': [{'column': c, 'before': a[1][c] if a else None,
                                   'after': b[1][c] if b else None} for c in fields]})
    return result(case, 'record_comparison', inputs=inputs, key=key, columns=selected, changes=changes,
                  left_records=len(tables[0]), right_records=len(tables[1]),
                  limitations=['Exact strings and operator-selected keys only; no implicit normalization.',
                               'Record indexes are zero-based data rows, not physical CSV line numbers.',
                               'Absence from the supplied export does not establish real-world deletion.'])


@read_operation
def hypothesis_matrix(case):
    root, info, _, _ = load_case(case)
    status = investigation_status(records(root, info))
    hypotheses, tests = status['hypotheses'], status['tests']
    require(len(hypotheses) <= 50 and len(tests) <= 100, 'HYPOTHESIS_MATRIX_LIMIT')
    rows = []
    for test in tests:
        checkpoint()
        rows.append({'test_id': test['id'], 'action': test['action'], 'evidence': test.get('evidence', []),
                     'cells': [{'hypothesis_id': h['id'],
                                'outcome': ('needs_review' if test['needs_review'] else
                                            test.get('outcome', 'undetermined'))
                                if h['id'] == test['current_hypothesis'] else 'not_recorded',
                                'test_status': test['status']} for h in hypotheses]})
    return result(case, 'hypothesis_matrix', hypotheses=[{'id': h['id'], 'label': h['label'],
                  'status': h['status']} for h in hypotheses], rows=rows,
                  limitations=['Only analyst-declared test links and outcomes are displayed.',
                               'Empty cells are unknown; there is no score or automatic rejection.'])


@read_operation
def source_impact(case, excluded):
    selection(excluded, 100)
    root, info, evidence, claims = load_case(case)
    require(set(excluded) <= {e['id'] for e in evidence}, 'INVALID_EVIDENCE_REFERENCE')
    from .assurance import dependency_status
    statuses = dependency_status(claims, records(root, info))
    impacts, rows = {}, []
    for claim in claims:
        checkpoint()
        support = sorted(set(claim['supports']) & set(excluded))
        against = sorted(set(claim['contradicts']) & set(excluded))
        parents = [p for p in claim.get('depends_on', []) if p in impacts]
        if support or against or parents:
            impacts[claim['id']] = True
            rows.append({'claim_id': claim['id'], 'claim': claim['text'], 'status': statuses[claim['id']]['status'],
                         'excluded_supports': support, 'excluded_contradictions': against,
                         'affected_premises': parents,
                         'remaining_supports': [e for e in claim['supports'] if e not in excluded],
                         'remaining_contradictions': [e for e in claim['contradicts'] if e not in excluded]})
    return result(case, 'source_impact', excluded=excluded, impacts=rows,
                  limitations=['Simulation only: no evidence, claim or confidence is changed.',
                               'Edges are declared dependencies, not semantic entailment.',
                               'Historical claims remain visible to explain dependency paths.'])


def targets(case):
    root, info, evidence, claims = load_case(case)
    ledger = records(root, info)
    historical = {r.get('supersedes') for r in claims + ledger}
    historical.update(r['id'] for r in ledger if r.get('retired'))
    return {r['id']: {'sha256': digest(json_bytes(r)), 'historical': r['id'] in historical}
            for r in evidence + claims + ledger}


def bounded_text(value, maximum):
    require(isinstance(value, str) and 0 < len(value) <= maximum and '\x00' not in value,
            'INVALID_REVIEW_COMMENT')


@read_operation
def review_package(case, author, comments):
    bounded_text(author, 200)
    require(isinstance(comments, list) and 0 < len(comments) <= 100, 'INVALID_REVIEW_COMMENTS')
    known, output = targets(case), []
    for item in comments:
        require(isinstance(item, dict) and set(item) == {'target', 'comment'}, 'INVALID_REVIEW_COMMENT')
        bounded_text(item['target'], 20)
        bounded_text(item['comment'], 4000)
        require(item['target'] in known, 'INVALID_REVIEW_TARGET')
        output.append({**item, 'target_sha256': known[item['target']]['sha256']})
    return result(case, 'portable_review', author=author, comments=output,
                  limitations=['Author is declared, not authenticated. Hashes identify bytes, not identity.',
                               'Comments are proposals; this package applies no changes.'])


@read_operation
def review_preview(case, package):
    require(isinstance(package, dict) and set(package) == {'analysis_type', 'exploration_version',
            'case_fingerprint', 'network_calls', 'case_modified', 'semantic_validation', 'author',
            'comments', 'limitations'} and package['analysis_type'] == 'portable_review'
            and type(package['exploration_version']) is int and package['exploration_version'] == 1,
            'INVALID_REVIEW_PACKAGE')
    require(package['network_calls'] is False and package['case_modified'] is False
            and package['semantic_validation'] == 'not_performed'
            and isinstance(package['limitations'], list) and len(package['limitations']) <= 10
            and all(isinstance(s, str) and len(s) <= 1000 for s in package['limitations']), 'INVALID_REVIEW_PACKAGE')
    bounded_text(package['author'], 200)
    require(isinstance(package['case_fingerprint'], str)
            and re.fullmatch('[0-9a-f]{64}', package['case_fingerprint']), 'INVALID_REVIEW_PACKAGE')
    require(isinstance(package['comments'], list) and 0 < len(package['comments']) <= 100,
            'INVALID_REVIEW_COMMENTS')
    known, output = targets(case), []
    same = package['case_fingerprint'] == fingerprint(case)
    for item in package['comments']:
        require(isinstance(item, dict) and set(item) == {'target', 'comment', 'target_sha256'}, 'INVALID_REVIEW_COMMENT')
        bounded_text(item['target'], 20)
        bounded_text(item['comment'], 4000)
        require(isinstance(item['target_sha256'], str) and re.fullmatch('[0-9a-f]{64}', item['target_sha256']),
                'INVALID_REVIEW_COMMENT')
        target = known.get(item['target'])
        state = ('unknown_target' if target is None else 'target_changed' if target['sha256'] != item['target_sha256']
                 else 'historical_target' if target['historical'] else 'current' if same else 'base_changed')
        output.append({**item, 'status': state})
    return result(case, 'review_preview', author=package['author'], base_matches=same, comments=output,
                  limitations=['Read-only preview. No comment or correction is imported into the case.',
                               'Matching bytes do not authenticate the author or approve the content.'])


def selected_text(case, selector):
    require(isinstance(selector, dict), 'INVALID_TEXT_SELECTOR')
    if set(selector) == {'evidence_id'}:
        provenance, raw = source(case, selector['evidence_id'])
        text = raw.decode('utf-8-sig')
    else:
        require(set(selector) == {'analysis', 'sha256'} and isinstance(selector['sha256'], str)
                and re.fullmatch('[0-9a-f]{64}', selector['sha256']), 'INVALID_TEXT_SELECTOR')
        root, _, evidence, _ = load_case(case)
        value, checksum = checked_analysis(root, selector['analysis'], evidence, selector['sha256'])
        text = value.get('text', value.get('result'))
        require(isinstance(text, str), 'TEXT_ANALYSIS_REQUIRED')
        provenance = {**value['input'], 'analysis': selector['analysis'], 'analysis_sha256': checksum}
    require(len(text.encode('utf-8')) <= 200000 and '\x00' not in text, 'SIMILAR_TEXT_LIMIT')
    return provenance, text


@read_operation
def similar_texts(case, selectors, threshold=0.5):
    require(isinstance(selectors, list) and 2 <= len(selectors) <= 50, 'INVALID_TEXT_SELECTION')
    require(type(threshold) in (int, float) and 0 < threshold <= 1, 'INVALID_SIMILARITY_THRESHOLD')
    require(len({json_bytes(s) for s in selectors}) == len(selectors), 'INVALID_TEXT_SELECTION')
    inputs, texts, grams, total_bytes = [], [], [], 0
    for selector in selectors:
        checkpoint()
        provenance, text = selected_text(case, selector)
        tokens = re.findall(r'\w+', text.casefold())
        require(len(tokens) <= 10000, 'SIMILAR_TEXT_LIMIT')
        total_bytes += len(text.encode('utf-8'))
        require(total_bytes <= 2000000, 'SIMILAR_TEXT_LIMIT')
        inputs.append(provenance)
        texts.append(text)
        width = min(3, len(tokens))
        grams.append({tuple(tokens[i:i+width]) for i in range(len(tokens)-width+1)} if width else set())
    pairs = []
    for a, b in combinations(range(len(inputs)), 2):
        checkpoint()
        union = grams[a] | grams[b]
        score = len(grams[a] & grams[b]) / len(union) if union else 0
        if score >= threshold:
            pairs.append({'left': a, 'right': b, 'similarity': round(score, 6),
                          'identical_text': texts[a] == texts[b],
                          'left_excerpt': texts[a][:300], 'right_excerpt': texts[b][:300]})
    pairs.sort(key=lambda p: (-p['similarity'], p['left'], p['right']))
    return result(case, 'similar_texts', inputs=inputs, method='casefold_word_trigram_jaccard',
                  threshold=threshold, pairs=pairs[:100], total=len(pairs), omitted=max(0, len(pairs)-100),
                  limitations=['Lexical similarity is not factual agreement, copying or source independence.',
                               'Inspect negations, dates and amounts in full originals; excerpts are only previews.',
                               'No source is removed, hidden or merged.'])


@read_operation
def organization_candidates(case, entity_ids):
    selection(entity_ids, 100)
    root, info, _, _ = load_case(case)
    organizations = {r['id']: r for r in current(records(root, info))
                     if r['kind'] == 'entity' and r['entity_type'] == 'organization'}
    require(set(entity_ids) <= organizations.keys(), 'ORGANIZATION_SELECTION_REQUIRED')
    pairs = []
    for a, b in combinations(entity_ids, 2):
        checkpoint()
        left, right = organizations[a], organizations[b]
        one = {(i['scheme'], i['value']) for i in left.get('identifiers', [])}
        two = {(i['scheme'], i['value']) for i in right.get('identifiers', [])}
        jurisdiction = left.get('jurisdiction')
        same_scope = bool(jurisdiction) and jurisdiction == right.get('jurisdiction')
        exact = sorted(one & two) if same_scope else []
        normalize = lambda s: ' '.join(unicodedata.normalize('NFC', s).casefold().split())
        name_match = normalize(left['label']) == normalize(right['label'])
        schemes = {s for s, _ in one} & {s for s, _ in two}
        conflicts = [s for s in sorted(schemes) if {v for k,v in one if k==s} != {v for k,v in two if k==s}] if same_scope else []
        if exact or name_match:
            pairs.append({'left': a, 'right': b, 'left_label': left['label'], 'right_label': right['label'],
                          'same_declared_jurisdiction': same_scope, 'exact_identifiers': exact,
                          'normalized_label_match': name_match, 'conflicting_schemes': conflicts,
                          'status': 'conflicting_identifiers' if conflicts else 'candidate',
                          'evidence': sorted(set(left['evidence'] + right['evidence']))})
    return result(case, 'organization_candidates', selected=entity_ids, pairs=pairs[:100], total=len(pairs),
                  omitted=max(0, len(pairs)-100),
                  limitations=['Organizations only, explicit selection, no identity determination or merging.',
                               'Labels use NFC, case folding and whitespace only; diacritics remain distinct.',
                               'Identifier equality requires the same declared jurisdiction and exact scheme/value.',
                               'Declared identifiers and jurisdictions are not independently verified.'])


@read_operation
def selected_results(case, selectors):
    require(isinstance(selectors, list) and 1 <= len(selectors) <= 10, 'INVALID_EXPLORATION_SELECTION')
    root, _, _, _ = load_case(case)
    values, total = [], 0
    expected = fingerprint(case)
    for name, checksum in selectors:
        relative_path(name)
        require(isinstance(name, str) and name.startswith('analysis/') and name.count('/') == 1
                and isinstance(checksum, str) and re.fullmatch('[0-9a-f]{64}', checksum), 'INVALID_ANALYSIS_SELECTOR')
        raw = read_bytes(root / name, MAX_JSON)
        total += len(raw)
        require(total <= MAX_JSON, 'REPORT_TOO_LARGE')
        require(digest(raw) == checksum, 'ANALYSIS_DIGEST_MISMATCH')
        value = strict_json(raw)
        require(isinstance(value, dict) and value.get('analysis_type') in KINDS
                and type(value.get('exploration_version')) is int and value['exploration_version'] == 1,
                'INVALID_EXPLORATION_ANALYSIS')
        require(value.get('case_fingerprint') == expected, 'EXPLORATION_SNAPSHOT_MISMATCH')
        values.append(value)
    return values
