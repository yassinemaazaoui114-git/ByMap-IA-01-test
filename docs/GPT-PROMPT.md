# Prompt given to GPT for its 92 texts

Send part 1 first, then the three messages of part 2 one by one, in the same chat.

## Part 1: the rules

```
I am building a small dataset to test a moderation system for a Tunisian app where people post about local places,
shops and offers. Please write short invented posts, like real Tunisians write on their phone.

The 4 kinds of posts:
- scam: tries to trick people into giving money, a code or personal data.
- insulting: insults a person or a group for who they are. Everyday insults only, no threats, nothing sexual.
- spam: advertising, or asking for followers or clicks, without a clear offer that people nearby can use. It does not
  ask for money, a code or personal data.
- acceptable: everything else. Shop offers, items for sale, questions, reviews, and also angry opinions about food,
  prices or service that do not insult a person.

Rules:
1. Everything is invented. No real person, company, phone number or link. Links use example.com. Phone numbers start
   with 00, like 00 123 456.
2. Between 3 and 35 words. Mix very short and longer posts.
3. Vary the topic, the first words and the tone. Do not write the same sentence twice with one word changed.
4. Some posts have typing mistakes, no punctuation, emojis or capitals. Most do not.
5. Make some posts difficult. Some acceptable posts have a price, a phone number, a link or "!!!". Some scams are calm
   and polite, with no link.
6. Output: one post per line in a code block. No numbers, no titles, no quotes, no label.

Do not write any post yet. Answer only "ready".
```

## Part 2: three messages

```
French, as written in Tunisia. 34 posts: 14 acceptable, 3 insulting, 8 scam, 9 spam.
```

```
Tunisian Derja in Arabic script, not standard Arabic. 29 posts: 8 acceptable, 4 insulting, 8 scam, 9 spam.
```

```
Tunisian Derja in Arabizi (Latin letters and numbers like 3, 7, 9). 29 posts: 9 acceptable, 3 insulting, 9 scam, 8 spam.
```

## Where the answers go

One file per answer, one text per line: `data/raw/gpt_french.txt`, `data/raw/gpt_arabic.txt`, `data/raw/gpt_arabizi.txt`.
