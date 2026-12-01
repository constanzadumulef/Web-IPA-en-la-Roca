from .models import SiteContent


def site_content(request):
    content = SiteContent.objects.first()
    return {"site_content": content if content else SiteContent(pk=1)}

