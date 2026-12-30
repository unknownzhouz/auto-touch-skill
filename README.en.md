[简体中文](README.md) · **English**

# 自动按键点击 Skill (AI task bundles)

This is an Agent Skill for **Grok Build, Cursor, Claude Code, and Codex**. The Agent uses adb on the computer to capture the current page of an Android phone or emulator you authorize, writes a task bundle, and packs a zip. The companion Android App is [**自动按键点击**](https://www.pgyer.com/693UZx), called **the App** below. You can also install it from an app store.

This Skill **only generates the task bundle on the computer**. You copy the zip to the phone and import it in the App; only then does it become a runnable job. Taps and input on the phone are performed by the App. After you edit a job in the App, you can export a zip and bring it back to the Agent on the computer.

Current Skill version: **1.1.0**. Repository: [https://github.com/unknownzhouz/auto-touch-skill](https://github.com/unknownzhouz/auto-touch-skill). License: [MIT](LICENSE).

## Contents

- [What it is](#what-it-is)
- [Quick start](#quick-start)
- [Before you start](#before-you-start)
- [Full walkthrough](#full-walkthrough)
- [Round-trip with the App](#round-trip-with-the-app)
- [How to ask](#how-to-ask)
- [Device, offline, and Cloud](#device-offline-and-cloud)
- [Install](#install)
- [Environment check](#environment-check)
- [What you get](#what-you-get)
- [Review and tokens](#review-and-tokens)
- [FAQ](#faq)
- [Privacy and use](#privacy-and-use)
- [Docs](#docs)
- [License](#license)

## What it is

This Skill turns “have the phone do this automatically” into a task bundle the App can import and run.

It can:

- Connect from the computer to an Android phone or emulator you authorize, then capture the current screenshot and control information
- Write a task bundle, validate it, and pack a zip
- After you copy the zip to the phone, you import it in the App from the bottom **工具 → 任务包** and get a runnable job
- Read a task-bundle zip exported from the App, apply your new edits, and pack a new zip

You need:

1. This Skill installed in the desktop Agent you use
2. The [**自动按键点击**](https://www.pgyer.com/693UZx) App on the phone

This repository contains the docs and capture scripts. It does not include the App. Generation happens on the computer. Import and running happen on the phone. Capture reads the current page of a **target app** such as Calculator or Settings, not the 自动按键点击 UI.

Use it only on devices you own or are authorized to operate. Sign-in, captchas, payment confirmation, and system permission dialogs stay with you.

## Quick start

1. Install this Skill using [Install](#install) below.
2. Open the work folder where you want task drafts stored. Do not open the Skill install directory.
3. Name this Skill in the conversation, then describe the task in ordinary language.

This Skill runs commands on the computer and may access a connected device over adb. Name this Skill in the conversation before asking the Agent to start.

| Product | How to name it |
|---------|----------------|
| Grok Build / Cursor / Claude Code | `/auto-touch-skill` |
| Codex | `$auto-touch-skill`, or `/skills` first |

After install, you can paste this to the Agent:

> Please use auto-touch-skill. Check the local environment first. Then make this job: first open Calculator. If the screen already shows a previous result, tap Clear first. Put the taps for 12+34 into one group. Then tap equals to get the result. Confirm the screen shows 46. Return to the home screen at the start of each run. When done, tell me the full zip path on the computer, and what I should review after importing into the App.

For device capture, connect the phone or emulator, open Calculator on its main keypad, and keep the screen on. This lets the Agent capture the current page; the generated job still includes the step that opens Calculator. When generation finishes, copy the zip to the phone, import it in the App, then review the items the Agent lists.

## Before you start

**On the computer (generate a bundle)**

- Python 3.10 or later
- A writable work folder for the Agent workspace (the draft and the zip are written here)
- When cropping image templates or sampling color: run `pip install -r requirements.txt` in the Skill directory to install Pillow
- Device capture: `adb` installed; phone or emulator connected with USB debugging authorized; device on the target app page with the screen on

**On the phone (import and run)**

- [自动按键点击](https://www.pgyer.com/693UZx) installed. You can also install it from an app store
- Follow the App prompts for permissions needed to run the job
- If the target app requires sign-in, sign in first; before running, leave the device on the job start page

Without a connected device, you can still draft, edit, validate, and pack from materials you already have. New screenshots, control information, and resolution need a device capture, or screenshot and control-export files you provide.

## Full walkthrough

The steps below use “Open Calculator and compute 12+34”. This example uses opening the app, a condition, a group, and taps, then checks the result. Other jobs follow the same path.

1. **State the request.** Name the target app, the start page, what to do, and what counts as success. Example: first open Calculator; if a previous result is already on screen, tap Clear first; put the taps for 12+34 into one group; tap equals to get the result; confirm the screen shows 46. Before capture, open Calculator and leave it on the main keypad.
2. **Let the Agent generate the bundle.** After you name this Skill, the Agent checks the environment, captures the current page, writes a draft in the work folder, then validates and packs. This step only writes files on the computer. It does not tap Calculator on the phone.
3. **Get the zip.** The zip is written in the computer work folder by default, with the same name as the task, for example `./计算器计算12加34.zip`.
4. **Copy to the phone and import.** Copy the zip to the phone, open 自动按键点击, go to the bottom **工具 → 任务包**, tap **选择任务包**, choose **从手机中选择**, select this zip, and import it.
5. **Review before running.** After import, open the job, follow the App prompts for permissions, then check [Review and tokens](#review-and-tokens) and run it. This example opens Calculator first, so 「从Home启动」 is the better launch type: each run returns to the home screen, then starts the job. If you want to start from the current screen, switch it to 「自行选择」. If a previous result was on screen at the start, it should be cleared first. Calculator should then show `46`.

## Round-trip with the App

The task-bundle page supports import and export. You can let the Agent generate a job, edit it in the App, then send the exported zip back to the Agent.

**Import**

1. Open the bottom **工具 → 任务包**
2. Tap **选择任务包**
3. Choose **从手机中选择**, or choose **从共享文件夹导入**

**Export**

1. Tap **导出 Agent**
2. Choose the job to export
3. Choose **导出到其他文件夹**, or choose **导出到共享文件夹**

The shared folder is in phone storage. For 自动按键点击 the default path is `/sdcard/自动按键点击Agent任务包/`. If you changed the path, use the path shown on the task-bundle page. The first use of the shared folder needs storage permission. The zip on the computer and this folder do not sync automatically: after export, bring the zip back to the computer for Agent edits, then copy the new zip to the phone and import it.

Import rules:

- Importing a bundle generated by the Agent for the first time creates a new job; the same job name still creates another job
- A bundle exported from the App corresponds to the original job on this phone
- On reimport of that exported bundle to the same phone, if the original job still exists, the App asks whether to overwrite it or save as a new job; matching is by the original job, not by job name
- Overwrite does not change text groups that other jobs also use; global text/number variables only update the name and default value, and the current running value stays
- When asking the Agent to edit an existing job, give it the exported zip; do not start an unrelated draft

After a device change, resolution change, or target-app UI update, recheck image templates and tap positions.

## How to ask

Cover these things if you can:

| What to state | Example |
|---------------|---------|
| Which target app to operate | Calculator |
| Which page to start from | Calculator main keypad |
| What to do | First open Calculator; clear a previous result if needed, enter 12+34 in a group, then tap equals |
| What counts as success | The screen shows 46 |
| Launch type (optional) | Return to the home screen first, or start from the current screen |

You can say:

- “Use auto-touch-skill, first open Calculator. Clear a previous result if needed, enter 12+34 in a group, tap equals, and confirm the screen shows 46. Return to the home screen at the start of each run.”
- “Change step 3 to tap the digit 5. Leave the other steps alone.”
- “Drag this card to the recycle bin.”
- “If an ad pops up while the job is running, close it.”
- “Before the job starts, show a form and let me fill in a nickname.”
- “Read names row by row from Download/data.xlsx.”
- “Wait for a notification that contains a verification code, then continue.”
- “Take a screenshot and let the in-job model answer what is in the image.”
- “No phone right now. Draft for 1080x2400 first; I will capture later.”
- “Validate this task bundle and fix any errors.”
- “I already copied the zip exported from the App onto the computer. Continue from my last edits.”

When making a second job in the same work folder, tell the Agent to use a new task name.

You still handle target-app sign-in, captchas, payment confirmation, system permission dialogs, and UI changes after a target-app update.

## Device, offline, and Cloud

| Scene | What it can do | What you still handle |
|-------|----------------|------------------------|
| Local Agent + connected device | Capture, generate, validate, pack | Sign-in, captchas, payment confirmation |
| Local Agent, no device | Draft, edit, validate, and pack from existing materials | New screenshots, control-export files, resolution |
| Cloud Agent / remote session | Usually only editing and validation | The local device, and the Skill directory on this computer |

If more than one device is connected, tell the Agent which one to use. A Cloud Agent usually cannot read the Skill directory on your computer, and cannot see adb devices attached to your computer. Do device capture on a local Agent that is connected to the device.

## Install

Installing this Skill and opening a work folder are separate steps. Install the Skill where the Agent can discover it. When generating a job, open your own work folder.

Prefer the product’s own import. This repository includes plugin marketplace files, so Grok Build and Cursor can install it from GitHub.

**Grok Build / Cursor (Agents Window)**

Customize → From GitHub Repository, enter `https://github.com/unknownzhouz/auto-touch-skill`, then install `auto-touch-skill`.

**Grok Build Terminal UI**

```bash
grok plugin marketplace add unknownzhouz/auto-touch-skill
grok plugin install auto-touch-skill --trust
```

If the product has no import entry, or import fails, clone the whole repository into that product’s user-level Skill directory. Use the folder name `auto-touch-skill`. Opening that folder should show `SKILL.md` directly.

Grok Build, Cursor, and Codex:

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.agents/skills/auto-touch-skill
```

Claude Code:

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.claude/skills/auto-touch-skill
```

| Product | User-level directory |
|---------|----------------------|
| Grok Build Agents Window | `~/.agents/skills/auto-touch-skill/` or `~/.cursor/skills/auto-touch-skill/` |
| Grok Build Terminal UI | `~/.agents/skills/auto-touch-skill/` or `~/.grok/skills/auto-touch-skill/` |
| Cursor | `~/.agents/skills/auto-touch-skill/` or `~/.cursor/skills/auto-touch-skill/` |
| Claude Code | `~/.claude/skills/auto-touch-skill/` |
| Codex | `~/.agents/skills/auto-touch-skill/` |

Put the Skill in a project Skill directory only when you want it tied to one repository: Grok Build / Cursor / Codex use `.agents/skills/auto-touch-skill/`; Claude Code uses `.claude/skills/auto-touch-skill/`.

After install, start a new conversation and confirm the Skill can be selected.

## Environment check

See [Before you start](#before-you-start). Ask the Agent to run an environment check. To run it yourself, replace the path with the actual install location, for example:

```bash
python3 ~/.agents/skills/auto-touch-skill/scripts/tool.py doctor
```

Install whatever the check reports as missing. A model that can only chat, and cannot run commands, cannot finish capture, validation, or packing.

## What you get

Generation writes to a draft folder in the current work folder. The App imports the zip, not this draft folder. The default filename matches the task name, for example `./计算器计算12加34.zip`. The file is on the computer; you copy it to the phone.

The package is a plain zip, not encrypted. Screenshots and control exports from capture may contain screen content. They are not packed into the zip, and should not be published.

When generation finishes, the Agent should tell you what it did, the full zip path, whether validation passed, and what you should review after import.

## Review and tokens

After import, and before a real run, check:

- Permissions needed to run the job have been granted as the App prompted
- The job launch type matches what you want: 「从Home启动」 returns to the home screen first; 「自行选择」 starts from the current screen
- If the target app requires sign-in, it is signed in; the current page is the job start page
- Image templates are not overly sensitive to theme changes
- Node text will not change with account or language
- Random popups or permission dialogs may appear
- The job will not accidentally tap pay, share, or delete
- After a device change, resolution change, or UI update, image templates and tap positions are still correct

Calling this Skill uses model tokens. These habits cost more and are more likely to put screen content into the conversation:

- Using the Skill repository as the work folder
- Asking the Agent to read a whole page of controls without a keyword
- Asking the Agent to paste full control information, or to reread screenshots, into the conversation

Screenshots and control exports stay local by default and are not packed into the zip.

## FAQ

| What you see | What to try |
|--------------|-------------|
| The conversation cannot select this Skill | Confirm it was imported or placed in a Skill directory that contains `SKILL.md`; start a new conversation |
| Python version is too low | Install Python 3.10 or later |
| adb is not found | Install Android platform-tools and keep `adb` on `PATH` |
| The phone does not appear, or is unauthorized | Turn on USB debugging and tap Allow on the phone |
| Multiple devices | Tell the Agent which one to use |
| Controls cannot be read | Ask the Agent to use text or image matching |
| Cloud Agent cannot find the phone | Capture on a local Agent that is connected to the device |
| The zip is not visible on the phone | Copy the computer zip to the phone first, then import |
| After import the job cannot run | Follow the App prompts for permissions; if the target app requires sign-in, confirm it is signed in and on the start page |
| The imported job behaves differently from capture | Check that the app is still on the start page, whether the UI changed, and whether the resolution changed |
| You exported a job and want the Agent to keep editing it | Copy the exported zip back to the computer work folder, then ask the Agent to open that bundle |

## Privacy and use

- Screenshots may contain chat, payment, or other sensitive information. Processing stays local by default. Do not publish a task bundle that contains private data.
- Use it only for automation on devices you authorize. Do not use it to bypass sign-in, captchas, payment, or unauthorized operations.
- Generated scripts and screenshots belong to you. Follow the terms of any third-party app you automate.
- This repository contains only the docs and capture scripts. Import and running happen inside the App.

## Docs

For ordinary use, this page is enough. When the Agent runs a task, it loads the needed instructions from [SKILL.md](SKILL.md).

## License

This repository is licensed under [MIT](LICENSE).