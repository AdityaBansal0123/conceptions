from django.core.management.base import BaseCommand
from django.core.management import call_command
from learning.models import Misconception
from ai.rubrics import RUBRICS


class Command(BaseCommand):
    help = 'Seed demo content and all allowed live-rubric misconception IDs without modifying prior content.'

    def handle(self, *args, **options):
        call_command('seed_demo')
        for rubric in RUBRICS.values():
            for code, description in rubric['misconceptions'].items():
                Misconception.objects.get_or_create(code=code, defaults={'description': description})
        self.stdout.write('Live rubric misconception IDs ready.')
