from django.urls import path

from .views import (
    CommentDeleteView, CommentUpdateView,
    PostCreateView, PostDeleteView, PostUpdateView,
    ProfileDetailView, ProfileUpdateView,
    add_comment, category_posts, index, post_detail,
)

app_name = 'blog'

urlpatterns = [
    path('', index, name='index'),
    path('posts/create/', PostCreateView.as_view(), name='create_post'),  # создание поста
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('posts/<int:post_id>/edit/', PostUpdateView.as_view(), name='edit_post'),  # редактирование поста
    path('posts/<int:post_id>/delete/', PostDeleteView.as_view(), name='delete_post'),  # удаление поста
    path('posts/<int:post_id>/comment/', add_comment, name='add_comment'),  # добавление коммента
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        CommentUpdateView.as_view(),
        name='edit_comment',
    ),  # редактирование коммента
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        CommentDeleteView.as_view(),
        name='delete_comment',
    ),  # удаление коммента
    path('category/<slug:category_slug>/', category_posts, name='category_posts'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='edit_profile'),  # правка профиля (выше username)
    path('profile/<str:username>/', ProfileDetailView.as_view(), name='profile'),  # страница пользователя
]
