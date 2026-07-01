# Product Spec

## Target Users

- AI Agent builders who need safer tool access.
- Enterprise AI and IT teams connecting LLMs to internal systems.
- Product teams demonstrating responsible Agent workflows.
- Internship candidates who need a credible Agent engineering project.

## MVP Boundary

The MVP uses mock connectors only. It must not send real email, change real calendars, mutate real databases, delete real files, or submit real pull requests.

## Core Scenario

A user asks an Agent to process messages and send replies. Agent Sentinel allows read-only and draft operations, but routes external sends through policy checks and human approval.

## Commercial Direction

Future versions can add real Gmail, Calendar, GitHub, Slack, Notion, PostgreSQL, local file, and MCP connectors with the same Tool Firewall boundary.
