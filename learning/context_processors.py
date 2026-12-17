from django.conf import settings


def evaluation_settings(request):
    demo = request.path.startswith('/demo/')
    prefix = 'demo_' if demo else ''
    return {'live_provider_label': settings.CONCEPTLENS_PROVIDER.title(), 'default_evaluation_mode': 'offline' if demo else settings.CONCEPTLENS_EVALUATOR, 'is_demo': demo,
            **{name + '_route': prefix + name for name in ('practice', 'result', 'followup', 'retry', 'history', 'progress', 'dashboard')}}
