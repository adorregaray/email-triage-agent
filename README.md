# email-triage-agent

AI agent that triages a Microsoft 365 / Outlook.com inbox with Claude —
built on the Microsoft Graph API, with a pluggable provider design and an
audit trail of every decision the agent makes.

> **Status: working end to end.** Inbox access (real or mock) + AI triage
> (Claude or rule-based mock) + audit log of every decision.

## Demo

One picture, two halves in sync, deliberately slow. The **left** side walks
through every step behind a single decision — the prerequisites and
sign-in, the exact endpoints the agent talks to, how the prompt is built,
Claude's reasoning, and everything that happens to the raw answer before
it becomes output. The **right** side is the terminal: each line appears at
the exact moment the left side reaches that point:

<p align="center">
  <img src=".github/pipeline.svg" alt="Slow synchronized animation: left, all 13 steps behind one triage decision (env config, MSAL token cache, device-code sign-in, Graph API call, prompt building, Claude API call and reasoning, validation, audit log); right, the terminal output appearing in sync" width="100%"/>
</p>

The same commands read a real Outlook.com / Microsoft 365 mailbox when
`MAIL_PROVIDER=graph` is set — see
[Reading a real mailbox](#reading-a-real-mailbox).

## Why

Most inbox automation is a black box. This project is an exercise in
**secure AI adoption**: least-privilege access (delegated, read-only
`Mail.Read`), no secrets in code, a mock mode so anyone can run the full
pipeline with zero credentials, and (next milestone) an audit log that
records every decision the model takes and why.

## Architecture

```mermaid
flowchart TB
    CLI["CLI<br/><code>email-triage list</code>"]
    IFACE(["MailProvider interface"])
    MOCK["MockProvider<br/>data/mock_emails.json<br/><i>no credentials</i>"]
    GRAPH["GraphProvider<br/>MSAL device code<br/>+ Microsoft Graph"]
    CLI --> IFACE
    IFACE -->|MAIL_PROVIDER=mock| MOCK
    IFACE -->|MAIL_PROVIDER=graph| GRAPH
    GRAPH --> MS[("Outlook.com /<br/>Microsoft 365 inbox")]
```

The agent only ever talks to the `MailProvider` interface. Which
implementation it gets is a config switch (`MAIL_PROVIDER=mock|graph`),
so the whole pipeline runs — and can be demoed — without any Microsoft
account at all.

## How sign-in works (device code flow)

No client secret, no password ever touches this app. The CLI shows a
code, you consent in your own browser, Microsoft hands back a
least-privilege token:

```mermaid
sequenceDiagram
    participant U as You (browser)
    participant C as CLI (MSAL)
    participant M as Microsoft identity platform
    participant G as Microsoft Graph

    C->>M: start device code flow (client ID, scope Mail.Read)
    M-->>C: user code + verification URL
    Note over C: prints "visit https://login.microsoft.com/device<br/>and enter code XXXX"
    U->>M: enters code, signs in, consents to Mail.Read
    M-->>C: access token (delegated, read-only)
    C->>G: GET /me/mailFolders/Inbox/messages
    G-->>C: inbox metadata
    Note over C: token cached locally (.cache/, gitignored)<br/>next runs are silent
```

## How the agent thinks

Every email goes through the same auditable pipeline; Claude sits behind
an LLM-provider interface with a mock mode, mirroring the mail side:

```mermaid
flowchart LR
    E["Email<br/>(subject, sender,<br/>preview)"] --> P["Triage prompt<br/>+ category definitions"]
    P --> LLM{{"LLM provider<br/>interface"}}
    LLM -->|mock| MK["Canned decisions<br/>(no API cost)"]
    LLM -->|claude| CL["Claude API"]
    MK --> D["Decision:<br/>category + urgency<br/>+ reasoning"]
    CL --> D
    D --> A[("Audit log<br/>every decision,<br/>with its why")]
    D --> R["Triage report<br/>in the terminal"]
```

## Prerequisites

<table align="center">
  <tr>
    <td align="center" width="120">
      <img src="https://cdn.simpleicons.org/python/3776AB" width="42" alt="Python"/><br/>
      <b>Python 3.10+</b><br/><sub>language</sub>
    </td>
    <td align="center" width="120">
      <img src="https://cdn.simpleicons.org/uv/DE5FE9" width="42" alt="uv"/><br/>
      <b>uv</b><br/><sub>runs everything,<br/>no pip/venv</sub>
    </td>
    <td align="center" width="140">
      <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/azure/azure-original.svg" width="42" alt="Microsoft Azure"/><br/>
      <b>Microsoft Azure</b><br/><sub>free account → Entra ID<br/>app + Graph Mail.Read</sub>
    </td>
    <td align="center" width="120">
      <img src="https://cdn.simpleicons.org/claude/D97757" width="42" alt="Claude"/><br/>
      <b>Claude</b><br/><sub>triage brain<br/>(Milestone 2, mock incl.)</sub>
    </td>
    <td align="center" width="120">
      <img src="https://cdn.simpleicons.org/github/8b949e" width="42" alt="GitHub"/><br/>
      <b>GitHub</b><br/><sub>built in public</sub>
    </td>
  </tr>
</table>

Only the first two are needed to run the demo — the rest unlock the real
mailbox and the AI triage. How they chain together:

```mermaid
flowchart TB
    UV["Install uv<br/><i>(that's all for mock mode)</i>"] --> RUN["uv run email-triage list ✓"]
    UV -.->|"only for a real mailbox"| MSA["Microsoft account"]
    MSA --> AZ["Free Azure account<br/>(creates your Entra tenant)"]
    AZ --> APP["App registration:<br/>• any directory + personal accounts<br/>• public client flows: Yes<br/>• delegated Mail.Read"]
    APP --> ENV[".env with your client ID<br/>MAIL_PROVIDER=graph"]
    ENV --> RUN2["uv run email-triage list ✓<br/>(sign in once via device code)"]
```

## Quick start (no credentials needed)

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/adorregaray/email-triage-agent.git
cd email-triage-agent
uv run email-triage list        # mock inbox, works out of the box
uv run email-triage run         # triage it (mock LLM — no API key, $0)
```

Every `run` decision is appended to `logs/audit.jsonl` with its reason,
suggestion, timestamp and the model that made it.

To triage with the real model, set in `.env`:
`LLM_PROVIDER=claude` and `ANTHROPIC_API_KEY=sk-ant-...`
(model configurable via `LLM_MODEL`, default `claude-opus-5`).

## Reading a real mailbox

1. Register an app in [Microsoft Entra ID](https://entra.microsoft.com)
   (App registrations → New registration):
   - Supported account types: **any directory + personal Microsoft accounts**
   - Authentication → **Allow public client flows: Yes**
   - API permissions → Microsoft Graph → Delegated → **Mail.Read**
2. Configure the environment:
   ```bash
   cp .env.example .env
   # edit .env: paste your Application (client) ID, set MAIL_PROVIDER=graph
   ```
3. Run it:
   ```bash
   uv run email-triage list
   ```
   The first run prints a URL and a device code — sign in from any
   browser and consent. Tokens are cached locally (`.cache/`, gitignored)
   so later runs are silent.

## Security notes

- **No secrets in the repo**: the client ID lives in `.env` (gitignored);
  there is no client secret at all — this is a public client using the
  device code flow.
- **Least privilege**: delegated `Mail.Read` only. The app cannot send,
  delete or modify anything, and only acts as the signed-in user.
- **Local token cache** is written with `0600` permissions and ignored by git.

## Roadmap

- [x] Mail provider interface with mock + Microsoft Graph implementations
- [x] Device-code sign-in with local token cache
- [x] Triage with Claude behind an LLM-provider interface (mock mode included)
- [x] Audit log of every agent decision
- [ ] Automated evals of triage quality (mock rules double as expected answers)
