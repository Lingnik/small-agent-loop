# Small agent loop

A script that keeps a few background [Claude Code](https://code.claude.com/docs) agents working on questions you care about, while your weekly quota allows. Each agent picks one piece of work, finishes it, writes down what it learned, and stops. Then another agent, who had no part in it, tries to prove the result wrong.

It's one Python file, a board and a log in Markdown, and a page of rules. You steer it by editing the board.

**What it has done.** In its first two and a half days our copy ran more than 450 agents on physics, engineering, literature reviews, and business research. Early on, second agents sent back 42 of 155 pieces of work because the main claim had to change. [LESSONS.md](LESSONS.md) has the rest, including what went wrong.

## Why it's small

In 2026, Taylor Meek built a system to run a fleet of agents. It grew to about a million lines of code, and by December it was spending 60% of its time fixing its own bugs. Taylor started over with this loop, and wrote about it in [Too many robots](https://lingnik.com/2027/01/01/too-many-robots/).

- **There's little to maintain.** The script is under 500 lines, so you can read all of it before you run it, and your quota goes to your questions, not to upkeep.
- **Newer models need less structure.** Anthropic's [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) shows how structure that helped older models, such as fixed steps, set roles, and a review of every action, can now add cost without better results. This loop gives each agent a goal, what a finished answer looks like, and general tools. The agent decides the rest.
- **Agents don't need to talk to each other.** Each one reads the board and the log, does one piece of work, adds what it learned, and stops. The next agent starts fresh.
- **You stay in control.** What's running and what comes next are on one page that you can edit. A bigger system can get a lot done while you lose track of it.

## Before you start

- **It spends your quota and acts while you're away.** Agents run on Opus in Claude Code's auto permission mode, for up to three hours each. They can read and write files, run programs, and use the web as you. The rules tell them not to spend money, contact anyone, or publish, but those are instructions, not a lock. Use a separate user account or machine if it holds anything you'd mind them seeing.
- **Agents may change the loop itself.** An edit to `loop` takes effect within a minute, and that script runs as you, outside Claude's permission checks. To discourage it, remove the "Improving the loop" section from `CLAUDE.md`. That's an instruction too, not a lock.
- **Web pages can carry hostile instructions.** The rules tell agents to treat what they read as material. That lowers the risk and doesn't remove it.
- **You need** a Mac or Linux computer, Python 3.11 or later, git, Claude Code with background agents (`claude --bg`), and 20 GB of free disk. `claude` must be in `~/.local/bin`, `/opt/homebrew/bin`, or `/usr/local/bin`.
- **You need a subscription plan that reports its usage limits.** The loop starts nothing without a reading. It won't work with an API key alone.
- **We've only run it on a Mac.** This cleaned-up copy passes its tests, but they use a stand-in for Claude.

## Set up

1. **Copy it into its own folder** and run the tests. They take under a minute and use no quota. Every line should start with `ok`.
   ```sh
   git clone https://github.com/Lingnik/small-agent-loop.git
   cd small-agent-loop
   python3 test_loop.py | grep -E '^(ok|FAIL)'
   ```
2. **Point the status line at this folder.** In `.claude/settings.json`, replace `/FULL/PATH/TO` with the real path. The status line is how the loop learns your quota.
3. **Open Claude Code here once:** run `claude`, accept the folder, sign in if it asks, and send any short message. Then quit. The bottom line should have shown your week and five-hour use, and `quota.jsonl` should exist.
4. **Write your board.** Replace the sample goal and items in `board.md`. Say what you want to know, why, and what a good enough answer looks like. Or keep the sample for a first run. Each item needs a heading and a status in this form, in lower case, and `./loop status` lists any it had to skip:
   ```
   ## short-id: The question, on one line
   status: ready
   **Want:** what you want to know
   **Why:** what it would change
   **Done:** what a finished answer includes
   **Check:** who checks it, or "none"
   ```
5. **Read `CLAUDE.md`.** Every agent follows it. The last section lists what needs your yes.
6. **Commit your changes.** After each agent, the loop commits everything in the folder that `.gitignore` doesn't list, so keep passwords and private files out of it.

## Use it

| You want to | Do this |
|---|---|
| Start it | `./loop start` |
| See what's running, the quota, and the board | `./loop status` |
| Watch an agent | `claude attach ID`, with the ID from `status` |
| Read results | `work/<item>/report.md`, and `log.md` for what each agent learned |
| Steer it | Edit `board.md`. A note at the top reaches every later agent |
| Give it a task | Add an item with `status: ready`. Those go before work the agents choose |
| Answer a blocked item | Write your answer under it, then `./loop set ITEM ready` |
| Stop it | `./loop stop`. Agents at work finish, but nothing enforces their time limit |
| Stop everything now | `./loop stop --now`. Their items go back on the board |

The loop doesn't start itself after a restart of the computer.

## How it decides

- **When to start an agent:** only if the share of your weekly quota used is below the share of the week that has passed, and the five-hour limit is under 60% used. It checks only before a start, so agents already at work can still take you past that line. Just after a weekly reset, it may wait up to half a day for a fresh reading.
- **How many at once:** one. Raise `AGENTS` in `loop` once you trust it.
- **What goes first:** items marked `ready` or `check`. When none are waiting, an agent chooses its own work.
- **Several goals:** name them in `GOALS` in `loop`, explain each on the board, and add `goal: name` under an item's status. They take turns.
- **If nothing is worth doing,** an agent says so, and the loop waits an hour before asking again.

## License

MIT. See [LICENSE](LICENSE).
