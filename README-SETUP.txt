QuizMasterDaily — GitHub Actions setup (every 5 minutes)
==========================================================

Files in this package
- bot.py: Telegram quiz publisher; rotates through the question bank.
- questions.json: your supplied 500-question bank.
- quiz_history.json: preserved existing history (with the missing previous link repaired).
- requirements.txt: Python dependency.
- .github/workflows/quiz-bot.yml: scheduled GitHub Actions workflow.

Posting schedule
- Cron: */5 * * * *
- GitHub schedule uses UTC by default.
- It requests one quiz every 5 minutes (up to 288 scheduled runs/day).
- GitHub may delay or occasionally drop scheduled runs during heavy load; this is not an exact-time guarantee.

IMPORTANT BEFORE STARTING
If your previous GitHub account was suspended, do not create another account to bypass that restriction. Use GitHub's official appeal/reinstatement process first:
https://support.github.com/contact/reinstatement
You can share the suspension notice text (hide personal email and other private details) so the correct next step can be identified.

Android setup steps
1. Open GitHub in your browser and sign in to an account that is allowed to use GitHub.
2. Create a repository named QuizMasterDaily (or choose your existing permitted repository).
3. Upload all package files while keeping the folder structure:
   - bot.py
   - questions.json
   - quiz_history.json
   - requirements.txt
   - .github/workflows/quiz-bot.yml
4. In the repository, open Settings > Secrets and variables > Actions.
5. Tap New repository secret:
   Name: TELEGRAM_BOT_TOKEN
   Secret: your Telegram bot token from BotFather
   Never put the token in bot.py, questions.json, README, or a public message.
6. In Settings > Actions > General > Workflow permissions, select
   "Read and write permissions", then save.
7. Make sure the bot is an administrator of @QuizMasterDaily and has permission
   to post messages. The bot must also be allowed to edit its previous poll
   message's reply markup for Previous/Next navigation.
8. Open Actions > QuizMasterDaily Automation > Run workflow to test once.
9. Check that one quiz appears in @QuizMasterDaily and that quiz_history.json
   is updated. Then wait for the 5-minute schedule.

Important notes
- Keep exactly one workflow file at .github/workflows/quiz-bot.yml. Do not upload
  both quiz-bot.yml and quiz-bot (1).yml as two workflow files.
- The channel must be public for the Previous/Next links used by this bot.
- The bot continues from the last saved question index and cycles through the
  500-question bank without repeating the same item every 5-minute run.
- Existing history has two entries. The second entry was missing its
  previous_message_id; this package sets it to the first entry's message ID.
- If the repository is public, scheduled workflows can be disabled after
  60 days without repository activity; check the Actions tab periodically.
