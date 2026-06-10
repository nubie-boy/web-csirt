from pathlib import Path

import bleach
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models
from django.template.defaultfilters import slugify
from django.urls import reverse
from django.utils import timezone


ALLOWED_HTML_TAGS = [
    "a",
    "b",
    "blockquote",
    "br",
    "code",
    "div",
    "em",
    "h2",
    "h3",
    "h4",
    "img",
    "li",
    "ol",
    "p",
    "pre",
    "strong",
    "ul",
]
ALLOWED_HTML_ATTRIBUTES = {
    "a": ["href", "title", "target", "rel"],
    "img": ["src", "alt"],
}


def validate_pdf(value):
    if Path(value.name).suffix.lower() != ".pdf":
        raise ValidationError("File harus berformat PDF.")


def validate_public_key(value):
    if Path(value.name).suffix.lower() not in {".asc", ".txt"}:
        raise ValidationError("Public key harus berformat ASC atau TXT.")


def clean_html(value):
    return bleach.clean(
        value or "",
        tags=ALLOWED_HTML_TAGS,
        attributes=ALLOWED_HTML_ATTRIBUTES,
        protocols=["http", "https", "mailto"],
        strip=True,
    )


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SluggedModel(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(SluggedModel):
    class Meta:
        db_table = "categories"
        ordering = ["name"]
        verbose_name_plural = "categories"


class PublishedPostManager(models.Manager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(published=True)
            .select_related("category", "author")
            .order_by("-published_at", "-created_at")
        )


class Post(TimeStampedModel):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="posts")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="posts",
    )
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    image = models.ImageField(upload_to="post-image/", blank=True, null=True)
    excerpt = models.TextField()
    body = models.TextField()
    published = models.BooleanField(default=False)
    published_at = models.DateTimeField(blank=True, null=True)

    objects = models.Manager()
    published_posts = PublishedPostManager()

    class Meta:
        db_table = "posts"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.published and not self.published_at:
            self.published_at = timezone.now()
        if not self.published:
            self.published_at = None
        self.body = clean_html(self.body)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("post_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class PostInlineImage(TimeStampedModel):
    image = models.ImageField(upload_to="post-inline/")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="post_inline_images",
    )

    class Meta:
        db_table = "post_inline_images"
        ordering = ["-created_at"]

    def __str__(self):
        return self.image.name


class Profile(SluggedModel):
    content = models.TextField()
    link = models.URLField(blank=True)

    class Meta:
        db_table = "profils"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.content = clean_html(self.content)
        super().save(*args, **kwargs)


class Service(SluggedModel):
    content = models.TextField()

    class Meta:
        db_table = "services"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.content = clean_html(self.content)
        super().save(*args, **kwargs)


class Guidance(SluggedModel):
    file = models.FileField(upload_to="uploads-guidances/", validators=[validate_pdf])
    size = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        db_table = "guidances"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if self.file:
            self.size = self.file.size
        super().save(*args, **kwargs)


class PublicFile(TimeStampedModel):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="uploads/", validators=[validate_pdf])

    class Meta:
        db_table = "files"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PublicKey(TimeStampedModel):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="public-key/", validators=[validate_public_key])

    class Meta:
        db_table = "keys"
        ordering = ["name"]

    def __str__(self):
        return self.name


class FooterContact(SluggedModel):
    address = models.TextField()
    telephone = models.CharField(max_length=255)
    email = models.EmailField()
    maps = models.TextField(blank=True)

    class Meta:
        db_table = "footers"
        ordering = ["name"]


class ImageProperty(SluggedModel):
    property = models.CharField(max_length=255)
    image = models.ImageField(upload_to="image-property/")

    class Meta:
        db_table = "image_properties"
        ordering = ["property", "name"]
        verbose_name_plural = "image properties"
