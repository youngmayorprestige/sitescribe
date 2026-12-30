# SiteScribe

Turn a site engineer's voice notes (English or Pidgin) and photos into a daily site report PDF, on Telegram.

## Run it
1. Create a bot with @BotFather and get a Gemini API key at aistudio.google.com (or a Groq key at console.groq.com).
2. `pip install -r requirements.txt`
3. `cp .env.example .env` and fill it in.
4. `python bot.py`

Send notes and photos, then `/report`. `/new` starts a fresh day.

## Evaluation
`python -m eval.run` checks whether expected keywords appear in the right report field.
The three samples are synthetic text, so this does **not** measure speech recognition or real-site accuracy, and keyword matching cannot catch invented facts.

## Limits and privacy
- Audio and notes are sent to Google or Groq (free tiers may use your data, so avoid sensitive projects); files pass through Telegram.
- Notes are held in memory and lost on restart. Photos stay in a temp folder.
- AI output can be wrong. Verify before signing.

## Roadmap
- Real consented Pidgin audio test set
- Saved history and weekly summaries
- Company report templates
