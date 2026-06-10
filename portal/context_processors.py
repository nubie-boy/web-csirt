from .models import FooterContact, PublicKey


def site_settings(request):
    contact = FooterContact.objects.first()
    public_key = PublicKey.objects.first()
    return {
        "footer_contact": contact,
        "footer_public_key": public_key,
    }
