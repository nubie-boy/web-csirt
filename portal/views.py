from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import (
    Category,
    FooterContact,
    Guidance,
    ImageProperty,
    Post,
    Profile,
    PublicFile,
    PublicKey,
    Service,
)


def base_context():
    return {
        "site_name": settings.SITE_NAME,
        "helpdesk_url": settings.HELPDESK_URL,
        "categories": Category.objects.all(),
    }


def home(request):
    context = base_context()
    context.update(
        {
            "profile": Profile.objects.first(),
            "services": Service.objects.all()[:3],
            "latest_posts": Post.published_posts.all()[:6],
            "latest_article": Post.published_posts.first(),
            "guidances": Guidance.objects.all()[:4],
            "banner": ImageProperty.objects.filter(property__iexact="Banner").first(),
        }
    )
    return render(request, "portal/home.html", context)


def post_list(request, slug=None):
    query = request.GET.get("q", "").strip()
    selected_category = None
    posts = Post.published_posts.all()

    if slug:
        selected_category = get_object_or_404(Category, slug=slug)
        posts = posts.filter(category=selected_category)

    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(excerpt__icontains=query)
            | Q(body__icontains=query)
        )

    paginator = Paginator(posts, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = base_context()
    context.update(
        {
            "page_obj": page_obj,
            "query": query,
            "selected_category": selected_category,
            "latest_posts": Post.published_posts.all()[:5],
        }
    )
    return render(request, "portal/post_list.html", context)


def post_detail(request, slug):
    post = get_object_or_404(Post.published_posts, slug=slug)
    related_posts = (
        Post.published_posts.filter(category=post.category)
        .exclude(pk=post.pk)[:3]
    )
    context = base_context()
    context.update({"post": post, "related_posts": related_posts})
    return render(request, "portal/post_detail.html", context)


def profile_page(request):
    context = base_context()
    context.update(
        {
            "profile": Profile.objects.first(),
            "public_files": PublicFile.objects.all(),
            "public_keys": PublicKey.objects.all(),
        }
    )
    return render(request, "portal/profile.html", context)


def services_page(request):
    context = base_context()
    context.update({"services": Service.objects.all()})
    return render(request, "portal/services.html", context)


def guidance_page(request):
    context = base_context()
    context.update({"guidances": Guidance.objects.all()})
    return render(request, "portal/guidance.html", context)


def contact_page(request):
    context = base_context()
    context.update(
        {
            "contact": FooterContact.objects.first(),
            "public_keys": PublicKey.objects.all(),
        }
    )
    return render(request, "portal/contact.html", context)
