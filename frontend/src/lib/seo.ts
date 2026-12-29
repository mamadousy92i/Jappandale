interface PageMeta {
  title: string;
  description: string;
}

// Pages publiques : à garder alignées avec backend/apps/core/seo.py.
const publicPages: Record<string, PageMeta> = {
  "/": {
    title: "Jappandale — Financement participatif au Sénégal",
    description:
      "Jappandale, plateforme de financement participatif au Sénégal : découvrez des projets locaux vérifiés, soutenez-les en ligne ou lancez votre propre campagne.",
  },
  "/campagnes": {
    title: "Projets à financer au Sénégal — Jappandale",
    description:
      "Agriculture, artisanat, commerce, éducation : explorez les campagnes de financement participatif de porteurs de projets vérifiés au Sénégal.",
  },
  "/a-propos": {
    title: "À propos de Jappandale — Financement participatif au Sénégal",
    description:
      "Jappandale connecte les porteurs de projets sénégalais à celles et ceux qui croient en leur potentiel. Découvrez notre mission et nos engagements.",
  },
  "/confiance": {
    title: "Confiance et transparence — Jappandale",
    description:
      "Vérification d'identité, contrôle des campagnes, suivi des fonds : comment Jappandale protège les contributeurs et les porteurs de projets.",
  },
  "/contact": {
    title: "Contact et assistance — Jappandale",
    description:
      "Une question sur une campagne, une contribution ou votre compte ? Contactez l'équipe Jappandale.",
  },
  "/inscription": {
    title: "Créer un compte — Jappandale",
    description:
      "Rejoignez Jappandale comme porteur de projet, contributeur ou partenaire financier.",
  },
  "/mentions-legales": {
    title: "Mentions légales — Jappandale",
    description: "Mentions légales de la plateforme Jappandale.",
  },
  "/confidentialite": {
    title: "Politique de confidentialité — Jappandale",
    description: "Comment Jappandale collecte, utilise et protège vos données personnelles.",
  },
  "/conditions": {
    title: "Conditions d'utilisation — Jappandale",
    description:
      "Conditions d'utilisation de la plateforme de financement participatif Jappandale.",
  },
};

const privateTitles: [RegExp, string][] = [
  [/^\/campagnes\/nouvelle/, "Créer une campagne"],
  [/^\/administration/, "Administration"],
  [/^\/compte/, "Mon compte"],
  [/^\/connexion/, "Connexion"],
];

function applyMeta({ title, description }: PageMeta, pathname: string) {
  document.title = title;
  document
    .querySelector('meta[name="description"]')
    ?.setAttribute("content", description);
  let canonical = document.querySelector<HTMLLinkElement>('link[rel="canonical"]');
  if (!canonical) {
    canonical = document.createElement("link");
    canonical.rel = "canonical";
    document.head.append(canonical);
  }
  canonical.href = window.location.origin + pathname;
}

export function applyRouteMeta(pathname: string) {
  const path = pathname.replace(/\/+$/, "") || "/";
  // Une fiche campagne pose elle-même son titre dès qu'elle est chargée.
  if (/^\/campagnes\/(?!nouvelle$)[^/]+$/.test(path)) return;
  const label = privateTitles.find(([pattern]) => pattern.test(path))?.[1];
  applyMeta(
    publicPages[path] ?? {
      title: label ? `${label} — Jappandale` : "Jappandale",
      description: "Plateforme sénégalaise de financement participatif.",
    },
    path,
  );
}

export function applyCampaignMeta(campaign: { title: string; summary: string; slug: string }) {
  applyMeta(
    { title: `${campaign.title} — Jappandale`, description: campaign.summary },
    `/campagnes/${campaign.slug}`,
  );
}
