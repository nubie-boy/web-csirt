from django.contrib.auth import views as auth_views
from django.urls import path

from . import cms_views
from .forms import StaffAuthenticationForm


app_name = "cms"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            authentication_form=StaffAuthenticationForm,
            template_name="cms/login.html",
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", cms_views.dashboard, name="dashboard"),
    path("artikel/", cms_views.post_list, name="post_list"),
    path("artikel/tambah/", cms_views.post_create, name="post_create"),
    path("artikel/<int:pk>/edit/", cms_views.post_edit, name="post_edit"),
    path("artikel/<int:pk>/hapus/", cms_views.post_delete, name="post_delete"),
    path("artikel/upload-gambar/", cms_views.inline_image_upload, name="inline_image_upload"),
    path("kategori/", cms_views.category_list, name="category_list"),
    path("kategori/tambah/", cms_views.category_create, name="category_create"),
    path("kategori/<int:pk>/edit/", cms_views.category_edit, name="category_edit"),
    path("kategori/<int:pk>/hapus/", cms_views.category_delete, name="category_delete"),
]
