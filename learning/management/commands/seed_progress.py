from copy import deepcopy
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from learning.models import Concept, Question, Misconception
from learning.demo_content import TRANSFER_SOUND, TRANSFER_WRONG


class Command(BaseCommand):
    help = 'Seed reviewed transfer question and concept mappings; preserve prior question text/rubrics.'

    @transaction.atomic
    def handle(self, *args, **options):
        call_command('seed_live')
        concept, _ = Concept.objects.get_or_create(slug='interpreting-model-performance', defaults={
            'name': 'Accuracy, recall and generalization'})
        misconception = Misconception.objects.get(code='high-accuracy-overfitting-v1')
        followup, _ = Question.objects.get_or_create(slug='factory-recall-v1', defaults={
            'concept': concept, 'misconception': misconception,
            'text': 'A factory checks 180 normal items and 20 faulty items. A detector labels every item normal. What is its faulty-class recall? Explain why its accuracy is misleading and whether that accuracy alone proves overfitting.',
            'counterexample': 'The detector gets the 180 normal items right, so accuracy is 180/200 = 90%. It finds none of the 20 faulty items: recall is 0/20 = 0%. That accuracy alone does not prove overfitting; compare performance on training and unseen examples.',
            'rubric': {'answers': {'0%': 'Correct', '0': 'Correct', 'zero': 'Correct', '90%': 'Incorrect'},
                'reasoning_examples': [
                    {'accepted': [TRANSFER_SOUND], 'label': 'Correct', 'feedback': 'You applied the idea to a new scenario: majority-class accuracy hides missed faults, and accuracy alone does not prove overfitting.'},
                    {'accepted': [TRANSFER_WRONG], 'label': 'Incorrect', 'evidence': TRANSFER_WRONG,
                     'feedback': 'Accuracy alone does not prove overfitting. Here, accuracy hides the missed faulty items.'}]}})
        original = Question.objects.get(slug='accuracy-v1')
        Question.objects.get_or_create(slug='accuracy-v2', defaults={
            'concept': concept, 'text': original.text, 'rubric': deepcopy(original.rubric),
            'misconception': original.misconception, 'counterexample': original.counterexample, 'followup': followup})
        # Metadata-only backfill: old results gain a concept without changing their original questions/mapping.
        Question.objects.filter(slug__in=['accuracy-v1', 'positive-recall-v1'], concept__isnull=True).update(concept=concept)
        self.stdout.write('Progress content ready: one concept, versioned initial question and factory transfer question.')
