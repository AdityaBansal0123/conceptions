"""Provider routing shared by web assessments and benchmark commands."""
from django.conf import settings
from .gemini import digest, prompt_text, GENERATION, LiveUnavailable

def model_id():
    return settings.GROQ_MODEL if settings.CONCEPTLENS_PROVIDER == 'groq' else settings.GEMINI_MODEL

def availability(model):
    if settings.CONCEPTLENS_PROVIDER == 'gemini':
        from .gemini import availability as check
        return check(model)
    if settings.CONCEPTLENS_PROVIDER != 'groq':
        return 'unsupported_provider'
    if not settings.GROQ_API_KEY or not model:
        return 'credentials_or_model_missing'
    return '' if settings.CONCEPTLENS_LIVE_CALL_BUDGET > 0 else 'call_budget_not_approved'

def evaluate_live(*args, provider=None, **kwargs):
    chosen = provider or settings.CONCEPTLENS_PROVIDER
    if chosen == 'groq':
        from .groq import evaluate_live as evaluate
    elif chosen == 'gemini':
        from .gemini import evaluate_live as evaluate
    else:
        raise LiveUnavailable('unsupported_provider')
    return evaluate(*args, **kwargs)
