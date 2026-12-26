# Lokesh Reddy KR — Java, GCP, Gemini CLI & Agentic AI Guide

An interactive, single-file static engineering guide and developer showcase built by **Lokesh Reddy KR** (Java Developer). No build step or external runtime dependencies required—open `index.html` directly or host it on GitHub Pages.

- **Live Demo:** [lokesh-reddy100.github.io/lokesh-site](https://lokesh-reddy100.github.io/lokesh-site/)

![Lokesh Reddy KR — Java, GCP, Gemini CLI and Agentic AI](social-preview.svg)

## What's Inside

- **Hero & Code Preview**: Dual light/dark Apple-inspired design system with anti-flash theme initialization, `AgentService.java` macOS-style code window, and one-click copy.
- **Google Cloud Platform (GCP) Concepts**: 9 filterable architecture cards (Compute, Data & Events, Agent Platform, Security & CI/CD) with an inline inspector and CLI snippets.
- **Interactive GCP Service Chooser**: Select workload type, state/data needs, and agent maturity to generate a recommended GCP stack and jump straight into inspection or starter file generation.
- **Gemini CLI Simulator (`@google/gemini-cli`)**: Simulated terminal synced with your active workspace config, supporting quick chips, `Tab` autocomplete, command history (`↑`/`↓`), `/diff` highlighting, `/stats`, `/skills`, `/init`, `/theme`, `mvn test`, `kubectl get pods`, `helm status`, and an interactive `make deploy` `[y/N]` approval gate.
- **Agentic AI in Java**:
  - 6-step execution loop stepper
  - Framework switcher & trade-off matrix (**Spring AI 2.1.1**, **Google ADK 2.0.1**, **LangChain4j 1.25**)
  - Interactive 6-stage SVG reference architecture pipeline with keyboard arrow navigation and Prev/Next controls
- **Production Readiness Checklist**: 12 launch checks persisted in `localStorage` with one-click Check all / Reset and Markdown export tailored to your active service.
- **Starter Config Generator**: Live-linked to your GCP Service Chooser, Framework Switcher, and Workspace Config (inline editor + `localStorage` persistence)—generates copy-ready and downloadable `pom.xml` (Spring Boot `4.2.1` + BOMs), `application.yml`, `Agent.java`, `Dockerfile`, `GEMINI.md`, `cloudbuild.yaml`, and Helm `values.yaml`, plus one-click `scaffold.sh` download and shareable `#stack=` URLs.
- **Kubernetes & Helm Deploy Workbench**: Live config inputs (app name, GCP project, region, environment, image tag) powering all 5 rollout steps (namespace creation, container image build/push, `values.yaml`, `helm upgrade --install` deploy/rollback, `kubectl` pod checks), **Copy / Download `deploy.sh`**, and an interactive **Pod Debugger** (`←`/`→` keyboard navigable) with pre-filled fix commands.
- **Command Palette (`⌘K` / `Ctrl+K`)**: Instant fuzzy search across sections, GCP cards, CLI presets, frameworks, starter files, K8s steps, and actions.

## Local Preview

Open `index.html` directly in any modern browser, or serve it locally:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080`.

## Hosting on GitHub Pages

1. Push updates to `main`.
2. In your repository settings, go to **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**, pick `main` / `/ (root)`, and click **Save**.
4. Set the repository's **About → Website** URL to `https://lokesh-reddy100.github.io/lokesh-site/`.

## Author

- **Lokesh Reddy KR** — Java Developer
- **LinkedIn:** [linkedin.com/in/lokesh-reddy-kr-b3851518b](https://www.linkedin.com/in/lokesh-reddy-kr-b3851518b/)

## Validation

Run the repository checks locally before opening a pull request:

```bash
python3 scripts/validate_site.py
```

GitHub Actions runs the same validation for pushes and pull requests targeting `main`.
