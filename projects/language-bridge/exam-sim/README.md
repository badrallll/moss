# Гүүр exam simulator (draft)

Mock exams, guides and character learning for Japanese (JLPT N5, N4, N3 / NAT-TEST 5Q, 4Q, 3Q), Chinese (HSK 1) and English (IELTS Academic), plus Japanese visa interview practice. The interface is in Mongolian.

Open `../index.html`, the main page, in a browser. There is nothing to install.

- `data/n5-mock-1.js`: 67 original questions
- `data/n4-mock-1.js`: 85 original questions
- `data/n3-mock-1.js`: 102 original questions
- `data/guide.js`, `data/guide-n4.js`, `data/guide-n3.js`: guide text
- `data/kanji.js`, `data/kanji-n4.js`, `data/kanji-n3.js`: common N5-, N4- and N3-level kanji. Stroke order comes from KanjiVG, under its own licence in `third-party/kanjivg/`
- `data/interview.js`: interview questions and answers
- `data/hsk1-mock-1.js`: 40 original questions using the official level 1 words. `data/hsk1-words.js` holds those 300 words with pinyin; `pinyin.js` adds pinyin to the text
- `data/hanzi-hsk1.js`: the 246 official HSK 1 characters. Stroke order comes from Make Me a Hanzi, under its own licence in `third-party/makemeahanzi/`
- `data/ielts-mock-1.js`: 40 Listening and 40 Reading questions, all original
- `data/write.js`: IELTS Writing and Speaking tasks with sample answers. The page does not score them
- `data/guide-hsk1.js`, `data/guide-ielts.js`: guide text
- `notes.html`, `data/notes-*.js`: notebook lectures to copy by hand, for every level. They can be printed

**No content has been checked by a reviewer yet.** `level.js` picks the language and level. For Japanese, section times, question counts and pass marks come from the
[NAT-TEST November 2026 report](https://nat-test.jp/documents/report/NAT-TEST_summary_of_results_26-11.pdf), which says its format follows the JLPT.
The split of questions by type is our estimate. Scores are a simple percentage; the real JLPT uses scaled scores.

HSK 1 question counts, times and pass mark come from [chinesetest.cn](https://www.chinesetest.cn/HSK/1?lang=cn). The question types come from a third-party preparation site.
IELTS facts come from [ielts.org](https://ielts.org). Its average marks for bands 5, 6, 7 and 8 are used; half bands are our estimate.

Listening uses the voices on the computer, not recordings. The interview questions are practice examples, not an official list.
This project is independent and not endorsed by the organisers of the JLPT, NAT-TEST, HSK or IELTS.
