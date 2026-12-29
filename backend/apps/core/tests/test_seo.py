from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.campaigns.models import Campaign
from apps.core import seo

SHELL = """<!doctype html><html lang="fr"><head>
<meta
      name="description"
      content="ancienne" />
<title>Ancien</title></head><body><div id="root"></div></body></html>"""


@pytest.fixture(autouse=True)
def shell(monkeypatch, settings):
    settings.FRONTEND_URL = "https://exemple.sn"
    monkeypatch.setattr(seo, "_shell", lambda: SHELL)


def campagne(**extra):
    owner = get_user_model().objects.create_user("p@test.sn", "x", role="PORTEUR")
    values = {
        "title": "Puits de Thiès",
        "summary": "Creuser un puits.",
        "description": "Détail",
        "goal_amount": 100_000,
        "category": Campaign.Category.AGRICULTURE,
        "deadline": timezone.localdate() + timedelta(days=9),
        "status": Campaign.Status.PUBLIEE,
        **extra,
    }
    return Campaign.objects.create(owner=owner, **values)


def test_accueil(client):
    html = client.get("/api/seo/page/").content.decode()
    assert "Ancien<" not in html and "ancienne" not in html
    assert html.count("<title>") == 1
    assert '<link rel="canonical" href="https://exemple.sn/" />' in html
    assert '<div id="root">' in html


@pytest.mark.django_db
def test_campagne_publique_a_ses_propres_balises(client):
    c = campagne()
    response = client.get(f"/api/seo/page/campagnes/{c.slug}")
    html = response.content.decode()
    assert response.status_code == 200
    assert "<title>Puits de Thiès — Jappandale</title>" in html
    assert 'content="Creuser un puits."' in html
    assert f"https://exemple.sn/campagnes/{c.slug}" in html


@pytest.mark.django_db
def test_titre_malveillant_echappe(client):
    c = campagne(title="</script><script>alert(1)</script>", summary='"><img src=x>')
    html = client.get(f"/api/seo/page/campagnes/{c.slug}").content.decode()
    assert "<script>alert" not in html
    assert "<img" not in html


@pytest.mark.django_db
@pytest.mark.parametrize("status", ["BROUILLON", "EN_MODERATION", "REJETEE", "SUSPENDUE"])
def test_campagne_non_publique_introuvable(client, status):
    c = campagne(status=status)
    response = client.get(f"/api/seo/page/campagnes/{c.slug}")
    assert response.status_code == 404
    assert "Puits" not in response.content.decode()
    assert c.slug not in client.get("/api/seo/sitemap.xml").content.decode()


@pytest.mark.django_db
def test_page_inconnue_404_noindex(client):
    response = client.get("/api/seo/page/nimporte-quoi")
    assert response.status_code == 404
    assert "noindex" in response.content.decode()


@pytest.mark.django_db
def test_robots_et_sitemap(client):
    c = campagne()
    assert "Sitemap: https://exemple.sn/sitemap.xml" in client.get("/api/seo/robots.txt").content.decode()
    xml = client.get("/api/seo/sitemap.xml").content.decode()
    assert f"<loc>https://exemple.sn/campagnes/{c.slug}</loc>" in xml
    assert "<loc>https://exemple.sn/a-propos</loc>" in xml
