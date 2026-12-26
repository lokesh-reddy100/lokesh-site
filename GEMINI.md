# lokesh-site — GEMINI.md

Project context and engineering conventions for AI coding assistants working in this repository.

## Project Overview
- **Type:** Zero-dependency, single-file static website (`index.html`).
- **Owner:** Lokesh Reddy KR — Java Developer.
- **Topics:** Google Cloud Platform (GCP), `@google/gemini-cli`, and Agentic AI frameworks in Java (Spring AI 2.1.1, Google ADK 2.0.1, LangChain4j 1.25).

## Architecture & Conventions
- Keep the site self-contained inside `index.html` (no bundler, npm build, or external CDN fonts/scripts required).
- Respect both `html[data-theme="light"]` and `html[data-theme="dark"]` CSS custom properties.
- Place responsive `@media` overrides **after** base component styles so cascade order works properly on mobile (`<= 860px` and `<= 600px`).
- Keep interactive widgets accessible: semantic roles (`tablist`, `tab`, `dialog`, `log`), `aria-selected` / `aria-pressed`, keyboard navigation, focus restoration, and `@media (prefers-reduced-motion: reduce)` support.
- All user-visible simulations (Gemini CLI terminal, Starter Config Generator) run purely client-side with zero network calls.
- Never hardcode secrets, tokens, or service-account JSON credentials.

## Verification Checklist
Before opening or merging a PR:
- Run `python3 scripts/validate_site.py`.
- Confirm all HTML IDs are unique, ARIA targets exist, and every `getElementById` target exists.
- Test light and dark themes at desktop (`1280px`), header-collapse breakpoint (`960px`), tablet (`860px`), and mobile (`390px`) widths.
- Verify Command Palette (`⌘K` / `Ctrl+K` + focus trap), `Skip to content` link, Profile modal (`Escape` + focus trap + Email/LinkedIn/GitHub links), CLI simulator, SVG Architecture Pipeline (`←`/`→` + Prev/Next), Readiness Checklist (`localStorage` + Markdown copy), Starter Config Generator (`Copy`, `Download`, `Download scaffold.sh`, `Copy Stack Link`, inline Quick Config, `Agent.java`, `values.yaml`), Live Deploy Config (`Copy`/`Download deploy.sh`), Kubernetes & Helm Runbook (`values.yaml` synced with Starter Kit), and Interactive Pod Debugger (`←`/`→`).
