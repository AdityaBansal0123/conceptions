from django.conf import settings
from django.db import models
import uuid


class Concept(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=150)


class DemoSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)


class Misconception(models.Model):
    code = models.SlugField(unique=True)
    description = models.TextField()


class Question(models.Model):
    concept = models.ForeignKey(Concept, null=True, blank=True, on_delete=models.PROTECT)
    slug = models.SlugField(unique=True)
    text = models.TextField()
    rubric = models.JSONField()
    misconception = models.ForeignKey(Misconception, null=True, blank=True, on_delete=models.PROTECT)
    followup = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT)
    counterexample = models.TextField(blank=True)


class Attempt(models.Model):
    provider = models.CharField(max_length=12, default='gemini')

    def get_evaluation_mode_display(self):
        return 'Offline evaluation' if self.evaluation_mode == 'offline' else 'Live ' + self.provider.title()

    student = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE)
    demo_session = models.ForeignKey(DemoSession, null=True, blank=True, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    parent = models.OneToOneField('self', null=True, blank=True, on_delete=models.CASCADE, related_name='child')
    submission_token = models.UUIDField(unique=True)
    answer = models.CharField(max_length=500)
    reasoning = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, default='pending', choices=[('pending', 'Pending'), ('complete', 'Complete'), ('failed', 'Failed')])
    evaluation_mode = models.CharField(max_length=10, default='offline', choices=[('offline', 'Offline demo'), ('live', 'Live Gemini')])
    prompt_version = models.CharField(max_length=10, default='v1')
    model_id = models.CharField(max_length=150, blank=True)
    processing_since = models.DateTimeField(null=True, blank=True)
    failure_code = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ['-created_at', '-pk']
        constraints = [models.CheckConstraint(condition=(
            models.Q(student__isnull=False, demo_session__isnull=True) |
            models.Q(student__isnull=True, demo_session__isnull=False)
        ), name='attempt_exactly_one_owner')]


class Evaluation(models.Model):
    attempt = models.OneToOneField(Attempt, on_delete=models.CASCADE, related_name='evaluation')
    evaluator_version = models.CharField(max_length=50)
    answer_label = models.CharField(max_length=20)
    reasoning_label = models.CharField(max_length=20)
    evidence_quote = models.TextField(blank=True)
    misconception = models.ForeignKey(Misconception, null=True, blank=True, on_delete=models.PROTECT)
    feedback = models.TextField()
    counterexample = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    provenance = models.JSONField(default=dict)

    @property
    def correct_answer_wrong_reasoning(self):
        return self.answer_label == 'Correct' and self.reasoning_label == 'Incorrect'


class LiveCallBudget(models.Model):
    """One database-wide cumulative counter shared by web and pilot calls."""
    used = models.PositiveIntegerField(default=0)


class FrozenComparison(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField()
    payload_hash = models.CharField(max_length=64)


class BenchmarkRun(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    origin = models.CharField(max_length=10, choices=[('fixture', 'Fixture'), ('live', 'Live')])
    split = models.CharField(max_length=12, choices=[('development', 'Development'), ('heldout', 'Held-out')])
    status = models.CharField(max_length=15, default='pending')
    frozen = models.OneToOneField(FrozenComparison, null=True, blank=True, on_delete=models.PROTECT)
    report = models.JSONField(default=dict)
