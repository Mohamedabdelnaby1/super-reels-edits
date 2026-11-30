# Connect Premiere Pro and After Effects

The skill uses two local MCP servers. Install the Adobe applications separately. Each server needs its matching connector running in the Adobe host as well as its Codex registration. Reuse any existing working registrations. Keep API keys, bridge credentials, project paths and environment overrides in local configuration.

## Premiere Pro

The Premiere workflow was developed with `premiere-pro-mcp` 1.31.0. Use a Node version that satisfies the package and its dependencies. Node 22.22 or newer within the 22 LTS line worked for the tested setup.

If setting up a new CEP route, install the signed connector for the selected release and register the pinned server. Confirm the Adobe version and installation method in the upstream guide. Stop and resolve a failed panel installation before registering additional copies.

```sh
npx -y premiere-pro-mcp@1.31.0 --install-cep
codex mcp add premiere-pro -- npx -y premiere-pro-mcp@1.31.0
```

If Windows cannot launch the global command or `npx.cmd` from Codex, register the absolute paths to a compatible `node.exe` and the installed package's `dist/index.js` instead. Use an absolute entrypoint installed on that machine.

For supported Premiere versions and operations, the connector also offers authenticated UXP. Follow the upstream UXP distribution guide and use the same locally configured `PREMIERE_UXP_TOKEN` in the server and panel. CEP-only operations still require CEP. If the CEP panel and server use a custom `PREMIERE_TEMP_DIR`, they must point to the same private folder. Keep its access restricted to trusted local users.

Open Premiere, its MCP panel and a sequence. Start a new Codex session. Call `verify_premiere_connection` with the intended backend, then `get_capabilities` and `get_sequence_structure` to confirm the target. An unreachable host can indicate a closed panel, mismatch in bridge directories or a blocking Adobe dialog. Read bridge telemetry where available before retrying. The upstream `--doctor` and `--diagnose-cep` commands help identify local setup failures.

Use the reported tool surfaces. On CEP, supply saved project identity guards where supported. Snapshot tracks and node IDs before edits. On UXP, use documented capability-gated mutations. Apply edits serially and read back the affected ranges and properties after each group of operations.

- [Premiere Pro MCP upstream](https://github.com/leancoderkavy/premiere-pro-mcp)
- [Premiere setup guide](https://github.com/leancoderkavy/premiere-pro-mcp/blob/main/premiere-mcp-setup-guide.md)

## After Effects

The Dakkshin connector uses a local command/result bridge. This repository uses the following upstream revision as its setup reference. Review the upstream package and installed version before upgrading.

```sh
git clone https://github.com/Dakkshin/after-effects-mcp.git
cd after-effects-mcp
git checkout 88d5fbf08b7ae9f015ee98e5f8c4904095cf8202
npm ci
npm run build
codex mcp add after-effects -- node /absolute/path/to/after-effects-mcp/build/index.js
```

Install `build/scripts/mcp-bridge-auto.jsx` into the appropriate **ScriptUI Panels** folder for the After Effects version in use. On supported versions, use the upstream `npm run install-bridge` helper. If its version detector misses the host, use the documented manual installation for that host, or launch the reviewed JSX through **File → Scripts → Run Script File**. Use the built panel from the same checkout as the server. The bridge writes its command/result files under the Documents folder. Verify that Node's `~/Documents/ae-mcp-bridge` and After Effects' Documents folder resolve to the same place, especially with redirected Documents folders.

After Effects requires its **Allow Scripts to Write Files and Access Network** preference for this bridge. The preference applies to scripts run in that Adobe app. The person setting up the host should review and enable it as needed. Keep the bridge local, and keep the panel running for the compositing session.

In a fresh Codex session, call the connector's `run_script` with `getProjectInfo` and empty parameters. Read `get_results` until the current request has a fresh completed response. A queued command, stale result or waiting marker indicates that the host has yet to verify. Ensure the panel's auto-run is active, the command and result paths agree, and Adobe has no blocking dialog. Serialize commands because the bridge uses a shared file mailbox.

Use the installed connector's help to confirm which composition, keyframe or effect operations it exposes. Work in an isolated composition and verify its dimensions, frame rate, handles and alpha. Render with a supported Adobe route or import a verified alpha intermediate into Premiere. If the bridge remains unavailable, the bundled caption and motion tools and native Premiere workflow can still deliver supported edits. Disclose the Adobe surface actually used.

- [After Effects MCP upstream](https://github.com/Dakkshin/after-effects-mcp)

## Claude Code

Copy the same skill folder to `~/.claude/skills/super-reels-edits/` for personal use, or to `.claude/skills/super-reels-edits/` within a project. Call `/super-reels-edits` in Claude Code. The Premiere and After Effects hosts and panels are the same as above. Use Claude's local stdio registration for both servers.

```sh
claude mcp add --scope user --transport stdio premiere-pro -- node "/absolute/path/to/premiere-pro-mcp/dist/index.js"
claude mcp add --scope user --transport stdio after-effects -- node "/absolute/path/to/after-effects-mcp/build/index.js"
claude mcp list
```

Use your actual Node executable and installed entrypoints. Supply local environment overrides with `--env` as needed. In Claude Code, check `/mcp` and then run the live Adobe probes above. If only a cloud session is available, use it for the brief, transcript, paper edit and asset planning. Run the Adobe timeline edits and export from a session that can reach the local hosts.

- [Claude Code skills and install locations](https://code.claude.com/docs/en/skills)
- [Claude Code local MCP setup](https://code.claude.com/docs/en/mcp)
