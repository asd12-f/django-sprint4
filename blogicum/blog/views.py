from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.timezone import now
from django.views.generic import DetailView
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, UserUpdateForm
from .models import Category, Comment, Post

User = get_user_model()


def filtered_select_posts(posts):
    return posts.select_related(
        'author', 'category', 'location'
    ).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def paginate_posts(request, post_list):  # общий хелпер пагинации по 10 постов
    paginator = Paginator(post_list, POSTS_BY_PAGE)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


class OnlyAuthorMixin(UserPassesTestMixin):  # защита: править/удалять может только автор
    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        obj = self.get_object()
        post_id = obj.post_id if isinstance(obj, Comment) else obj.id
        return redirect('blog:post_detail', post_id=post_id)


def index(request):
    post_list = filtered_select_posts(Post.objects)
    page_obj = paginate_posts(request, post_list)
    return render(request, 'blog/index.html', {'page_obj': page_obj})

def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    is_hidden = (  # отложенный или снятый пост доступен только автору
        not post.is_published
        or post.pub_date > now()
        or post.category is None
        or not post.category.is_published
    )
    if is_hidden and request.user != post.author:
        return render(request, 'pages/404.html', status=404)

    context = {
        'post': post,
        'form': CommentForm(),  # форма комментария под постом
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = filtered_select_posts(category.posts)
    page_obj = paginate_posts(request, post_list)
    return render(request, 'blog/category.html', {
        'page_obj': page_obj,
        'category': category,
    })


class ProfileDetailView(DetailView):  # страница пользователя
    model = User
    template_name = 'blog/profile.html'
    context_object_name = 'profile'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user == self.object:  # автору видны все его посты, включая скрытые и отложенные
            posts = Post.objects.filter(author=self.object).select_related(
                'author', 'category', 'location'
            )
        else:
            posts = filtered_select_posts(Post.objects.filter(author=self.object))
        context['page_obj'] = paginate_posts(self.request, posts)
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):  # редактирование своего профиля
    model = User
    form_class = UserUpdateForm
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse('blog:profile', kwargs={'username': self.request.user.username})


class PostCreateView(LoginRequiredMixin, CreateView):  # создание поста (только авторизованные)
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user  # автор ставится автоматически
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:profile', kwargs={'username': self.request.user.username})


class PostUpdateView(OnlyAuthorMixin, UpdateView):  # редактирование поста только автором
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.id})


class PostDeleteView(OnlyAuthorMixin, DeleteView):  # удаление поста с подтверждением в blog/create.html
    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)  # шаблон ожидает form.instance
        return context

    def get_success_url(self):
        return reverse_lazy('blog:profile', kwargs={'username': self.request.user.username})


@login_required
def add_comment(request, post_id):  # добавление комментария к посту
    post = get_object_or_404(Post, id=post_id)
    is_hidden = (
        not post.is_published
        or post.pub_date > now()
        or post.category is None
        or not post.category.is_published
    )
    if is_hidden and request.user != post.author:
        return render(request, 'pages/404.html', status=404)

    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)

    comments = post.comments.select_related('author')
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': comments,
    })


class CommentUpdateView(OnlyAuthorMixin, UpdateView):  # редактирование коммента только автором
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Comment,
            id=self.kwargs['comment_id'],
            post_id=self.kwargs['post_id'],
        )

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.post_id})


class CommentDeleteView(OnlyAuthorMixin, DeleteView):  # удаление коммента только автором
    model = Comment
    template_name = 'blog/comment.html'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Comment,
            id=self.kwargs['comment_id'],
            post_id=self.kwargs['post_id'],
        )

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.post_id})
