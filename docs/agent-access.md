# Agent access

Authorized agents can read the GitHub README, open the bundled offline guide, and install the skill in an authorized local workspace or supported Claude chat session. The repository’s GitHub visibility governs access. Keep current installation and supported workflow details in the README and linked workflow documents.

There is no hosted API, MCP server, remote project database, or publishing action. The launcher acts on explicitly supplied input paths and a chosen output folder. It can create project files, transcripts, storyboards, exports, and project-scoped profiles within the user's authorized workspace. Use a fresh working folder and versioned outputs. Preserve the user’s review checkpoints. Access to the skill or a catalog link grants no permission to upload footage, publish an export, or inspect another project.

Use `scripts/auto-edit --help` for local commands and [the local workflow](../codex-workflow.md) for verification. Check source, installed behavior, and remote repository access independently.
