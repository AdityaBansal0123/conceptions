from django.contrib.auth import views as auth
from django.urls import path
from learning import views
from learning.lab_views import prompt_lab

urlpatterns = [
    path('', views.home, name='home'),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', auth.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth.LogoutView.as_view(), name='logout'),
    path('practice/', views.practice, name='practice'),
    path('attempts/<int:pk>/', views.result, name='result'),
    path('attempts/<int:pk>/follow-up/', views.followup, name='followup'),
    path('attempts/<int:pk>/retry/', views.retry, name='retry'),
    path('history/', views.history, name='history'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('progress/', views.progress, name='progress'),
    path('lab/', prompt_lab, name='prompt_lab'),
    path('demo/', views.demo_start, name='demo'),
    path('demo/reset/', views.demo_reset, name='demo_reset'),
    path('demo/practice/', views.practice, {'demo': True}, name='demo_practice'),
    path('demo/dashboard/', views.dashboard, {'demo': True}, name='demo_dashboard'),
    path('demo/progress/', views.progress, {'demo': True}, name='demo_progress'),
    path('demo/history/', views.history, {'demo': True}, name='demo_history'),
    path('demo/attempts/<int:pk>/', views.result, {'demo': True}, name='demo_result'),
    path('demo/attempts/<int:pk>/follow-up/', views.followup, {'demo': True}, name='demo_followup'),
    path('demo/attempts/<int:pk>/retry/', views.retry, {'demo': True}, name='demo_retry'),
]
