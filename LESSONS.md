# Lessons

What we learned in the loop's first two and a half days. The loop's agents don't need to read this.

## Design

- **Let the agents choose the work.** Our first version ran a list that a supervisor wrote. It stopped when the list did, and sat idle for 13 hours. Now each agent picks its own question. The owner steers by editing the board.
- **The script claims the item, not the agent.** It's the only thing that starts agents, and claims are made under a lock, so two agents can't take the same one.
- **An item's status on the board is the signal that work finished.** A session can look done while it waits for its own background command.
- **Two tries, then blocked.** Otherwise an item that crashes agents would use up the quota overnight.
- **Test with a stand-in `claude` command.** It covers retries, quota holds, and simultaneous edits in about a minute, at no cost.
- **Give agents a clean environment.** The shell that starts the loop can hold tokens. `loop` passes on a short list of variables and nothing else.
- **Keep `worktree.bgIsolation` set to "none".** Otherwise each background agent edits its own copy of the board.

## Checking

- **A second agent is worth its cost when it redoes the work first and reads the original after.** Early on, 42 of 155 checks sent the work back because its main claim had to change.
- **Two agents can still share a mistake.** In a blind recheck of 12 reports that had passed, one had a wrong headline, and both its author and its checker had a hand in it. The rechecks caught only three of five faults we already knew about. Open the source before anything important rides on a number.
- **Set the pass mark before looking.** It makes a "no" easy to accept.
- **The log can spoil a blind check,** because every agent reads it first. Keep hints in the item's folder.
- **Look for earlier work before building on an idea.** One $2 search found that a result had been known for decades. It ran after the expensive items, and should have come first.

## Steering

- **Test the owner's first condition first.** Ours was in the original request, in one plain sentence. Agents tested what was easy to count instead, in 66 reports, and the owner noticed before we did. Checkers don't catch this, because they test a report against its own rules. Every week, set each sentence of the request beside what the agents measure.
- **Ask early for whatever only the owner can give.** The loop once ran dry in three and a half hours because everything was waiting on one person overnight.
- **The owner becomes the limit.** We finished more than anyone could read. A short list of results, best first, beats a full one. Once results pile up, give each subject a lead, and have a stranger read each handoff before it goes out.

## Running

- **What one agent run costs** at list price, over 381 runs: P50 $2.98, P75 $4.96, P90 $9.70. Minutes: P50 10, P75 21, P90 42.
- **A few items cost far more than the rest.** The costliest tenth of runs made up 44% of the spending. Our costliest item, $151, tested the second-best idea.
- **An agent that waits with `while pgrep -f name` finds itself and never stops.** One lost three hours. Use a background command.
- **An agent can stall on a permission prompt that nobody sees.** Look at any agent that has been quiet for 10 minutes.
- **Keep scratch folders out of git from the first day,** and log the error from every step.

## Keeping it small

- **Before you add a rule, remove one.** Another loop's main page grew to 9,400 words. Its owner cut it to 2,500, and little had to come back. Ours has a limit of 700.
- **Most lessons belong in a file that agents open when they need it,** not in the page that every agent reads.
