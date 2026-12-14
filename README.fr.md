<p align="center">
 <img src="assets/readme-banner.png" alt="Silex le lynx et Rivet l’automate examinent un indice cuivré." width="100%">
</p>

<h1 align="center">OSINT Forge Skills</h1>

<p align="center">
 <strong>Retrouvez la source de chaque conclusion dans un rapport HTML consultable hors ligne.</strong><br>
 16 skills open source pour l’OSINT et l’analyse forensique avec Claude Code, Codex, OpenCode et Gemini CLI.
</p>

<p align="center">
 <a href="VERSION"><img src="https://img.shields.io/badge/Version-1.3.0-965D31?style=flat&amp;labelColor=24292F&amp;logo=github&amp;logoColor=white" alt="Version 1.3.0"></a>
 <a href="#les-skills"><img src="https://img.shields.io/badge/Skills-16-64748B?style=flat&amp;labelColor=24292F" alt="16 Skills"></a>
 <a href="#les-outils-utilisables"><img src="https://img.shields.io/badge/Optional_Tools-4-786452?style=flat&amp;labelColor=24292F" alt="4 Outils Optionnels"></a>
 <a href="docs/installation.md"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&amp;labelColor=24292F&amp;logo=python&amp;logoColor=white" alt="Python 3.11+"></a>
 <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-5C6670?style=flat&amp;labelColor=24292F" alt="Licence : Apache-2.0"></a>
</p>

<p align="center">
 <a href="https://skills.osint-forge.com/">Site du projet</a> · <a href="README.md">English</a> · <a href="#installer-dans-son-assistant-ia">Installer les skills</a> · <a href="#ce-que-vous-pouvez-faire">Choisir un skill</a> · <a href="docs/demarrage.md#first-run-help">Dépannage</a>
</p>

<a id="démarrer-en-cinq-minutes"></a>
<a id="essayer-un-dossier"></a>

## Démarrage rapide

**Linux ou WSL avec Git et Python 3.11+.** Après le téléchargement, la démo fonctionne hors ligne sans compte, modèle ni paquet supplémentaire.

```bash
git clone https://github.com/OSINT-Forge-Community/osint-forge-skills.git
cd osint-forge-skills
mkdir -p cases && python3 examples/public_imports_demo.py --out cases/demo
```

Vérifiez que le terminal affiche `"status": "passed"` et `"citations": 3`.
Ouvrez **`cases/demo/case/reports/report.fr.html`** et saisissez `opening` dans **Rechercher dans ce dossier**.
Vous retrouverez le sous-titre « The opening remains a plan. » et la conclusion qui le cite.

<details>
<summary>Windows PowerShell ou dépôt déjà téléchargé</summary>

```powershell
git clone https://github.com/OSINT-Forge-Community/osint-forge-skills.git
Set-Location osint-forge-skills
New-Item -ItemType Directory -Force .\cases | Out-Null
py -3 examples/public_imports_demo.py --out .\cases\demo
```

Si vous avez déjà les fichiers, placez-vous dans le dossier qui contient
`examples/` et sautez les deux premières lignes du bloc adapté à votre terminal.
Pour relancer la démo, remplacez `demo` par `demo-2` dans le chemin de sortie.
[Aide pour les archives ZIP et le démarrage](docs/demarrage.md#first-run-help).

</details>

<details>
<summary>Aperçu du rapport fictif et autres démos</summary>

![Rapport local avec trois pièces conservées, trois conclusions et aucune citation à vérifier.](assets/demo-report.fr.png)

La démo vérifie le texte cité, exporte le dossier privé et contrôle la copie
restaurée. Les pièces restent en anglais. La démo fournit uniquement les sous-titres, sans piste audio.
[Retrouver la source d’une citation](docs/demarrage.md#inspect-a-citation).

| Démo | Ce qu'elle montre |
| --- | --- |
| [Premier dossier](docs/demarrage.md#full-demo-from-source) | Sept pièces, deux conclusions et une origine de publication commune |
| [Corrections et relecture visuelle](docs/demarrage.md#review-a-corrected-case-visually) | Historique, événements annotés, relations candidates et formats d'échange |
| [Dépendances et citations](docs/demarrage.md#review-dependencies-and-citations) | Conclusions à réexaminer et citation volontairement incorrecte |

Ces exemples sont préétablis à partir de pièces synthétiques originales.
Ils ne mesurent pas la qualité d'enquête d'un modèle.

</details>

## Ce que vous pouvez faire

Si vous partez d’une question et d’un ensemble de fichiers, commencez par
[`of-case-start`](skills/of-case-start/SKILL.md) pour cadrer l’enquête et préserver les originaux.
Pour une question précise, [installez le skill correspondant](#installer-dans-son-assistant-ia).

| Question | Premier skill | Vérification |
| --- | --- | --- |
| Quelles versions d’une annonce comparer ? | [`of-version-compare`](skills/of-version-compare/SKILL.md) | Repérez les dates dans un index CDX de Wayback, puis comparez les deux pages sauvegardées. L’index seul ne contient pas leur texte. |
| Quand l’annonce d’une entreprise a-t-elle été publiée ? | [`of-organization-research`](skills/of-organization-research/SKILL.md) | Retrouvez le SIREN dans un export BODACC. Distinguez la date de publication de celle de l’acte et signalez les pièces manquantes. |
| À quel moment la vidéo évoque-t-elle un projet d’ouverture ? | [`of-media-forensics`](skills/of-media-forensics/SKILL.md) | Retrouvez la citation et son intervalle dans les sous-titres SRT ou WebVTT fournis. Vérifiez l’audio séparément. |
| Deux articles confirment-ils le même fait de façon indépendante ? | [`of-source-provenance`](skills/of-source-provenance/SKILL.md) | Remontez les références des deux articles pour voir s’ils reprennent le même communiqué. |
| Quelles conclusions faut-il revoir après une correction CSV ? | [`of-version-compare`](skills/of-version-compare/SKILL.md) | Repérez les cellules modifiées. Vérifiez aussi si une ligne ajoutée change un total ou invalide un constat d’absence. |

Depuis le dépôt source ou le dossier complet d’un skill, posez la question au
[planificateur local](docs/cli.md#contextual-planning-and-review). Il propose
une méthode et signale les fiches manquantes pour les étapes immédiates et
pour la suite.

```bash
python3 scripts/forge.py plan --question "Ces deux articles sont-ils indépendants ?"
```

[Les 16 skills par étape](#les-skills) · [Commandes locales](docs/cli.md) · [Démo guidée](docs/demarrage.md)

## Pourquoi utiliser OSINT Forge Skills ?

| Votre avantage | Ce que le projet apporte |
| --- | --- |
| **Retrouver chaque élément cité** | Originaux conservés, sources référencées et citations de pages, lignes, enregistrements ou intervalles complets de sous-titres |
| **Garder les incertitudes visibles** | Hypothèses alternatives, contradictions, examen de l'origine des sources et lacunes explicites |
| **Reprendre avec une prochaine étape claire** | Plans par phases, file de relecture priorisée et historique des corrections sans effacer les conclusions précédentes |
| **Choisir vos outils** | Bibliothèque standard Python hors ligne, aucune télémétrie du runtime, aucun fournisseur obligatoire ni installation automatique |
| **Transmettre un travail exploitable** | Rapports HTML privés avec recherche en français/anglais, export/restauration vérifiés, GraphML et CSV aux champs Timesketch |

![Conserver les pièces sélectionnées, examiner les sources et contradictions, transmettre un rapport relu.](assets/workflow.fr.svg)

<a id="les-outils-utilisables"></a>

## Ce qui est inclus

| Composant | Ce que vous obtenez |
| --- | --- |
| **16 skills** | Méthodes d'enquête, parcours spécialisés et règles de traitement des pièces pour votre assistant |
| **CLI Forge** | Import, analyse, comparaison, relecture, rapports et exports de dossiers portables en local |
| **MCP stdio optionnel** | Cinq outils de planification/recherche, des ressources méthodologiques et deux outils limités aux compteurs pour un dossier choisi au démarrage |
| **Quatre adaptateurs optionnels** | ExifTool pour les métadonnées, pdftotext pour les PDF, Tesseract pour l'OCR et ffprobe pour les métadonnées audio/vidéo |

Chaque dossier de skill complet contient son runtime, ses guides, sa licence et
sa notice. Vous installez et choisissez les exécutables optionnels. Leurs résultats
conservent l'empreinte de la pièce, la version de l'outil et les paramètres.
[Parcours des outils](shared/tool-workflows.md) · [Référence CLI](docs/cli.md)
· [Configuration MCP](docs/mcp.md).

## Rechercher avec Google dorking

Préparez des requêtes ciblées localement, puis lancez-les avec les outils web
autorisés de votre assistant. Des fiches de sources datées et six parcours de
rebond aident à choisir le prochain contrôle. Le runtime ne soumet pas les
recherches et ne collecte pas de pages.

```bash
python3 scripts/forge.py dorks --phrase "Harbor Example Ltd" --site example.org --filetype pdf
```

L'exemple utilise une organisation fictive et un domaine réservé.
[Parcours de recherche et opérateurs](shared/research-workflows.md#google-dorking-with-host-web-tools).

<details>
<summary>Parcours de recherche et composants techniques</summary>

![Préparer une requête localement, chercher avec les outils autorisés du client, puis conserver les sources sélectionnées.](assets/search-workflow.fr.svg)

## Les briques du projet

![Cœur Forge hors ligne, outils locaux optionnels et capacités contrôlées par le client.](assets/toolkit.fr.svg)

Le runtime et les parcours sont originaux. Des approches de recherche examinées
inspirent certaines méthodes, sans embarquer les runtimes ou services OSINT tiers.
[Références et attribution](shared/research-workflows.md#design-references).

</details>

<a id="installer-dans-son-assistant-ia"></a>

## Connecter votre assistant

Choisissez `osint-forge-skills-1.3.0.zip` pour les 16 skills ou une archive
`of-*-1.3.0.zip` pour un seul skill. [Vérifiez l’archive avec SHA256SUMS](docs/installation.md#verify-a-package)
avant de l’extraire.

Pour un premier dossier, copiez **tout le répertoire** `skills/of-case-start/`
dans [le dossier de skills de votre client](docs/installation.md#standalone-skills-all-four-clients).
Si le skill est déjà installé, arrêtez-vous avant de le remplacer. Vous pouvez aussi utiliser le
[CLI Skills](docs/installation.md#direct-installation-with-the-skills-cli) ou
construire les archives des plugins natifs avec `python3 scripts/package.py`.

| Claude Code | Codex | OpenCode · Gemini CLI |
| :---: | :---: | :---: |
| [Plugin natif](docs/installation.md#native-claude-code-plugin) | [Plugin natif](docs/installation.md#native-codex-plugin) | [Skills autonomes](docs/installation.md#standalone-skills-all-four-clients) |

> Utilise of-case-start sur ces documents fournis. Conserve les originaux,
> examine les contradictions et prépare un rapport référencé. Garde les inconnues explicites.

L’accès au modèle, les coûts et les recherches web dépendent du client choisi.
Les modes d'installation et les essais observés dans les clients sont documentés
séparément. [Registre de compatibilité](docs/compatibility.json).

<a id="les-12-skills"></a>
<a id="les-skills"></a>

## Choisir une étape d'enquête

| Étape | Skills |
| --- | --- |
| **Cadrer** | [Démarrage du dossier](skills/of-case-start/SKILL.md) |
| **Vérifier les sources** | [Provenance](skills/of-source-provenance/SKILL.md) · [Domaines](skills/of-domain-infrastructure/SKILL.md) · [Organisations](skills/of-organization-research/SKILL.md) · [Géolocalisation](skills/of-geolocation/SKILL.md) |
| **Examiner les fichiers** | [Documents](skills/of-document-triage/SKILL.md) · [Médias](skills/of-media-forensics/SKILL.md) · [Historique navigateur](skills/of-browser-artifacts/SKILL.md) · [Exports Windows](skills/of-windows-artifacts/SKILL.md) · [Exports d'agents](skills/of-agent-artifacts/SKILL.md) |
| **Tester les explications** | [Chronologie](skills/of-log-timeline/SKILL.md) · [Corrélation](skills/of-evidence-correlate/SKILL.md) · [Hypothèses](skills/of-hypothesis-audit/SKILL.md) · [Comparaison de versions](skills/of-version-compare/SKILL.md) |
| **Transmettre** | [Rapport](skills/of-investigation-report/SKILL.md) · [Export](skills/of-case-export/SKILL.md) |

<a id="ce-qui-est-vérifié-aujourdhui"></a>
<a id="benchmarks"></a>

## Tests et benchmarks

**Le 14 décembre 2026**, les 365 tests locaux du paquet 1.3.0 ont réussi sous
Linux/WSL. Les contrôles ont couvert les 16 skills et les 17 ZIP. La [démo du quai 7](docs/demarrage.md#inspect-a-shared-source-at-dock-7)
a fonctionné depuis les sources et le plugin généré.

Le [paquet 1.3.0](CHANGELOG.md) conserve le schéma **4**. Les dossiers
qui utilisent déjà ce schéma ne nécessitent aucune migration.

- Les précédents contrôles avec le SDK MCP officiel ont réussi. Des suites ciblées
  Windows natives ont aussi réussi sur le snapshot du 25 octobre, avec deux tests
  de liens symboliques ignorés par version de Python.
- Les essais historiques de clients et modèles restent consultables avec leur
  périmètre exact. Ils ne démontrent pas de gain général de précision, de vitesse
  ou de coût de tokens.
- Les API réelles, la couverture complète des clients et systèmes, la résistance
  générale aux injections et l'exactitude audio ne sont pas établies par ces tests locaux.

[Reproduire une démo et consulter les résultats](benchmarks/README.md)
· [Compatibilité datée et limites](docs/compatibility.json).

**Avant de traiter des pièces réelles :** votre client contrôle ce qu'un modèle
distant reçoit. Les empreintes vérifient les octets, pas l'authenticité. Relisez les
exports avant partage. Le masquage seul ne garantit pas l'anonymisation.
[Sécurité](SECURITY.md).

## Participer au projet

[Ouvrez une issue](https://github.com/OSINT-Forge-Community/osint-forge-skills/issues)
pour un retour, un bug reproductible ou une proposition de parcours.
[Guide de contribution](CONTRIBUTING.md).

Sécurité : [security@osint-forge.com](mailto:security@osint-forge.com)<br>
Données personnelles : [privacy@osint-forge.com](mailto:privacy@osint-forge.com)

---

[Documentation](docs/README.md) · [CLI](docs/cli.md) · [Dépannage](docs/depannage.md) · [Version du paquet](VERSION) · [Changelog](CHANGELOG.md)

Logiciel, skills et textes : **[Apache-2.0](LICENSE)** · [NOTICE](NOTICE).<br>
Visuels © OSINT Forge, tous droits réservés. [Provenance](docs/branding/README.md).<br>
Silex et Rivet sont des mascottes promotionnelles. Les noms des clients n'impliquent aucune affiliation ni recommandation.
