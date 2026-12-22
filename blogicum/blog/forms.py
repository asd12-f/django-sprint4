from datetime import timedelta, timezone as dt_timezone

from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Comment, Post

User = get_user_model()


class PostForm(forms.ModelForm):  # форма создания и редактирования поста
    class Meta:
        model = Post
        fields = (
            'title', 'text', 'image', 'category',
            'location', 'pub_date', 'is_published',
        )
        widgets = {
            'text': forms.Textarea(attrs={'rows': 5}),
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }
        input_formats = {
            'pub_date': ['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S'],
        }

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')
        if pub_date is None:
            return pub_date

        # Время из datetime-local приходит naive.
        # Трактуем его как локальное (Саратов, UTC+4).
        if timezone.is_naive(pub_date):
            pub_date = pub_date.replace(
                tzinfo=dt_timezone(timedelta(hours=4))
            )

        # Переводим в UTC для хранения в БД.
        pub_date = pub_date.astimezone(dt_timezone.utc)

        # Запрет публикации в прошлом.
        # Разрешаем "сейчас" с небольшим допуском (1 минута).
        if pub_date < timezone.now() - timedelta(minutes=1):
            raise forms.ValidationError(
                'Нельзя опубликовать пост в прошлом. '
                'Укажите текущее или будущее время.'
            )

        return pub_date


class CommentForm(forms.ModelForm):  # форма добавления и правки комментария
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }


class UserUpdateForm(forms.ModelForm):  # форма правки профиля
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
