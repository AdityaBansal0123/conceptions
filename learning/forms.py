from django import forms
from django.contrib.auth.forms import UserCreationForm
from accounts.models import User


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username',)


class AttemptForm(forms.Form):
    submission_token = forms.CharField(widget=forms.HiddenInput)
    answer = forms.CharField(label='Final answer', max_length=500, widget=forms.TextInput(attrs={'autocomplete': 'off'}))
    reasoning = forms.CharField(label='Your reasoning', max_length=3000, widget=forms.Textarea(attrs={'rows': 5}),
                               help_text='Explain why, separately from your final answer.')
