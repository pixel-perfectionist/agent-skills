---
name: draft-message
description: Draft the user's own messages in their voice, in Russian or English. Covers Teams or Slack DMs and replies, emails, notes to a manager or colleagues, and status updates. The voice is short, plain and first person, straight to the point, with no recap, filler or padding of pleasantries. Only drafts the text and never sends it. Use whenever the user asks to write, reply to, answer, rewrite or shorten a message for someone, for example "reply to Sam that I'll look tomorrow", "write my manager a note about the release change", "draft an email to the vendor", "напиши Саше, что я посмотрю завтра", "ответь ему в Teams", "набросай письмо руководителю", even when they don't say "draft". Also drafts pull request titles and descriptions when asked ("write the PR description"). Not for review comments on someone else's pull request (pr-feedback), docs or commit messages.
---

# Draft message

Write a message the user will send themselves, in their voice. Show it in
chat. Never send it.

## Voice

Read [references/voice.md](references/voice.md) before writing. It is the
user's voice for everything that goes out under their name, and `pr-feedback`
builds its review comments on the same file and the same lint. Change the
voice there, not in this file.

## Before writing

Get these from the request and any pasted thread:

- Who it is for and where it goes (chat or email). This sets length and form.
- The point: what happened, what the user needs, or their answer.
- The facts: numbers, dates, names, links. Use only what the user gave or what
  you can check in the conversation or the files at hand. Never invent one.
  Put a placeholder like `[date]` in its place and say what is missing.

Ask a question only when you can't tell what the message should say. For a
missing fact, use a placeholder instead of asking.

## Language

1. The language the user names for the message or for the recipient.
2. Otherwise, when replying to a pasted message, the language of that message.
3. Otherwise, the language the user wrote the request in.

Don't mix languages in one message, except technical terms and code names the
team uses as they are.

## Form

- Chat (Teams, Slack): one to four short sentences. No greeting and no
  sign-off. A line break only between separate points.
- Email: a subject line when it starts a new thread, a few words that say the
  point. Open with the name alone ("Sam," or "Олег,") or with nothing. Short
  paragraphs. No closing line. The user's signature covers it.
- Note to a manager: what changed, why in one sentence, and what it means for
  them or what you need from them, with a date when there is one.
- Pull request title and description: follow that section of the voice file.
  Put the title on the first line of the block. Creating the pull request is
  not part of this skill.
- Reply: answer first. Don't restate their message.
- Rewriting or shortening the user's own text: keep their facts and their
  wording where it already works, and cut the rest.

## Check

This skill's folder is `<skill>`. Before showing the draft, run it through
the voice lint:

```bash
python3 <skill>/scripts/voice_lint.py <<'EOF'
<the draft>
EOF
```

Fix every error. Fix each warning unless the wording is deliberate, for
example when the message is about a model or quotes someone. Then read the
draft against the checklist at the end of the voice file. The lint catches
wording; only reading catches a sentence that could fit any message.

## Output

- One draft in a fenced `text` block so it copies cleanly. For an email, put
  `Subject: ...` on the first line of the block.
- After the block, at most one short line, in the language the user wrote to
  you in: placeholders to fill, something in their message the draft leaves
  unanswered (don't answer it yourself), or a choice they may want to flip (ты
  or вы, the language). Nothing else. No notes on style and no alternative
  versions unless asked.

## Never send

This skill only drafts. Don't call any tool that sends, posts, replies or
forwards (mail, Teams, Slack, GitHub comments), even when one is connected. If
the user asks to send it, give them the final text and leave the sending to
them. Put it in a mail app's drafts only when the user asks for exactly that.

The text is the user's. No note, footer or signature saying it was written or
helped by AI, an agent or a tool.
