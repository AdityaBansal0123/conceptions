from django.core.management.base import BaseCommand
from django.db import transaction
from learning.models import Misconception, Question
from learning.demo_content import WRONG, SOUND, FOLLOWUP_SOUND, COUNTEREXAMPLE


class Command(BaseCommand):
    help = 'Create versioned reviewed demo content. Safe to run repeatedly; does not touch attempts.'

    @transaction.atomic
    def handle(self, *args, **options):
        misconception, _ = Misconception.objects.get_or_create(code='high-accuracy-overfitting-v1', defaults={
            'description': 'High accuracy necessarily implies overfitting.'})
        followup, _ = Question.objects.get_or_create(slug='positive-recall-v1', defaults={
            'text': 'There are 95 negative and 5 positive cases. A model predicts every case as negative. What is its positive-class recall, and why is accuracy misleading?',
            'rubric': {'answers': {'0%': 'Correct', '0': 'Correct', 'zero': 'Correct', '0/5 = 0%': 'Correct'},
                       'reasoning_examples': [{'accepted': [FOLLOWUP_SOUND], 'label': 'Correct',
                                               'feedback': 'Correct: none of the five positive cases is found. The majority class hides that failure.'}]},
            'counterexample': COUNTEREXAMPLE})
        Question.objects.get_or_create(slug='accuracy-v1', defaults={
            'text': 'Can a machine learning model with 95% accuracy still be a poor model?',
            'misconception': misconception, 'followup': followup, 'counterexample': COUNTEREXAMPLE,
            'rubric': {'answers': {'yes': 'Correct', 'no': 'Incorrect'}, 'reasoning_examples': [
                {'accepted': [WRONG, 'Because ' + WRONG, 'Yes, because ' + WRONG], 'label': 'Incorrect',
                 'evidence': WRONG, 'feedback': 'The final answer and reasoning are judged separately. High accuracy does not always mean overfitting. Class imbalance can make accuracy misleading.'},
                {'accepted': [SOUND], 'label': 'Correct', 'feedback': 'Your explanation correctly identifies how class imbalance can hide failure on the positive class.'}]}})
        self.stdout.write(self.style.SUCCESS('Demo content ready: 2 questions and 1 misconception. Existing records preserved.'))
