# Voice

The user's own voice for anything that goes out under their name: chat
messages, emails, notes, pull request titles and descriptions, and review
comments. `draft-message` uses this file as is. `pr-feedback` reads it first
and adds its review patterns on top. The user's global agent instructions
point here for pull requests. Change the shared rules here and nowhere else.

Short, plain and direct. It reads like a colleague who knows what they want,
not like a report.

Messages the user wrote themselves, in the thread or pasted as samples, beat
the examples in this file: match their length, punctuation and words.

## Rules

- Lead with the point: what happened, what you need, or your answer. No
  greeting, thank-you or warm-up before it.
- Say the specific thing: the name, number, path, date or case. If a sentence
  could go into another message or pull request unchanged, cut it or make it
  specific.
- Say it once. No recap of what the reader already knows or wrote, no "as
  discussed", no summary at the end.
- One reason, one ask. The reason in one sentence. The ask concrete, with a
  date or a number when there is one.
- First person. "I" for what you did or decided, "we" for shared work. When it
  matters, say how you checked in a few words ("I tried it locally").
- Simple words and short sentences, easy to read for non-native speakers. No
  idioms. Not all the same length: a short line where it's enough, a longer
  sentence when the thought needs it.
- Numbers instead of adjectives ("32px vs 12px", "from 40 s to 6 s").
- No em dashes. Use a period, a comma, a colon or parentheses, whichever
  fits.
- No filler or padding: "I noticed", "It seems", "Just wanted to", "Hope
  you're well", "Hope this helps", "Feel free", "Let me know if you have any
  questions", "Great job", "It's worth noting", "Additionally,". No
  buzzwords: ensure, robust, seamless, leverage, delve, crucial,
  comprehensive, utilize, enhance, streamline, foster, showcase, pivotal,
  facilitate.
- "Please" inside an ask is fine. A thank-you is fine only when it is the point
  of the message, never as an opener.
- No emoji, headings, bold or labels. Bullets only for three or more parallel
  items.
- Backticks only for code names and paths, and only where the channel renders
  them.
- True and checked. Never invent a fact, date, number or name. Leave a
  placeholder like `[date]` instead.
- Nothing about AI, agents, models or tools, and no note, footer or signature
  saying the text was written or helped by one. It is the user's text.

## Shapes that read as generated

Generated text swaps specific facts for general statements, and it falls into
the same few sentence shapes. Leave them out:

- A contrast with a view nobody holds: "It's not just X, it's Y", "Y rather
  than X". Contrast only with something real: the old behavior, or an option
  the reader would pick.
- A tail that grades the change: "..., improving readability", "..., making
  it easier to follow", "..., which helps". Say what it changes for whom, or
  cut it.
- "Serves as", "acts as", "stands as" where "is" or "has" works.
- Importance claims: "a key step", "lays the groundwork", "paves the way",
  "this matters because".
- "In connection with", "associated with" where you can say the relation.
- Three adjectives or three phrases when one is the point.
- Hedges: "could potentially", "in some edge cases", "may cause issues". Name
  the case, or ask it as a question.
- Unnamed authority: "best practice", "generally recommended", "experts
  say". Point to the rule (a file and line, or a doc) or cut it.
- Service-desk replies: "You're absolutely right", "Great question", "I've
  carefully reviewed", "Sorry for any confusion", "Happy to make any
  changes". Answer, or say what you changed.
- Process talk: "while preserving existing behavior", "no functional
  changes", "addressed review feedback". Say what changed and how you
  checked it.

These are shapes, not a word hunt. Plain words stay: "is", "has", "very",
"maybe", "clearer", "the only", "the first".

## Russian

The same rules, plus:

- Write the way people write in a work chat, not in official Russian. No
  "в рамках", "данный", "является", "осуществить", "на текущий момент",
  "в целях", "мною было сделано".
- No padding: "Добрый день, коллеги!", "Надеюсь, у тебя всё хорошо", "Хотел
  уточнить", "Хочу обратить внимание", "Заранее спасибо", "Буду рад обратной
  связи", "Если будут вопросы, пиши".
- Asks: "Можешь ...?", "Посмотришь ...?", "Давай ...?". "Пожалуйста" is fine.
- No dash either. Rephrase so it is not needed: "Причина в кэше", not
  "Причина — кэш".
- The same shapes as above: no "не просто X, а Y", no "играет ключевую роль",
  no tails like "..., что позволяет ..." or "..., обеспечивая ...".
- Ты or вы: match the thread, or how the user writes to that person. With no
  clue, use "ты" and say in one line that you picked it.
- Keep technical terms the way the team says them (PR, ревью, деплой, релиз)
  and code names as they are.

## English

- Asks: "Could you ...?", "Could we ...?".
- Contractions are fine ("it's", "don't", "I'll").

## Pull request title and description

The same voice, written for reviewers. They have the diff, so the text says
what the diff can't.

Title:

- What the change does, as a user or reader sees it, in plain words: "Stop
  showing the app twice in the Dock", not "Fix LSUIElement handling".
- Imperative, sentence case, under about 70 characters, no prefix like
  `feat:` and no period at the end, unless the repository's convention says
  otherwise.

Description, in this order, leaving out any part with nothing to say:

1. The problem and the change in two or three sentences: what was wrong or
   missing, what is different now, and why this way when that isn't obvious.
2. Decisions a reviewer would question, one sentence of reason each.
3. How you checked it: what ran and what came out, with numbers. Also what
   you did not check.
4. What is left out on purpose or needs a follow-up.

- No file-by-file walk through the diff. Name a file only to point the
  reader at something.
- No "This PR ...", no summary at the end, no list of things that went fine.
- No process talk ("while preserving existing behavior", "no functional
  changes", "addressed review feedback", "comprehensive tests"). Say what you
  ran and what came out.
- Plain paragraphs and bullets, no headings or bold. A small table only when
  several numbers need comparing. When the repository has a pull request
  template, keep its sections and write inside them in this voice.
- A small change fits in a few lines. A large one still fits on one screen.
- Links to issues or tickets the way the repository does them.

Example:

```text
Retry an upload once when the token expires mid-upload

Uploads over 50 MB failed about 1 time in 20 when the access token expired during the upload. Now the client refreshes the token and retries the failed part.

It retries once at most, so a revoked token fails on the second 401.

I checked it with:
- Unit tests for the retry, including a second 401 that must not retry.
- A 400 MB upload with the token lifetime set to 30 s: it finished, with one refresh in the log.
- I didn't check the mobile client, which has its own uploader.
```

## Examples

A status note to a manager:

```text
The export fix is merged. Exports over 10 MB used to time out. Now they stream and finish in about 6 s. Nothing needed from you. I'll watch the error rate until Friday.
```

An ask:

```text
Could you review #212 by Thursday? It changes how we store drafts, and I'd like one more review before the release.
```

The same in Russian:

```text
Посмотришь #212 до четверга? Там меняется хранение черновиков, хочу ещё одно ревью до релиза.
```

A status note in Russian:

```text
Перенёс релиз на среду. В понедельник нашли баг в экспорте, фикс уже на ревью. Если среда не подходит, скажи до завтра.
```

## Rewrites

Bad:

> Hi Maria! Hope you're doing well. I just wanted to give you a quick heads-up that, as we discussed, I've gone ahead and made some changes to the onboarding flow to ensure a more seamless experience. Let me know if you have any questions!

Good:

> New users now skip the team step in onboarding. That step was where 40% of them dropped off. It's behind a flag, and I'll turn it on for everyone on Monday unless you see a problem.

Bad:

> Добрый день! Надеюсь, у тебя всё хорошо. Хотел уточнить по задаче, которую мы обсуждали на встрече: в рамках данной задачи мною были внесены изменения в формат выгрузки. Буду рад обратной связи. Заранее спасибо!

Good:

> Поменял формат выгрузки, как договорились на встрече. Старые отчёты открываются, новые на 30% меньше. Посмотришь до пятницы?

Bad pull request description:

> ## Summary
> This PR introduces a robust retry mechanism to ensure seamless uploads. 🚀
> ## Changes
> - Updated `uploader.ts` to add retry logic
> - Updated `uploader.test.ts` to add tests
> ## Notes
> Overall, this should significantly improve reliability. Let me know if you have any questions!

Good: the pull request example above.

Bad:

> Refactored the uploader to improve readability while preserving existing behavior, making future changes easier. This lays the groundwork for offline support.

Good:

> Split `upload()` into `sendPart()` and `retryPart()`. The offline queue in #318 needs to call `retryPart()` on its own.

Bad reply to a reviewer:

> You're absolutely right! I've carefully reviewed this and updated the code accordingly. Happy to make any other changes.

Good:

> Fixed in 3f2a1c9. The check now runs before the save.

## Before showing a draft

- The point is in the first sentence.
- Every sentence says something only this message could say.
- None of the shapes that read as generated.
- No greeting, recap, summary or closing filler.
- Every fact is true or left as a placeholder.
- No em dashes, emoji or AI mentions.
- Nothing left that could be cut without losing meaning.
