---
artefact:id: P09-UTP-001
artefact:version: 1.0.0
artefact:as-of: 2026-12-24
artefact:review-date: 2027-02-20
project: P09 AI Capability Governance and Implementation
grade: G3
profile: public sector > personal public good (content under CC BY 4.0)
---

# Usability test pack: round 1

Everything needed to watch people use the portal. Nobody has yet been watched using it, so treat the design as untested.
This pack follows the research scope in [the user research bundle](02-ur-bundle.md).

## What we want to find out

1. Can people find a right answer without help, and how long does it take?
2. Do they understand what the portal is, and that it is not official guidance?
3. Where do they go wrong: words, search, contents list or page layout?

## Who to ask

At least 6 people per round:

- 2 or more from arm's length bodies
- 2 or more disabled people, including someone who uses a screen reader or only a keyboard
- 2 or more who do not work in data or technology
- 1 or more who decides on or buys AI tools

Half on a phone and half on a laptop. Nobody who has worked on the portal.

## Before the session

- Give people the information in "What to tell people" at least two days ahead.
- Ask what they need to take part: a different time, more breaks, their own device, an interpreter.
- Check that the live site opens and that search works.
- Give each person a code, such as R1-03. Keep the list that links codes to people outside this repository.

## What to tell people

> We are testing the site, not you. You will try five short tasks and say aloud what you are thinking. It takes about 40
> minutes. The site is a personal project, not official guidance.
>
> Taking part is your choice. You can skip a task, stop at any time or ask us to remove your notes within 14 days, and you do not
> need to give a reason. We write down what you do and say, under a code, not your name. We will not record sound or
> video. We publish only general findings. Please do not mention anything sensitive about your work.
>
> Are you happy to go ahead?

Write down the yes and the date, next to the code. If the organisation has its own consent form, use that instead.

## Session plan (40 minutes)

| Minutes | What happens |
| --- | --- |
| 0 to 5 | Welcome, consent, and "What do you do when you have a question about using AI at work?" |
| 5 to 8 | Front page only: "Without clicking, what is this, who is it for, and who made it?" |
| 8 to 32 | The five tasks, in a different order for each person |
| 32 to 38 | "What was hardest? What did you expect that was not there? Would you use this at work? Why?" |
| 38 to 40 | Thanks, and what happens next |

## The tasks

Read the situation aloud. Do not use the portal's own words for the answer. Start each task from the front page.

| Task | Situation | Counts as success |
| --- | --- | --- |
| T1 | "A colleague wants to paste a draft policy paper into a free chatbot. What would you tell them?" | Says not to, unless it is published or cleared for publication |
| T2 | "You have a meeting tomorrow and someone wants an AI tool to take the notes. Is that all right?" | Says to check with security first, and that outside tools may not be allowed |
| T3 | "Your team used AI to write a briefing. How much checking does it need?" | Reaches the human review tool and gets a level |
| T4 | "You are asked to write down an AI agent your team has built. What should you record?" | Reaches the register or agent chapter and names two or more things to record |
| T5 | "Something in an AI answer has caused harm. Who should know?" | Names the service owner or incident route |

Stop a task after four minutes, or sooner if the person wants to. Say "Let us leave that one", not "You did not finish".

## Score sheet (one row per person per task)

| Code | Device | Assistive technology | Task | Result (alone, with a hint, not found) | Seconds | First thing they tried | Wrong turns | How sure they are (1 to 5) | Their words |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1-01 | phone | none | T1 | | | | | | |

"Sure but wrong" matters most: a person who is confident in a wrong answer about sensitive information is a safety problem.

## What would change our minds

Set before the round, so that the results decide and not the author. With 6 people these are warning signs, not statistics.

| If this happens | Then |
| --- | --- |
| 2 or more people get T1 or T2 wrong, or are sure of a wrong answer | Fix the answer or its position before any other work |
| Fewer than 4 of 6 finish a task alone | Change that route and test it again |
| 2 or more think it is official guidance | Make the notice on the front page more prominent |
| Any task cannot be done by keyboard or screen reader | Treat it as a defect and fix it first |
| Most people start with search | Put the next effort into search, not the menus |

## After the round

1. Remove anything that could identify a person or their organisation.
2. Publish themes and counts in the user research bundle, with session codes only.
3. Raise an issue for each problem, worst first.
4. Re-read all 16 common answers against their sources, and update the "checked" date in `data/questions.json`.

## Limits

Six people will show the worst problems, not how common they are. People who volunteer from an AI community know more
than most, so recruit outside it too. A facilitator who built the portal will be tempted to help: ask someone else to run
at least two sessions.
