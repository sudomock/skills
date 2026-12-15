# SudoMock skills

The SudoMock skill and the hosted SudoMock MCP server in one plugin, for Claude Code, Codex and Cursor. SudoMock renders artwork onto product mockups: your own Photoshop templates, product photos turned into reusable mockups, or a free library of ready-made mockups.

## Install

Claude Code:

```
/plugin marketplace add sudomock/skills
/plugin install sudomock@sudomock
```

Codex:

```
codex plugin marketplace add sudomock/skills
codex plugin add sudomock@sudomock
```

Cursor:

```
cursor-agent plugin marketplace add https://github.com/sudomock/skills
```

Then pick `sudomock` from `/plugin`.

Skill only, for any agent:

```
npx skills add sudomock/skills
```

## Sign in

The plugin connects to `https://mcp.sudomock.com`. The first tool call opens a browser sign-in. New accounts get 500 free credits, once. No credit card required. Never paste an API key into the conversation.

## Updates

In Claude Code, turn on automatic updates from `/plugin`, then Marketplaces, then `sudomock`.

## Where the files come from

`skills/sudomock/` is generated from the SudoMock documentation at https://sudomock.com/docs. Changes made here are overwritten. Report a problem to hello@sudomock.com.

## License

MIT
