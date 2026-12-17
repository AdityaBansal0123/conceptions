from django.core.management.base import BaseCommand, CommandError
from ai.retrieval import build_index
import json


class Command(BaseCommand):
    help = 'Build local CPU Sentence Transformers + FAISS index from knowledge/passages.json only.'

    def add_arguments(self, parser):
        parser.add_argument('--download-model', action='store_true', help='Allow first-time public model download.')

    def handle(self, *args, **options):
        try:
            report = build_index(download=options['download_model'])
        except Exception as exc:
            raise CommandError(f'Index build failed ({type(exc).__name__}): {exc}') from exc
        self.stdout.write(json.dumps(report, indent=2))
