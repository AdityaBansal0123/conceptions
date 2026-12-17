import json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from ai.retrieval import retrieve, RetrievalUnavailable


def retrieval_report(k=4):
    cases = json.loads((Path(settings.BASE_DIR) / 'ai/retrieval_queries.json').read_text())
    rows = []
    for case in cases:
        passages, provenance = retrieve(case['question'], k=k)
        ids = [p['id'] for p in passages]
        hits = len(set(ids) & set(case['relevant_ids']))
        rows.append({**case, 'retrieved_ids': ids, 'relevant_hits': hits,
            'recall_at_k': hits / len(case['relevant_ids']), 'scores': [p['score'] for p in passages],
            'provenance': provenance})
    return {'status': 'measured_locally', 'k': k, 'query_count': len(rows),
        'macro_recall_at_k': sum(r['recall_at_k'] for r in rows) / len(rows),
        'relevant_hits': sum(r['relevant_hits'] for r in rows),
        'relevant_total': sum(len(r['relevant_ids']) for r in rows), 'queries': rows}


class Command(BaseCommand):
    help = 'Measure local retrieval on project-authored development relevance labels; no Gemini calls.'

    def add_arguments(self, parser):
        parser.add_argument('--k', type=int, default=4)
        parser.add_argument('--output', default='artifacts/retrieval_report.json')

    def handle(self, *args, **options):
        try:
            report = retrieval_report(options['k'])
        except RetrievalUnavailable as exc:
            raise CommandError(str(exc)) from exc
        path = Path(options['output'])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2), encoding='utf-8')
        self.stdout.write(json.dumps(report, indent=2))
