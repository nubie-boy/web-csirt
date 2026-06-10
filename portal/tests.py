import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Category, Post, PostInlineImage


TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class CmsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="editor",
            password="secret123",
            is_staff=True,
        )
        self.category = Category.objects.create(name="Advisori", slug="advisori")

    def test_dashboard_requires_staff_login(self):
        response = self.client.get(reverse("cms:dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('cms:login')}?next={reverse('cms:dashboard')}",
        )

    def test_staff_can_create_post(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("cms:post_create"),
            {
                "title": "Patch Penting",
                "slug": "",
                "category": self.category.pk,
                "excerpt": "Segera lakukan pembaruan.",
                "body": "<p>Pasang patch hari ini.</p>",
                "published": "on",
            },
        )

        post = Post.objects.get(slug="patch-penting")
        self.assertRedirects(response, reverse("cms:post_edit", kwargs={"pk": post.pk}))
        self.assertEqual(post.slug, "patch-penting")
        self.assertTrue(post.published)

    def test_post_sanitizer_keeps_safe_inline_image(self):
        post = Post.objects.create(
            author=self.staff,
            category=self.category,
            title="Contoh",
            excerpt="Contoh artikel",
            body='<p>Teks</p><img src="/media/post-inline/example.png" alt="Contoh" onerror="alert(1)"><script>alert(1)</script>',
        )

        self.assertIn('<img src="/media/post-inline/example.png" alt="Contoh">', post.body)
        self.assertNotIn("onerror", post.body)
        self.assertNotIn("<script>", post.body)

    def test_staff_can_upload_inline_image(self):
        self.client.force_login(self.staff)
        image = SimpleUploadedFile(
            "pixel.gif",
            bytes.fromhex("47494638396101000100800000ffffff00000021f90401000000002c00000000010001000002024401003b"),
            content_type="image/gif",
        )

        response = self.client.post(reverse("cms:inline_image_upload"), {"image": image})

        self.assertEqual(response.status_code, 200)
        self.assertIn("/media/post-inline/", response.json()["url"])
        self.assertEqual(PostInlineImage.objects.count(), 1)
