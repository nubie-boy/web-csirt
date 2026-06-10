from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.template.defaultfilters import slugify

from .models import Category, Post, PostInlineImage


class StaffAuthenticationForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise ValidationError("Akun ini tidak memiliki akses ke CMS.", code="not_staff")


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("title", "slug", "category", "image", "excerpt", "body", "published")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Judul artikel"}),
            "slug": forms.TextInput(attrs={"placeholder": "Otomatis dari judul jika dikosongkan"}),
            "excerpt": forms.Textarea(attrs={"rows": 4, "placeholder": "Ringkasan singkat untuk kartu artikel"}),
            "body": forms.HiddenInput(),
        }
        labels = {
            "image": "Gambar utama",
            "excerpt": "Ringkasan",
            "body": "Isi artikel",
            "published": "Terbitkan artikel",
        }
        help_texts = {
            "slug": "Gunakan huruf kecil, angka, dan tanda hubung. Kosongkan untuk membuat otomatis.",
            "image": "Ditampilkan di kartu artikel dan bagian atas halaman detail.",
        }

    def clean_slug(self):
        slug = self.cleaned_data.get("slug") or slugify(self.cleaned_data.get("title", ""))
        if not slug:
            raise forms.ValidationError("Slug tidak dapat dibuat dari judul ini.")
        duplicate = Post.objects.filter(slug=slug)
        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise forms.ValidationError("Slug ini sudah digunakan artikel lain.")
        return slug


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "slug")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Nama kategori"}),
            "slug": forms.TextInput(attrs={"placeholder": "Otomatis dari nama jika dikosongkan"}),
        }
        labels = {"name": "Nama", "slug": "Slug"}

    def clean_slug(self):
        slug = self.cleaned_data.get("slug") or slugify(self.cleaned_data.get("name", ""))
        if not slug:
            raise forms.ValidationError("Slug tidak dapat dibuat dari nama ini.")
        duplicate = Category.objects.filter(slug=slug)
        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise forms.ValidationError("Slug ini sudah digunakan kategori lain.")
        return slug


class PostInlineImageForm(forms.ModelForm):
    class Meta:
        model = PostInlineImage
        fields = ("image",)
