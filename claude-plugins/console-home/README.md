# Console Home for Claude

Use your Console house from Claude: ask what's on, switch things, play music, set up a routine, find out
why a device stopped answering, or undo the last change.

You need a house that is already set up and linked to you at <https://console-home.fly.dev>.

## Connect

1. Add this plugin. In Claude Code:

   ```
   /plugin install console-home --marketplace quantumquadtrees8523/housekeeper
   ```

   In the Claude app: Customize → Plugins → Add → Add marketplace, with
   `https://github.com/quantumquadtrees8523/housekeeper`, then install **Console Home**.
2. Connect **Console** and sign in: first with Google, then with your own Home Assistant user. Claude can
   do what that user can do, and no more.
3. Ask: "How many rooms does my house have?"

## What it contains, and what it sends

The plugin is one web address and one page of instructions. It runs no code on your computer. The house's
skills and memory stay on the box.

When you ask about your house, Claude calls the box through Console's relay. The tools' descriptions, the
requests, and the answers (including any skill or memory the box is asked for) pass through the relay and
become part of your conversation with Claude. To stop, disconnect **Console** or remove the plugin.
