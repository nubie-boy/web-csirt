from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("artikel/", views.post_list, name="post_list"),
    path("artikel/kategori/<slug:slug>/", views.post_list, name="post_by_category"),
    path("artikel/<slug:slug>/", views.post_detail, name="post_detail"),
    path("profil/", views.profile_page, name="profile"),
    path("layanan/", views.services_page, name="services"),
    path("panduan/", views.guidance_page, name="guidance"),
    path("kontak/", views.contact_page, name="contact"),
]
