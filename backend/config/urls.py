from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.core import seo
from apps.core.views import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/seo/robots.txt", seo.robots),
    path("api/seo/sitemap.xml", seo.sitemap),
    path("api/seo/page/", seo.page),
    path("api/seo/page/<path:path>", seo.page),
    path("api/support/", include("apps.core.urls")),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/kyc/", include("apps.kyc.urls")),
    path("api/campaigns/", include("apps.campaigns.urls")),
    path("api/contributions/", include("apps.contributions.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/backoffice/", include("apps.backoffice.urls")),
    path("api/messagerie/", include("apps.messaging.urls")),
    path("api/litiges/", include("apps.disputes.urls")),
    path("api/scoring/", include("apps.scoring.urls")),
    path("api/passeport/", include("apps.financial_passport.urls")),
    path("api/guichet/", include("apps.guichet.urls")),
    path("api/partenaires/", include("apps.partners.urls")),
    path("api/payments/", include("apps.payments.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
