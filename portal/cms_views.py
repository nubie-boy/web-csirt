from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import ProtectedError, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, PostForm, PostInlineImageForm
from .models import Category, Post


@staff_member_required(login_url="cms:login")
def dashboard(request):
    context = {
        "post_count": Post.objects.count(),
        "published_count": Post.objects.filter(published=True).count(),
        "draft_count": Post.objects.filter(published=False).count(),
        "category_count": Category.objects.count(),
        "recent_posts": Post.objects.select_related("category", "author")[:5],
    }
    return render(request, "cms/dashboard.html", context)


@staff_member_required(login_url="cms:login")
def post_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    posts = Post.objects.select_related("category", "author")

    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(excerpt__icontains=query)
            | Q(category__name__icontains=query)
        )
    if status == "published":
        posts = posts.filter(published=True)
    elif status == "draft":
        posts = posts.filter(published=False)

    return render(
        request,
        "cms/post_list.html",
        {"posts": posts, "query": query, "status": status},
    )


@staff_member_required(login_url="cms:login")
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Artikel berhasil dibuat.")
        return redirect("cms:post_edit", pk=post.pk)
    return render(request, "cms/post_form.html", {"form": form, "page_title": "Tulis Artikel"})


@staff_member_required(login_url="cms:login")
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perubahan artikel berhasil disimpan.")
        return redirect("cms:post_edit", pk=post.pk)
    return render(
        request,
        "cms/post_form.html",
        {"form": form, "post": post, "page_title": "Edit Artikel"},
    )


@staff_member_required(login_url="cms:login")
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Artikel berhasil dihapus.")
        return redirect("cms:post_list")
    return render(request, "cms/confirm_delete.html", {"object": post, "kind": "artikel"})


@staff_member_required(login_url="cms:login")
def inline_image_upload(request):
    if request.method != "POST":
        return JsonResponse({"error": "Metode request tidak didukung."}, status=405)
    form = PostInlineImageForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": "Pilih file gambar yang valid."}, status=400)
    image = form.save(commit=False)
    image.uploaded_by = request.user
    image.save()
    return JsonResponse({"url": image.image.url})


@staff_member_required(login_url="cms:login")
def category_list(request):
    return render(request, "cms/category_list.html", {"categories": Category.objects.all()})


@staff_member_required(login_url="cms:login")
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Kategori berhasil dibuat.")
        return redirect("cms:category_list")
    return render(request, "cms/category_form.html", {"form": form, "page_title": "Tambah Kategori"})


@staff_member_required(login_url="cms:login")
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Kategori berhasil diperbarui.")
        return redirect("cms:category_list")
    return render(
        request,
        "cms/category_form.html",
        {"form": form, "category": category, "page_title": "Edit Kategori"},
    )


@staff_member_required(login_url="cms:login")
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        try:
            category.delete()
        except ProtectedError:
            messages.error(request, "Kategori masih digunakan oleh artikel dan tidak dapat dihapus.")
        else:
            messages.success(request, "Kategori berhasil dihapus.")
        return redirect("cms:category_list")
    return render(request, "cms/confirm_delete.html", {"object": category, "kind": "kategori"})
