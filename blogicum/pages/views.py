from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):  # статичная страница «О проекте» через CBV
    template_name = 'pages/about.html'


class RulesView(TemplateView):  # статичная страница «Правила» через CBV
    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):  # страница ошибки CSRF 403
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):  # страница 404
    return render(request, 'pages/404.html', status=404)


def server_error(request):  # страница 500
    return render(request, 'pages/500.html', status=500)
