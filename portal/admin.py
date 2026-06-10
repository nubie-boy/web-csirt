from django.contrib import admin

from .models import (
    Category,
    FooterContact,
    Guidance,
    ImageProperty,
    Post,
    PostInlineImage,
    Profile,
    PublicFile,
    PublicKey,
    Service,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "author", "published", "published_at")
    list_filter = ("published", "category", "created_at")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("category", "author")
    date_hierarchy = "published_at"

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(PostInlineImage)
class PostInlineImageAdmin(admin.ModelAdmin):
    list_display = ("image", "uploaded_by", "created_at")
    list_filter = ("created_at",)
    autocomplete_fields = ("uploaded_by",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "link", "updated_at")
    search_fields = ("name", "content")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "updated_at")
    search_fields = ("name", "content")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Guidance)
class GuidanceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "size", "updated_at")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(PublicFile)
class PublicFileAdmin(admin.ModelAdmin):
    list_display = ("name", "file", "updated_at")
    search_fields = ("name",)


@admin.register(PublicKey)
class PublicKeyAdmin(admin.ModelAdmin):
    list_display = ("name", "file", "updated_at")
    search_fields = ("name",)


@admin.register(FooterContact)
class FooterContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "telephone", "updated_at")
    search_fields = ("name", "email", "address")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ImageProperty)
class ImagePropertyAdmin(admin.ModelAdmin):
    list_display = ("property", "name", "slug", "updated_at")
    list_filter = ("property",)
    search_fields = ("property", "name")
    prepopulated_fields = {"slug": ("name",)}
