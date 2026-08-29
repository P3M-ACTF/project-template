# Repository setup / Configuración del repositorio

[English](#english) · [Español](#español)

This guide starts after you create a repository from the template. The settings
below belong to the new repository; GitHub does not copy them from a template.

Esta guía comienza después de crear un repositorio desde el template. Los
ajustes siguientes pertenecen al repositorio nuevo; GitHub no los copia desde
un template.

## English

### Essential checklist

- [ ] Replace `{{PROJECT_NAME}}`, `{{PROJECT_DESCRIPTION}}`, and
  `{{CONTACT_CHANNEL}}` everywhere.
- [ ] Review the project brief, roadmap, and decision log.
- [ ] Choose and add a license, or explicitly keep the project private.
- [ ] Enable only the GitHub features the project will maintain.
- [ ] Create the recommended labels.
- [ ] Upload the social preview or replace it with a project-specific image.
- [ ] Review Actions permissions and protect the default branch.
- [ ] Run the **Quality** workflow and fix every failure.

### 1. Replace the template values

Use your editor's repository-wide search. Each value has one purpose:

| Value | Guidance |
| --- | --- |
| `{{PROJECT_NAME}}` | Use the same readable name in the README and planning documents. |
| `{{PROJECT_DESCRIPTION}}` | Prefer one sentence that names the problem and intended outcome. |
| `{{CONTACT_CHANNEL}}` | Use a maintained support route; do not publish a private address. |

Search again after editing. A finished project should contain none of the three
template values.

### 2. Choose a license

This template intentionally has no `LICENSE` file. Review the obligations and
compatibility of candidate licenses before adding one. GitHub's licensing guide
and [Choose a License](https://choosealicense.com/) provide a useful starting
point. Update the license badge and both README license sections after choosing.

### 3. Enable repository features

In GitHub, open **Settings**, then **General**. Under **Features**, enable the
features the project can actively maintain:

- **Issues** for actionable bugs and planned changes.
- **Discussions** for questions, ideas, and open-ended conversation.
- **Projects** if a shared board is useful.
- **Wiki** only if someone will maintain a second documentation surface.
- **Sponsorships** only after a valid funding destination exists.

Pull requests should remain enabled for a public collaborative project.

With GitHub CLI installed and authenticated, the portable command below detects
the current repository instead of embedding an owner or repository name.

#### POSIX shell

```sh
REPOSITORY="$(gh repo view --json nameWithOwner --jq .nameWithOwner)"
gh repo edit "$REPOSITORY" \
  --enable-issues \
  --enable-discussions \
  --enable-projects \
  --enable-wiki \
  --enable-squash-merge \
  --enable-merge-commit=false \
  --enable-rebase-merge=false \
  --delete-branch-on-merge
```

#### PowerShell

```powershell
$repository = gh repo view --json nameWithOwner --jq .nameWithOwner
gh repo edit $repository `
  --enable-issues `
  --enable-discussions `
  --enable-projects `
  --enable-wiki `
  --enable-squash-merge `
  --enable-merge-commit=false `
  --enable-rebase-merge=false `
  --delete-branch-on-merge
```

Remove flags for features you do not intend to maintain.

### 4. Create the labels

`.github/labels.yml` is the human-readable source of truth. GitHub templates do
not create labels automatically, so create them in **Issues → Labels** or use
the commands below. Re-running a command with `--force` updates an existing
label.

#### POSIX shell

```sh
REPOSITORY="$(gh repo view --json nameWithOwner --jq .nameWithOwner)"
gh label create "type: bug" --color D73A4A --description "Something is not working" --force -R "$REPOSITORY"
gh label create "type: feature" --color 1D76DB --description "A proposed improvement" --force -R "$REPOSITORY"
gh label create "type: docs" --color 0075CA --description "Documentation change" --force -R "$REPOSITORY"
gh label create "status: needs info" --color FBCA04 --description "More information is required" --force -R "$REPOSITORY"
gh label create "good first issue" --color 7057FF --description "Approachable for a first contribution" --force -R "$REPOSITORY"
gh label create "help wanted" --color 008672 --description "Maintainers welcome assistance" --force -R "$REPOSITORY"
```

#### PowerShell

```powershell
$repository = gh repo view --json nameWithOwner --jq .nameWithOwner
gh label create "type: bug" --color D73A4A --description "Something is not working" --force -R $repository
gh label create "type: feature" --color 1D76DB --description "A proposed improvement" --force -R $repository
gh label create "type: docs" --color 0075CA --description "Documentation change" --force -R $repository
gh label create "status: needs info" --color FBCA04 --description "More information is required" --force -R $repository
gh label create "good first issue" --color 7057FF --description "Approachable for a first contribution" --force -R $repository
gh label create "help wanted" --color 008672 --description "Maintainers welcome assistance" --force -R $repository
```

### 5. Configure reporting and security

1. Open **Settings → General → Features → Issues** and confirm that issue forms
   are available.
2. Enable **Discussions** and create at least a **Q&A** category.
3. Open **Settings → Security** and enable private vulnerability reporting.
4. Enable Dependabot alerts, security updates, secret scanning, and push
   protection when they are available for the repository.
5. Replace `{{CONTACT_CHANNEL}}` with a maintained fallback route.

Never ask people to publish vulnerability details in an issue or discussion.

### 6. Protect the default branch

Open **Settings → Rules → Rulesets** and create a branch ruleset targeting the
default branch. At minimum:

- block branch deletion;
- block force pushes;
- require the **Quality** check before changes are merged;
- allow a recovery bypass only for trusted maintainers.

Decide separately whether pull requests and reviews should be required. A solo
prototype and a shared production project need different review policies.

The versioned `.github/ruleset-main.json` blueprint blocks deletion and force
pushes without naming a branch or owner. Create it once with GitHub CLI:

```sh
REPOSITORY="$(gh repo view --json nameWithOwner --jq .nameWithOwner)"
gh api --method POST "repos/$REPOSITORY/rulesets" \
  --input .github/ruleset-main.json
```

Add the required **Quality** check through the GitHub interface after its first
successful run. Review an existing ruleset before running the creation command
again, because the endpoint creates a new ruleset.

### 7. Add the social preview

Open **Settings → General → Social preview**, choose **Edit**, and upload
`docs/assets/social-preview.png`. The supplied image is neutral and may be
replaced by a project-specific 1280×640 image. Keep important content inside the
center and verify that text remains readable in a small preview.

### 8. Create an optional Kanban Project

Projects are owned by a personal account or organization and are not copied with
the repository template.

1. Create a new **Board** project under the intended owner.
2. Add or rename Status options to **Todo**, **In progress**, and **Done**.
3. Link the new repository from the Project settings.
4. Add only actionable issues; keep long-term intent in the roadmap.

If no one will maintain the board, keep Projects disabled and use issues plus
the roadmap.

### 9. Decide whether to use Wiki and Sponsorships

Repository files are the canonical documentation. If Wiki is enabled, publish a
short landing page that links back to the versioned docs and assign someone to
maintain it.

Only configure Sponsorships after choosing a valid funding platform or account.
Follow GitHub's funding configuration documentation and review the displayed
destinations before merging a funding file.

### 10. Validate the result

The validator has no third-party packages. Running it locally requires Python
3.9 or later; GitHub Actions already provides the interpreter. Use `python3`
instead of `python` on systems that expose that command name.

```text
python scripts/validate_template.py
```

Then open **Actions → Quality → Run workflow** if the workflow has not run yet.
Review the README on both desktop and a narrow viewport, submit test issue forms
without publishing them, and confirm that private security reporting is visible.

## Español

### Lista esencial

- [ ] Sustituir `{{PROJECT_NAME}}`, `{{PROJECT_DESCRIPTION}}` y
  `{{CONTACT_CHANNEL}}` en todo el repositorio.
- [ ] Revisar el resumen, roadmap y registro de decisiones.
- [ ] Elegir y añadir una licencia, o mantener el proyecto privado de forma
  explícita.
- [ ] Activar únicamente las funciones de GitHub que se vayan a mantener.
- [ ] Crear los labels recomendados.
- [ ] Subir el social preview o sustituirlo por una imagen del proyecto.
- [ ] Revisar los permisos de Actions y proteger la rama predeterminada.
- [ ] Ejecutar el workflow **Quality** y corregir todos los fallos.

### 1. Sustituir los valores del template

Utiliza la búsqueda global de tu editor. Cada valor tiene un propósito:

| Valor | Recomendación |
| --- | --- |
| `{{PROJECT_NAME}}` | Usa el mismo nombre legible en README y documentos de planificación. |
| `{{PROJECT_DESCRIPTION}}` | Prefiere una frase que nombre el problema y el resultado previsto. |
| `{{CONTACT_CHANNEL}}` | Usa una vía mantenida; no publiques una dirección privada. |

Vuelve a buscar después de editar. Un proyecto terminado no debería contener
ninguno de los tres valores del template.

### 2. Elegir una licencia

Este template no contiene un archivo `LICENSE`. Revisa las obligaciones y la
compatibilidad de las posibles licencias antes de añadir una. La guía de
licencias de GitHub y [Choose a License](https://choosealicense.com/) son un buen
punto de partida. Después actualiza el badge y ambas secciones de licencia del
README.

### 3. Activar funciones del repositorio

En GitHub, abre **Settings** y después **General**. En **Features**, activa solo
las funciones que el proyecto pueda mantener:

- **Issues** para errores y cambios accionables.
- **Discussions** para preguntas, ideas y conversaciones abiertas.
- **Projects** si resulta útil un tablero compartido.
- **Wiki** solo si alguien mantendrá una segunda superficie documental.
- **Sponsorships** únicamente cuando exista un destino válido de financiación.

Los pull requests deberían permanecer activos en un proyecto público y
colaborativo.

Los bloques de GitHub CLI de la sección inglesa detectan el repositorio actual y
funcionan tanto con usuarios como con organizaciones. Elimina los flags de las
funciones que no quieras mantener.

### 4. Crear los labels

`.github/labels.yml` es la fuente de verdad legible. Los templates de GitHub no
crean labels automáticamente. Créelos desde **Issues → Labels** o ejecuta los
comandos equivalentes de la sección inglesa; todos detectan el repositorio
actual y pueden volver a ejecutarse con `--force`.

### 5. Configurar reportes y seguridad

1. Abre **Settings → General → Features → Issues** y confirma que aparecen los
   formularios.
2. Activa **Discussions** y crea al menos una categoría **Q&A**.
3. Abre **Settings → Security** y activa el reporte privado de vulnerabilidades.
4. Activa alertas y actualizaciones de Dependabot, secret scanning y push
   protection cuando estén disponibles.
5. Sustituye `{{CONTACT_CHANNEL}}` por una vía alternativa mantenida.

Nunca pidas que se publiquen detalles de vulnerabilidades en Issues o
Discussions.

### 6. Proteger la rama predeterminada

Abre **Settings → Rules → Rulesets** y crea una regla dirigida a la rama
predeterminada. Como mínimo:

- impedir el borrado de la rama;
- impedir force-pushes;
- exigir la comprobación **Quality** antes de fusionar cambios;
- permitir recuperación únicamente a responsables de confianza.

Decide por separado si deben exigirse pull requests y revisiones. Un prototipo
individual y un proyecto de producción compartido necesitan políticas
distintas.

El archivo portable `.github/ruleset-main.json` impide borrados y force-pushes
sin nombrar una rama o propietario. El comando equivalente de la sección inglesa
lo crea una vez mediante GitHub CLI. Añade la comprobación obligatoria
**Quality** desde la interfaz después de su primera ejecución correcta y revisa
las reglas existentes antes de repetir el comando.

### 7. Añadir el social preview

Abre **Settings → General → Social preview**, selecciona **Edit** y sube
`docs/assets/social-preview.png`. La imagen incluida es neutral y puede
sustituirse por otra de 1280×640 específica del proyecto. Mantén el contenido
importante centrado y comprueba que el texto sea legible en tamaño pequeño.

### 8. Crear un Project Kanban opcional

Los Projects pertenecen a una cuenta personal u organización y no se copian con
el repositorio template.

1. Crea un Project nuevo de tipo **Board** bajo el propietario previsto.
2. Añade o renombra los estados a **Todo**, **In progress** y **Done**.
3. Enlaza el repositorio nuevo desde los ajustes del Project.
4. Añade solo issues accionables y conserva la intención a largo plazo en el
   roadmap.

Si nadie mantendrá el tablero, deja Projects desactivado y usa Issues junto con
el roadmap.

### 9. Decidir sobre Wiki y Sponsorships

Los archivos del repositorio son la documentación canónica. Si activas Wiki,
publica una página breve que enlace a la documentación versionada y asigna a
alguien su mantenimiento.

Configura Sponsorships solo después de elegir una plataforma o cuenta de
financiación válida. Sigue la documentación de GitHub y revisa los destinos
mostrados antes de fusionar un archivo de financiación.

### 10. Validar el resultado

El validador no utiliza paquetes de terceros. Para ejecutarlo localmente se
necesita Python 3.9 o posterior; GitHub Actions ya proporciona el intérprete.
Utiliza `python3` si tu sistema expone ese nombre de comando.

```text
python scripts/validate_template.py
```

Después abre **Actions → Quality → Run workflow** si todavía no se ha ejecutado.
Revisa el README en escritorio y en una pantalla estrecha, abre los formularios
de prueba sin publicarlos y confirma que el reporte privado de seguridad es
visible.

## Official references / Referencias oficiales

- [Creating a template repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository)
- [Setting up a template repository for Codespaces](https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/setting-up-your-repository/setting-up-a-template-repository-for-github-codespaces)
- [Copying a Project](https://docs.github.com/en/issues/planning-and-tracking-with-projects/creating-projects/copying-an-existing-project)
- [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [Private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository)
- [Displaying a Sponsor button](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/displaying-a-sponsor-button-in-your-repository)
