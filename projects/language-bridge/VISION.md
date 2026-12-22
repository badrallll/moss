# Гүүр (Bridge): vision

*Working name. Status: draft, 2026-12-22.*

## Vision

**Any Mongolian can learn a new language directly from Mongolian, for free.**

## The problem

Many language courses explain things in English. A Mongolian who wants to learn
Japanese often has to understand English first, so they learn through a second
foreign language.

They also miss a real advantage. Mongolian and Japanese sentences are built in a
very similar way, and an English-based course never points that out:

| Mongolian | Би | Токио**д** | амьдардаг |
|---|---|---|---|
| Japanese | 私は | 東京**に** | 住んでいます |

The word order is the same, and `-д` does the job of `に`.

## The big idea: you already know it

Mongolian changes a word by adding endings. So does Japanese. A learner who knows
`унших` already understands what each Japanese form is for:

| Meaning | Mongolian | Japanese | Lesson |
|---|---|---|---|
| read | унш**ина** | 読み**ます** | 6 |
| want to read | унш**маар** байна | 読み**たい** | 13 |
| is reading | унш**иж** байна | 読ん**で**います | 14 |
| does not read | унш**ихгүй** | 読ま**ない** | 17 |
| if (someone) reads | унш**вал** | 読ん**だら** | 25 |
| make (someone) read | унш**уулах** | 読ま**せる** | 48 |

*Draft from memory. Forms and lesson numbers need a reviewer's check.*

Every lesson starts from a Mongolian sentence and changes it into Japanese piece by piece.

## What we are building

An open course and a **website designed for computers first**. Each lesson has four steps:

1. **Words:** learn a small set of new words.
2. **Forms:** change those words, next to the matching Mongolian endings.
3. **Sentences:** turn a Mongolian sentence into Japanese, piece by piece.
4. **Check:** a few quick questions.

### Exams

There is an exam after every 8 lessons, and 24 lessons make one level:

| Level | Lessons | Exam after |
|---|---|---|
| N5 | 1-24 | 8, 16, 24 (level exam) |
| N4 | 25-48, then 49-50 | 32, 40, 50 (level exam) |

Exams use new sentences, not ones seen in lessons. A learner who does not pass
sees which words or forms were weak, practises those, and takes a new exam.
Later lessons are never locked.

Levels are approximate. The official JLPT also tests kanji, reading and listening,
so passing a Гүүр exam does not mean passing the JLPT.

## Who it is for

- **First:** Mongolians learning Japanese alone, from zero. The site must explain everything itself.
- **Also:** Mongolians preparing for HSK (Chinese) or IELTS (English).
- **Later:** learners using Minna no Nihongo in a class.

## Principles

1. **Mongolian first.** Every explanation is written for a Mongolian speaker, not translated from an English course.
2. **Free and open.** No paywall, no ads. Anyone can reuse the code and lessons.
3. **Checked by people.** AI may help draft, but a lesson is marked "checked" only after someone who knows both languages reviews it.
4. **Easy to open.** Runs in a browser with no account. Computers come first, phones later.
5. **Private.** Progress stays on the learner's device.
6. **Lessons are data.** Content lives in plain files, so a teacher can add a lesson without writing code.

## What we will not do

- Start full lesson courses in several languages at once. Japanese lessons come first; Chinese and English begin as exam practice.
- Chase streaks, points or screen time instead of learning.
- Replace teachers or promise exam results.
- Copy sentences, exercises, pictures or audio from textbooks or other apps.

## Roadmap

The course follows the grammar order of **Minna no Nihongo Beginner (みんなの日本語 初級)**:
50 lessons in two books. Гүүр works on its own, and also beside the book or a class.

| Stage | Covers | Move on when |
|---|---|---|
| 0. Demo | One lesson with all four steps | 3 people finish it without help |
| 1. First block | Kana, lessons 1-8 and the first exam | At least 3 of 5 test learners finish the exam |
| 2. N5 | Lessons 9-24, two more exams, daily review | 3 or more regular reviewers or contributors |
| 3. N4 | Lessons 25-50 and three exams | New lessons are added without the founder writing them |
| 4. English and Chinese courses | More than the exam practice drafts below (each starts only once a lead reviewer for that language has joined) | At least 3 of 5 test learners come back after a week |

### Where Mongolian helps most (draft, to be checked by a reviewer)

| Lesson | Japanese | Mongolian bridge |
|---|---|---|
| 5 | place + へ 行きます | place + руу/рүү явна |
| 6 | object + を + verb | object (+ -ыг/-ийг) + verb |
| 10 | place + に います / あります | place + -д/-т байна |
| 14 | 読んでいます | уншиж байна |

### Chinese track: HSK (exam practice drafted)

A first draft of HSK 1 practice exists: one mock exam, the 246 characters and a guide.
It follows HSK 3.0, used in exams since 13 December 2026. Mongolian helps with some of the
order (time and place come before the verb, 的 works like -ийн, 吗 like уу/үү). It does not
help with verb position, measure words or tones, so lessons must point that out.

### English track: IELTS (exam practice drafted)

A first draft of IELTS Academic practice exists: Listening, Reading, Writing, Speaking and a guide.
IELTS is an exam, not a course, so it gives the goal but not a lesson order.
The track is for learners who already know basic English, and covers the four
parts of the test: Listening, Reading, Writing and Speaking.

Japanese lessons use what is **similar** to Mongolian. English lessons focus on
what is **different**, because that is where mistakes come from:

| English | Mongolian | Typical mistake |
|---|---|---|
| I read a book (verb in the middle) | Би ном уншдаг (verb last) | Wrong word order |
| a / the | No direct equivalent | Leaving articles out |
| he / she | тэр for both | Mixing up he and she |

We write our own practice tasks, do not copy past papers, and do not promise a
band score. The project is independent and not endorsed by the owners of IELTS.

### Using the book fairly

We follow the order of grammar topics only. We write our own sentences,
explanations, exercises, pictures and audio, and do not copy or translate the
book's. The project is independent and not endorsed by the publisher, 3A Corporation.

If stage 1 fails, we talk to the learners and change the lessons before building more.

## How we measure success

1. **Open source:** people other than the founder add and review lessons.
2. **A new way of thinking:** learners can turn a new Mongolian sentence into Japanese without having seen it before. The exams measure this.

Downloads and stars come second.

## Who we need

- **Reviewers** who know Mongolian and Japanese, Chinese or English. This is the most important role.
- **Teachers** to shape the order of lessons.
- **Native speakers** to record audio.
- **Developers and designers** for the app.
- **Learners** to try lessons and say what is confusing.

## Licences

- Code: MIT
- Our own lessons: CC BY 4.0
- Outside data, such as dictionaries, stays in a separate folder under its own licence.

## Open questions

- Who will be the first Japanese reviewer?
- Is there already a Mongolian edition of the Minna no Nihongo grammar notes, and what does it leave uncovered?
- Does a similar open project already exist that we should join instead?
- Is "Гүүр" free to use as a name?
