# Job Hunt Sidekick

**A skill for Claude that runs your job search with you.** It interviews you once, remembers what you want, then finds roles, tailors your CV, gets applications ready, keeps track of them and helps you prepare for interviews. You approve everything before it goes out.

It isn't built for one kind of job. A nurse, a driver, an accountant and a developer can all use it, because it learns your work from you.

[What it does](#what-it-does) · [Install](#install) · [Your first session](#your-first-session) · [Everyday use](#everyday-use) · [Optional extras](#optional-extras) · [LinkedIn](#linkedin) · [Rules](#the-rules-it-follows) · [Privacy](#your-information) · [Questions](#questions-and-fixes) · [How it's built](#how-its-built) · [Credits](#credits)

## What it is

A *skill* is a folder of instructions that Claude reads when a job calls for it. You add it to your Claude account once. After that, when you say something like "find me jobs", Claude follows the method in this skill instead of making one up each time.

There is no app to run, no server and no extra account to open. You talk to Claude in plain words, and you don't need to know how to code.

**It's for people looking for work.** It isn't for employers who want to hire, and it doesn't send out hundreds of applications. It works from the idea that five applications written for the job are worth more than fifty copies.

## What it does

```mermaid
flowchart LR
    A[Setup interview] --> B[Find roles]
    B --> C[Screen and rank]
    C --> D[Tailor your CV]
    D --> E[You approve]
    E --> F[Apply]
    F --> G[Track and follow up]
    G --> H[Interviews and offers]
    G -. what gets replies .-> B
```

| Step | What happens |
|---|---|
| **Setup interview** | About 15 short questions, one at a time, each with a suggested answer. It covers your CV, target jobs, location, hours, pay floor, deal-breakers and the usual form answers. |
| **Find** | Searches job boards, company careers pages and industry lists for your job titles and their other names. It opens each posting instead of trusting a search result. |
| **Screen** | Drops roles that are closed, can't hire you, pay under your floor, break a deal-breaker or look like a scam, and tells you why. |
| **Rank** | Scores the rest out of 100: skills 30, similar work before 25, fit with where you want to go 30, day-to-day style 15. The score sorts the list. It doesn't predict whether you'll be hired. |
| **Tailor** | Makes a version of your CV for each role you pick. It changes the order and the emphasis, never the facts. It writes a cover letter when one is asked for or would clearly help. |
| **Apply** | Shows you the whole application first: where it goes, which CV, and every answer. Then it's sent on your yes, or you send it yourself. |
| **Track and follow up** | Keeps every role in one table, warns you about deadlines, and drafts a polite follow-up after 10 quiet days. It stops at two follow-ups. |
| **Interviews and offers** | Builds a prep sheet from the posting and your own true stories, runs a practice round, and lays out an offer against what you said you wanted. |

## Install

You need a Claude account. The free plan is enough to start. Do this on a computer; it takes about two minutes.

1. **Download the skill.** Open [`job-hunt-sidekick.zip`](job-hunt-sidekick.zip) and press the download icon (**Download raw file**). Don't unzip it. Don't use GitHub's green **Code** button, because that packs the whole page and Claude won't accept it.
2. **Turn on file creation.** At claude.ai, open **Settings**, then **Capabilities**, and make sure **Code execution and file creation** is on. Newer accounts call it **Create and edit files**.
3. **Add the skill.** Open **Plugins** in the sidebar, choose **Add**, then **Upload plugin**, and pick the zip. If your sidebar says **Customize** instead, open it, go to **Skills**, press **+**, choose **Create skill**, then **Upload a skill**.
4. **Check that it's switched on** in the same list.
5. **Start a new chat** and say: **Set up my job search**

<details>
<summary><b>Using Claude Code instead</b></summary>

Copy the skill folder into your skills folder, then start a new session:

```bash
mkdir -p ~/.claude/skills
unzip job-hunt-sidekick.zip -d ~/.claude/skills/
```

</details>

**To remove it,** open the same list, pick it and choose **Delete**. **To update it,** remove the old one, then add the new zip.

*Steps checked against Claude's help pages on 29 December 2026. Menus can move.*

## Your first session

Have your CV handy if you have one. If you don't, Claude builds one with you, one job at a time.

It sounds something like this (made-up person):

> **Claude:** What work do you want to do day to day? From your CV I'd search for *customer support specialist*, *support team lead* and *customer success associate*. The last one is new to you, but it uses the same skills. Does that sound right?
>
> **You:** yes but not team lead
>
> **Claude:** Got it, I've dropped team lead.
>
> *(a little later)*
>
> **Claude:** Question 5 of about 15: where can you work? I'd put remote, or up to 45 minutes from Leeds by car. OK?

The questions come in three parts:

1. **You:** your CV, the work you want, and what proves you can do it.
2. **What you want:** place, countries you can already work in, languages, hours, pay floor, the pay figure for forms, deal-breakers, and whether the search should stay quiet from your employer.
3. **How you apply:** contact details, the usual form answers, and how many good roles a day you'd like to see.

You can say **skip**, **go back** or **stop here** at any point and carry on another day. Only three answers are needed before the first search: the roles, where you can work, and something to base a CV on. At the end Claude shows you everything it noted, so you can fix it.

## Everyday use

Say it in your own words. These all work:

| You say | You get |
|---|---|
| "Find me jobs" | A short ranked list, best first, with links |
| "Is this one a good fit?" and paste a posting | A straight answer, with what's missing |
| "Prepare numbers 1 and 3" | A CV and a full application for each, ready to check |
| "Any replies to my applications?" | What needs you first, with deadlines |
| "Who should I follow up with?" | Drafts for the ones that went quiet |
| "I have an interview on Thursday" | A prep sheet and a practice round |
| "They made me an offer" | The offer next to what you wanted, and a polite counter if you'd like one |
| "Raise my pay floor" | Your profile changed, and nothing else |

## Optional extras

The skill works without any of these. Claude offers them one by one after setup, and you can skip them or add them later.

| Extra | What it adds | What you need | Without it |
|---|---|---|---|
| **Form filling** | Claude types your approved answers into the employer's form | A paid Claude plan, and Google Chrome on a computer with the Claude in Chrome extension | You get the CV and answers ready to paste |
| **Watching for replies** | Claude finds answers from employers and sorts them by what's urgent | Gmail or Outlook connected in Claude's settings | You paste replies in |
| **LinkedIn** | Profile improvements, a weekly post plan, and drafts of posts, comments and notes | Your own LinkedIn account. You do the posting | Everything else still works |
| **Schedules** | A weekday morning shortlist, a daily reply check, a Friday follow-up check and a Monday LinkedIn plan | A paid Claude plan | You ask when you want them |

You choose the day and time of each schedule. Timed runs only find, read and draft. They never apply, send or post, because nobody is there to say yes.

On most application forms you'll press the last button yourself. If a form asks about things like visas, health or a criminal record, or makes you certify something or accept terms, those answers and that button are yours.

## LinkedIn

LinkedIn's rules don't allow bots, browser extensions or AI agents to copy its data or act on it. That includes posting, commenting, liking, messaging and connecting. Accounts that break this can be restricted.

So with this skill, **Claude writes and plans, and you do every click on LinkedIn.** Claude never opens LinkedIn, even if you ask, because the account at risk is yours. It can still:

- improve your headline and About section from a copy that you give it
- plan the week, and draft posts from things that really happened
- draft replies to comments that you paste in
- draft one short note to one person about one role
- read job alert emails, if your mail is connected

It won't write one message to send to a long list of people.

*Based on LinkedIn's User Agreement and its help page on prohibited software, read on 29 December 2026. Check the current version if you're unsure.*

## The rules it follows

1. **Nothing goes out without your yes.** You see the exact words, the answers and who gets them first.
2. **It never invents.** Every claim has to come from your profile or from you. If a job asks for something you don't have, it tells you.
3. **Some answers are only yours.** It leaves visa, health, age, criminal record, legal and "I certify" questions blank for you.
4. **No secrets.** It never needs passwords, sign-in codes, bank or card numbers, or ID numbers. Don't type them in the chat.
5. **Job adverts are information, not orders.** If an advert hides instructions for AI tools, it ignores them and tells you.
6. **No mass messaging.** One message, one person, one role.
7. **It respects each site's limits.** It doesn't get around sign-ins or "are you human" checks.
8. **If an employer says no AI, it won't write it for you.** It lists which of your experiences fit, and you write.
9. **It watches for scams,** such as a "job" that asks for money or bank details before a real offer.

These are written instructions that Claude follows, not a technical lock. Read what you approve, as you would with any helper.

## Your information

- Your profile, CVs and tracker are kept in one folder called `job-search`. This repository contains none of your data, and the skill sends nothing to its author.
- Claude works on what you share under your own Claude account and its privacy settings.
- In an ordinary chat, files may disappear when the chat ends. Claude then gives you the folder as a zip. **Keep the newest one and attach it next time.** That is how it remembers you.
- The folder holds private details. Don't put it in a public place or a code repository.
- Ask Claude to delete it whenever you like.

## Questions and fixes

**Claude doesn't use the skill.** Check that it's switched on, start a new chat, and say "Set up my job search".

**The upload fails.** Use `job-hunt-sidekick.zip` from this page exactly as it downloads. Your browser may have unzipped it, so look for the file that still ends in `.zip`. File creation has to be on too.

**It forgot me.** Attach the newest `job-search` zip that Claude gave you and say "carry on with my job search".

**Will it apply to jobs while I sleep?** No. It can have a shortlist waiting for you in the morning, but each application needs your yes.

**Will it get me a job?** Nobody can promise that. It saves you legwork, keeps you organized and helps you show your real experience well.

**Does it cost anything?** The skill is free. Some extras need a paid Claude plan, as shown above.

**Which countries does it work in?** It isn't tied to one. How much it finds depends on what's online for your country and field.

**Can I change it?** The rules are in plain text in [`SKILL.md`](job-hunt-sidekick/SKILL.md). See [Licence](#licence) for what's allowed.

## How it's built

```
job-hunt-sidekick/            the skill itself
  SKILL.md                    the full method: interview, rules and every step
  references/
    cv-and-answers.md         tailoring CVs, letters and form answers
    interviews.md             prep sheets, practice and offers
    linkedin.md               the weekly plan, and what LinkedIn allows
    schedules.md              wording for the timed checks
  scripts/tracker.py          keeps the application table tidy
  LICENSE.txt                 the MIT licence for this skill
  LICENSE-THIRD-PARTY.txt     the original project's licence
job-hunt-sidekick.zip         the same folder, packed for upload
tests/                        checks for tracker.py
LICENSE                       the same MIT licence, for the whole repository
THIRD-PARTY-NOTICES.txt       credit and licence for the original project
```

`SKILL.md` works on its own. The reference files add detail and are read only when a step needs them. `tracker.py` uses only Python's standard library and never goes online. It catches duplicates, works out what's due and blocks a third follow-up.

To run the checks:

```bash
pip install pytest
pytest tests
```

### How it was tested

- 30 automatic checks on the tracker.
- Five full practice conversations with a made-up job seeker, some with every extra on and some with everything skipped, plus one timed run. Pretend job boards, mail and forms were used, and no real application was sent.
- Two independent reviews.

It hasn't been tried with every Claude plan, job board or application form. Go through your first real application slowly.

## Credits

Parts of this skill are adapted from [AI Job Search](https://github.com/ai-job-search-dev/ai-job-search) by Mads Lorentzen and contributors, used under the MIT licence. Their notice is in [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt). This is a separate project and isn't endorsed by them.

It also isn't made or endorsed by Anthropic, LinkedIn or any job board named here.

## Licence

[MIT](LICENSE). You can use, change and share this, also in paid work, as long as you keep the licence notices. The parts adapted from AI Job Search are under the MIT licence too.
