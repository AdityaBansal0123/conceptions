from ai.provider import model_id as live_model_id
import uuid
from functools import wraps
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core import signing
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, HttpResponseForbidden, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_http_methods
from .forms import AttemptForm, SignupForm
from .models import Attempt, Question, DemoSession
from .progress import progress_context
from .services import evaluate_attempt
from .demo_content import WRONG, SOUND, FOLLOWUP_SOUND


def home(request):
    return render(request, 'home.html')


def flow_access(view):
    @wraps(view)
    def wrapped(request, *args, demo=False, **kwargs):
        if demo:
            if not settings.CONCEPTLENS_ENABLE_LEGACY_DEMO:
                raise Http404
            session_id = request.session.get('conceptlens_demo')
            request.demo_session = DemoSession.objects.filter(pk=session_id).first() if session_id else None
            if not request.demo_session:
                if 'pk' in kwargs:
                    raise Http404
                return redirect('demo')
        elif not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        return view(request, *args, demo=demo, **kwargs)
    return wrapped


def owned_attempts(request, demo=False):
    if demo:
        return Attempt.objects.filter(demo_session=request.demo_session, student__isnull=True)
    return Attempt.objects.filter(student=request.user, demo_session__isnull=True)


@require_http_methods(['GET', 'POST'])
def demo_start(request):
    if not settings.CONCEPTLENS_ENABLE_LEGACY_DEMO:
        raise Http404
    if request.method == 'POST':
        if not Question.objects.filter(slug='accuracy-v2').exists():
            return render(request, 'learning/unavailable.html', status=503)
        if not DemoSession.objects.filter(pk=request.session.get('conceptlens_demo')).exists():
            session = DemoSession.objects.create()
            request.session['conceptlens_demo'] = str(session.pk)
        return redirect('demo_practice')
    return render(request, 'learning/demo.html')


@require_POST
def demo_reset(request):
    if not settings.CONCEPTLENS_ENABLE_LEGACY_DEMO:
        raise Http404
    session_id = request.session.pop('conceptlens_demo', None)
    if session_id:
        DemoSession.objects.filter(pk=session_id).delete()
    return redirect('demo')


@require_http_methods(['GET', 'POST'])
def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'registration/signup.html', {'form': form})


def question_page(request, question, parent=None, demo=False):
    context_key = {'user': None if demo else request.user.pk, 'demo': str(request.demo_session.pk) if demo else None,
                   'question': question.pk, 'parent': parent.pk if parent else None}
    provider = parent.provider if parent else settings.CONCEPTLENS_PROVIDER
    mode = parent.evaluation_mode if parent else settings.CONCEPTLENS_EVALUATOR
    version = parent.prompt_version if parent else settings.CONCEPTLENS_PROMPT_VERSION
    model_id = parent.model_id if parent else live_model_id()
    if demo:
        mode, version, model_id = 'offline', 'v1', ''
    token = signing.dumps({**context_key, 'provider': provider, 'mode': mode, 'version': version, 'model': model_id, 'nonce': str(uuid.uuid4())}, salt='assessment')
    initial = {'submission_token': token}
    if demo and not parent:
        initial.update(answer='Yes', reasoning=WRONG + '.')
    form = AttemptForm(request.POST if request.method == 'POST' else None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        try:
            data = signing.loads(form.cleaned_data['submission_token'], salt='assessment')
            if any(data.get(key) != value for key, value in context_key.items()):
                raise signing.BadSignature('Wrong assessment context')
            nonce = uuid.UUID(data['nonce'])
        except (signing.BadSignature, ValueError, KeyError, TypeError):
            return HttpResponseBadRequest('Invalid submission token. Reopen the practice page.')
        # A unique token handles double-click/replay; one-to-one parent handles multiple follow-up tabs.
        lookup = {'parent': parent} if parent else {'submission_token': nonce}
        if demo and owned_attempts(request, True).count() >= 20 and not Attempt.objects.filter(**lookup).exists():
            return HttpResponseForbidden('Demo limit reached. Use Reset demo to start a fresh isolated session.')
        attempt, created = Attempt.objects.get_or_create(**lookup, defaults={
            'student': None if demo else request.user, 'demo_session': request.demo_session if demo else None,
            'question': question, 'answer': form.cleaned_data['answer'],
            'provider': data.get('provider', 'gemini'), 'evaluation_mode': 'offline' if demo else data['mode'], 'prompt_version': data['version'], 'model_id': '' if demo else data['model'],
            'reasoning': form.cleaned_data['reasoning'], **({'submission_token': nonce} if parent else {})})
        if not owned_attempts(request, demo).filter(pk=attempt.pk).exists():
            return HttpResponseBadRequest('Invalid submission.')
        if created:
            evaluate_attempt(attempt)
        return redirect('demo_result' if demo else 'result', pk=attempt.pk)
    example_reasoning = question.rubric['reasoning_examples'][0]['accepted'][0] if parent else FOLLOWUP_SOUND
    return render(request, 'learning/question.html', {'form': form, 'question': question, 'parent': parent, 'evaluation_mode': mode, 'live_provider_label': provider.title(),
                                                     'wrong': WRONG, 'sound': SOUND, 'followup_sound': example_reasoning})


@flow_access
@require_http_methods(['GET', 'POST'])
def practice(request, demo=False):
    question = Question.objects.filter(slug__in=['accuracy-v1', 'accuracy-v2']).order_by('-slug').first()
    if not question:
        return render(request, 'learning/unavailable.html', status=503)
    return question_page(request, question, demo=demo)


@flow_access
@require_http_methods(['GET', 'POST'])
def followup(request, pk, demo=False):
    parent = get_object_or_404(owned_attempts(request, demo).select_related('question__followup'), pk=pk,
                               parent__isnull=True, status='complete', question__followup__isnull=False)
    existing = Attempt.objects.filter(parent=parent).first()
    if existing:
        return redirect('demo_result' if demo else 'result', pk=existing.pk)
    return question_page(request, parent.question.followup, parent, demo=demo)


@flow_access
def result(request, pk, demo=False):
    attempt = get_object_or_404(owned_attempts(request, demo).select_related('question', 'evaluation__misconception'), pk=pk)
    return render(request, 'learning/result.html', {'attempt': attempt})


@flow_access
@require_POST
def retry(request, pk, demo=False):
    attempt = get_object_or_404(owned_attempts(request, demo), pk=pk)
    if attempt.status != 'complete':
        evaluate_attempt(attempt)
    return redirect('demo_result' if demo else 'result', pk=pk)


@flow_access
def history(request, demo=False):
    attempts = owned_attempts(request, demo).select_related('question', 'evaluation')
    return render(request, 'learning/history.html', {'page': Paginator(attempts, 20).get_page(request.GET.get('page'))})


@flow_access
def progress(request, demo=False):
    return render(request, 'learning/progress.html', progress_context(owned_attempts(request, demo), demo))


@flow_access
def dashboard(request, demo=False):
    return render(request, 'learning/dashboard.html', progress_context(owned_attempts(request, demo), demo))
