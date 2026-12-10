# Free YouTube Shorts automation
3 original text-led short-form videos daily. No vidIQ credits. This is a **template-based renderer**, not generative AI video. Background sounds are locally synthesized.

## Safe setup
1. GitHub Settings > Secrets and variables > Actions > New repository secret: **YT_TOKEN_JSON**. Do NOT share token in chat.
2. On your PC, install Python 3.11 and dependencies in requirements.txt. Download Google Cloud Desktop OAuth JSON, rename to client_secret.json in local folder only. Run python auth_local.py. It opens browser for channel consent and saves youtube_token.json. Add the complete JSON to YT_TOKEN_JSON secret. Never commit the OAuth files.
3. GitHub Actions tab > Daily free Shorts > Run workflow. Leave **upload** unchecked first. Download and inspect preview-shorts videos.
4. Test upload with checkbox and **private** visibility. Confirm title, content and channel.
5. Settings > Secrets and variables > Actions > Variables > New repository variable: **ENABLE_DAILY_SHORTS = true**. Scheduled uploads only run when enabled. Workflow runs 02:00 UTC (11:00 KST), potentially delayed.
6. Keep variable false to pause. Never add secrets to files or issues.
7. Google may restrict uploads to private until API audit depending on project status. OAuth test-mode refresh tokens may expire after 7 days; follow Google guidance for production publishing and verification.
8. Repository currently public. Keep credentials in Actions Secrets, never in code.

## Cost and limits
GitHub Actions free minutes depend on account/plan; potential billing/quotas must be checked. Public repositories may provide free standard runners. YouTube API quota and policies may change. Audio is synthetic and text-led videos can be repetitive; no revenue/monetization guarantee.
## Caveats
No fact checking of live market information; only curated evergreen Korean scripts. Daily cycles repeat after the content library size. The resulting videos contain on-screen text and simple synthesized sound, not spoken narration. For production-quality narration and original footage, integrate properly licensed sources.
