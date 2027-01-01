---
name: my-home
description: Use the person's own Console house through the Console connector. Use when they ask about their home, or want something in it checked, switched, played, fixed, automated or undone.
---

# My home

1. If the Console tools aren't available, ask the person to connect **Console** (in a Claude app: Customize → Connectors; in Claude Code: `/mcp`) and sign in. Never ask for a password, token or code in the chat.
2. The house keeps its own instructions. Call `list_skills`; if one fits the request, read it with `get_skill` and follow it. Otherwise use the tools directly.
3. Never lock, unlock, arm, disarm or open anything until the person says yes to that exact thing.
4. Say something is done only after a tool has read it back. If the house can't be reached, say so.
