from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.forms import UserCreationForm
from django.urls import include, path, reverse_lazy
from django.views.generic.edit import CreateView

handler403 = 'pages.views.csrf_failure'  # своя страница 403
handler404 = 'pages.views.page_not_found'  # своя страница 404
handler500 = 'pages.views.server_error'  # своя страница 500

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),  # вход, выход, смена/сброс пароля
    path(
        'auth/registration/',
        CreateView.as_view(
            template_name='registration/registration_form.html',
            form_class=UserCreationForm,
            success_url=reverse_lazy('blog:index'),
        ),
        name='registration',
    ),  # регистрация нового пользователя
    path('pages/', include('pages.urls', namespace='pages')),
    path('', include('blog.urls', namespace='blog')),
]

if settings.DEBUG:  # раздача загруженных картинок при разработке
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
