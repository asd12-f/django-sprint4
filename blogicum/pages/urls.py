from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    # Заменяем views.about на views.AboutView.as_view()
    path('about/', views.AboutView.as_view(), name='about'),
    
    # Заменяем views.rules на views.RulesView.as_view()
    path('rules/', views.RulesView.as_view(), name='rules'),
]