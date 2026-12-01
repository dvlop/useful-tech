# Block Inline Shell Commands in Claude Code Skills

> Useful Tech, No Fluff — by [@dvlop](https://x.com/dvlop)

## Overview

This isolated demo illustrates the `PreSkillShellCommand` hook for blocking inline shell commands during skill loading.

## Requirements

- Claude Code v2.1.332 or later
- macOS or Linux, interactive terminal, normal permissions

## Quick Start

```bash
git clone https://github.com/dvlop/useful-tech.git
cd useful-tech/examples/claude-code/2026-11-26-skill-shell-security
chmod +x .claude/hooks/block-inline.sh
claude --version
```

Alternatively, extract the ZIP and open its top-level folder in Terminal.

### Before: control test

```bash
mv .claude/settings.json .claude/settings.disabled.json
claude
```

Review workspace trust, then enter `/hook-test`. Look for actual inline output `INLINE_DEMO_OK`. Exit Claude Code.

### After: blocking test

```bash
mv .claude/settings.disabled.json .claude/settings.json
claude
```

Enter `/hook-test` again. Expected: the inline command is blocked, with a message such as `Not run in /hook-test` and the hook reason. Do not treat the model's prose as proof.

## How It Works

The demo hook returns exit code 2 to block matching inline shell commands.

## Verification Status

See [verification.txt](verification.txt) for the original local test log. JSON parsing, shell syntax and the blocking exit code were checked. Claude Code integration testing is **pending**.

## Security Notes

- Use only this disposable directory. Do not copy the settings into production unchanged.
- The hook blocks all matching inline commands, including legitimate ones.
- This is not a full sandbox and does not replace regular `PreToolUse` hooks or permission controls.
- Existing user or managed policies may affect the control test. Do not weaken them to make the test pass.

## Rollback

Exit Claude Code and remove the isolated demo directory, or rename its settings file to disable the demo policy. Global settings are not changed by this example.

## Official Documentation

- [Claude Code Hooks](https://code.claude.com/docs/en/hooks#preskillshellcommand)
- [Claude Code v2.1.332](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)

## Follow

[X — @dvlop](https://x.com/dvlop) · [Useful Tech](https://github.com/dvlop/useful-tech)
