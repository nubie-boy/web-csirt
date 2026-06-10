from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.template.defaultfilters import slugify
from django.utils import timezone


def seed(apps, schema_editor):
    user_app, user_model = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(user_app, user_model)
    Category = apps.get_model("portal", "Category")
    Post = apps.get_model("portal", "Post")
    Profile = apps.get_model("portal", "Profile")
    Service = apps.get_model("portal", "Service")
    FooterContact = apps.get_model("portal", "FooterContact")

    categories = [
        "Peringatan Keamanan",
        "Berita Keamanan Siber",
        "Pengetahuan Siber",
        "Tips & Trik",
    ]
    category_map = {}
    for name in categories:
        category, _ = Category.objects.get_or_create(
            slug=slugify(name),
            defaults={"name": name},
        )
        category_map[name] = category

    author, created = User.objects.get_or_create(
        username="redaksi_csirt",
        defaults={
            "email": "redaksi@example.go.id",
            "first_name": "Redaksi",
            "last_name": "CSIRT",
            "is_staff": True,
            "password": make_password(None),
        },
    )

    Profile.objects.get_or_create(
        slug="banjarmasin-csirt",
        defaults={
            "name": "BANJARMASIN-CSIRT",
            "content": "<p>BANJARMASIN-CSIRT adalah tim koordinasi penanganan insiden keamanan siber yang menyediakan informasi, peringatan, panduan, dan layanan respons insiden untuk lingkungan organisasi.</p>",
            "link": "https://bssn.go.id",
        },
    )

    services = [
        (
            "Layanan Reaktif",
            "<p>Koordinasi penanganan insiden, analisis awal, dan rekomendasi mitigasi terhadap gangguan keamanan siber.</p>",
        ),
        (
            "Layanan Proaktif",
            "<p>Penyebaran peringatan keamanan, advisori kerentanan, dan edukasi pencegahan insiden.</p>",
        ),
        (
            "Peningkatan Kualitas Keamanan",
            "<p>Penyediaan panduan, kampanye kesadaran keamanan, dan dukungan peningkatan tata kelola keamanan informasi.</p>",
        ),
    ]
    for name, content in services:
        Service.objects.get_or_create(slug=slugify(name), defaults={"name": name, "content": content})

    FooterContact.objects.get_or_create(
        slug="kontak-utama",
        defaults={
            "name": "Kontak Utama",
            "address": "Jl. Contoh Pemerintah Kota, Banjarmasin, Kalimantan Selatan",
            "telephone": "(0511) 000000",
            "email": "csirt@example.go.id",
            "maps": "",
        },
    )

    now = timezone.now()
    posts = [
        (
            "Langkah Awal Menghadapi Indikasi Phishing",
            "Kenali tanda-tanda phishing dan lakukan langkah mitigasi awal sebelum kredensial organisasi disalahgunakan.",
            "<p>Phishing masih menjadi salah satu pintu masuk insiden paling umum. Periksa alamat pengirim, hindari membuka tautan mencurigakan, dan segera laporkan email yang meminta kredensial atau data sensitif.</p>",
            "Tips & Trik",
        ),
        (
            "Pentingnya Pembaruan Sistem Secara Berkala",
            "Patch keamanan membantu menutup celah yang sudah diketahui dan mengurangi risiko eksploitasi.",
            "<p>Pastikan sistem operasi, aplikasi, plugin, dan perangkat jaringan mendapatkan pembaruan berkala. Prioritaskan pembaruan untuk kerentanan kritis dan layanan yang terpapar internet.</p>",
            "Pengetahuan Siber",
        ),
        (
            "Waspada Serangan Ransomware pada Layanan Publik",
            "Ransomware dapat mengganggu ketersediaan layanan dan memerlukan kesiapan backup serta respons insiden.",
            "<p>Organisasi perlu memastikan backup terpisah, segmentasi jaringan, pemantauan endpoint, dan prosedur eskalasi insiden berjalan dengan baik.</p>",
            "Peringatan Keamanan",
        ),
    ]
    for title, excerpt, body, category_name in posts:
        Post.objects.get_or_create(
            slug=slugify(title),
            defaults={
                "title": title,
                "excerpt": excerpt,
                "body": body,
                "category": category_map[category_name],
                "author": author,
                "published": True,
                "published_at": now,
            },
        )


def unseed(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
