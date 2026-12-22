from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Count

from core.constants import POSTS_BY_PAGE
from .models import Category, Comment, Location, Post, User

admin.site.unregister(User)


@admin.action(description='Опубликовать выбранные записи')
def make_published(modeladmin, request, queryset):
    queryset.update(is_published=True)


@admin.action(description='Снять с публикации выбранные записи')
def make_unpublished(modeladmin, request, queryset):
    queryset.update(is_published=False)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'id', 'username', 'email', 'first_name',
        'last_name', 'is_staff', 'posts_count',
    )

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(_posts_count=Count('posts'))

    @admin.display(
        description='Постов у пользователя',
        ordering='_posts_count',
    )
    def posts_count(self, obj):
        return obj._posts_count


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    search_fields = ('text',)
    list_per_page = POSTS_BY_PAGE
    list_display = (
        'id', 'title', 'author', 'text', 'category',
        'pub_date', 'location', 'is_published', 'created_at',
    )
    list_display_links = ('title',)
    list_editable = ('category', 'is_published', 'location')
    list_filter = ('created_at',)
    actions = (make_published, make_unpublished)
    empty_value_display = '-пусто-'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('title',)
    list_display = (
        'pk', 'title', 'description', 'slug',
        'is_published', 'created_at',
    )
    list_editable = ('slug', 'is_published')
    list_filter = ('created_at',)
    actions = (make_published, make_unpublished)
    empty_value_display = '-пусто-'


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('created_at',)
    actions = (make_published, make_unpublished)
    empty_value_display = '-пусто-'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('text', 'author', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('text', 'author__username')