"""Référencement : robots.txt, sitemap.xml et balises propres à chaque page publique.

Le site est une application React : sans ceci, toutes les adresses renverraient le même
titre et la même description aux moteurs de recherche et aux aperçus WhatsApp/Facebook.
"""

import json
import logging
import re
import time
import urllib.request
from html import escape

from django.conf import settings
from django.http import HttpResponse

from apps.campaigns.models import Campaign

logger = logging.getLogger(__name__)

SITE_NAME = "Jappandale"
DEFAULT_IMAGE = "/logo-jappandale.jpeg"
PUBLIC_STATUSES = (Campaign.Status.PUBLIEE, Campaign.Status.CLOTUREE)
SHELL_TTL_SECONDS = 60

# Titres et descriptions à garder alignés avec frontend/src/lib/seo.ts.
STATIC_PAGES = {
    "/": (
        "Jappandale — Financement participatif au Sénégal",
        "Jappandale, plateforme de financement participatif au Sénégal : découvrez des projets "
        "locaux vérifiés, soutenez-les en ligne ou lancez votre propre campagne.",
    ),
    "/campagnes": (
        "Projets à financer au Sénégal — Jappandale",
        "Agriculture, artisanat, commerce, éducation : explorez les campagnes de financement "
        "participatif de porteurs de projets vérifiés au Sénégal.",
    ),
    "/a-propos": (
        "À propos de Jappandale — Financement participatif au Sénégal",
        "Jappandale connecte les porteurs de projets sénégalais à celles et ceux qui croient en "
        "leur potentiel. Découvrez notre mission et nos engagements.",
    ),
    "/confiance": (
        "Confiance et transparence — Jappandale",
        "Vérification d'identité, contrôle des campagnes, suivi des fonds : comment Jappandale "
        "protège les contributeurs et les porteurs de projets.",
    ),
    "/contact": (
        "Contact et assistance — Jappandale",
        "Une question sur une campagne, une contribution ou votre compte ? Contactez l'équipe "
        "Jappandale.",
    ),
    "/inscription": (
        "Créer un compte — Jappandale",
        "Rejoignez Jappandale comme porteur de projet, contributeur ou partenaire financier.",
    ),
    "/mentions-legales": ("Mentions légales — Jappandale", "Mentions légales de la plateforme Jappandale."),
    "/confidentialite": (
        "Politique de confidentialité — Jappandale",
        "Comment Jappandale collecte, utilise et protège vos données personnelles.",
    ),
    "/conditions": (
        "Conditions d'utilisation — Jappandale",
        "Conditions d'utilisation de la plateforme de financement participatif Jappandale.",
    ),
}

_shell_cache = {"html": "", "at": 0.0}


def _site(path=""):
    return f"{settings.FRONTEND_URL.rstrip('/')}{path}"


def _shell():
    """Page HTML compilée du frontend, servie par Caddy sur le réseau interne."""
    if not _shell_cache["html"] or time.monotonic() - _shell_cache["at"] > SHELL_TTL_SECONDS:
        with urllib.request.urlopen(settings.FRONTEND_SHELL_URL, timeout=3) as response:
            _shell_cache["html"] = response.read().decode()
        _shell_cache["at"] = time.monotonic()
    return _shell_cache["html"]


def _shorten(text, limit=160):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def _json_ld(data):
    # « < » échappé : un titre de campagne ne doit pas pouvoir fermer la balise script.
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def _render(*, title, description, path, image=DEFAULT_IMAGE, structured=None, status=200):
    head = [
        f"<title>{escape(title)}</title>",
        f'<meta name="description" content="{escape(description)}" />',
    ]
    if status == 200:
        url, image_url = _site(path), _site(image)
        head += [
            f'<link rel="canonical" href="{escape(url)}" />',
            f'<meta property="og:site_name" content="{SITE_NAME}" />',
            '<meta property="og:type" content="website" />',
            '<meta property="og:locale" content="fr_FR" />',
            f'<meta property="og:title" content="{escape(title)}" />',
            f'<meta property="og:description" content="{escape(description)}" />',
            f'<meta property="og:url" content="{escape(url)}" />',
            f'<meta property="og:image" content="{escape(image_url)}" />',
            '<meta name="twitter:card" content="summary_large_image" />',
        ]
    else:
        head.append('<meta name="robots" content="noindex" />')
    if structured:
        head.append(f'<script type="application/ld+json">{_json_ld(structured)}</script>')

    html = re.sub(r"<title>.*?</title>", "", _shell(), count=1, flags=re.S)
    html = re.sub(r'<meta\s+name="description".*?/?>', "", html, count=1, flags=re.S)
    html = html.replace("</head>", "\n    ".join(head) + "\n  </head>", 1)
    response = HttpResponse(html, status=status)
    response["Cache-Control"] = "no-cache"
    return response


def page(request, path=""):
    path = "/" + path.strip("/")
    if path in STATIC_PAGES:
        title, description = STATIC_PAGES[path]
        structured = None
        if path == "/":
            structured = {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "Organization",
                        "@id": _site("/#organisation"),
                        "name": SITE_NAME,
                        "url": _site("/"),
                        "logo": _site("/logo-mark.png"),
                        "areaServed": "SN",
                    },
                    {
                        "@type": "WebSite",
                        "name": SITE_NAME,
                        "url": _site("/"),
                        "inLanguage": "fr",
                        "publisher": {"@id": _site("/#organisation")},
                    },
                ],
            }
        return _render(title=title, description=description, path=path, structured=structured)

    match = re.fullmatch(r"/campagnes/([-\w]+)", path)
    campaign = match and Campaign.objects.filter(
        slug=match.group(1), status__in=PUBLIC_STATUSES
    ).first()
    if campaign:
        return _render(
            title=f"{campaign.title} — {SITE_NAME}",
            description=_shorten(campaign.summary or campaign.description),
            path=path,
            image=campaign.cover_image.url if campaign.cover_image else DEFAULT_IMAGE,
            structured={
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Campagnes", "item": _site("/campagnes")},
                    {"@type": "ListItem", "position": 2, "name": campaign.title, "item": _site(path)},
                ],
            },
        )
    return _render(
        title=f"Page introuvable — {SITE_NAME}",
        description="Cette page n'existe pas ou n'est plus disponible.",
        path=path,
        status=404,
    )


def robots(request):
    return HttpResponse(
        f"User-agent: *\nAllow: /\n\nSitemap: {_site('/sitemap.xml')}\n",
        content_type="text/plain; charset=utf-8",
    )


def sitemap(request):
    entries = [f"  <url><loc>{escape(_site(path))}</loc></url>" for path in STATIC_PAGES]
    entries += [
        f"  <url><loc>{escape(_site(f'/campagnes/{slug}'))}</loc>"
        f"<lastmod>{updated:%Y-%m-%d}</lastmod></url>"
        for slug, updated in Campaign.objects.filter(status__in=PUBLIC_STATUSES)
        .order_by("-updated_at")
        .values_list("slug", "updated_at")
    ]
    body = "\n".join(entries)
    return HttpResponse(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n',
        content_type="application/xml; charset=utf-8",
    )
