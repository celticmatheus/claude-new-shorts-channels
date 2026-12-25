# Find new viral YouTube Shorts channels with Claude

**[Leia em português](README.pt-BR.md)**

A free skill for Claude Code that finds **channels created in the last few months whose Shorts already have a lot of
views**. You give it a niche, it gives you a list with links.

- Official YouTube Data API, with your own free key
- Only public data, shown exactly as YouTube returns it
- One Python file, nothing to install
- Each run hides the channels you already saw

> **Found a channel you like? The next step is building your own.** That is what we do in
> [Criadores IA](https://matheusceltic.com/criadoresia/en/?utm_source=github&utm_medium=readme&utm_campaign=new-shorts-channels),
> with ready-made skills, lessons and a group of creators.

## What you get
A table, saved as `.md` and `.json`, with one line per channel:

| Column | Why it helps |
|---|---|
| Created | how new the channel is |
| Subscribers, total views, videos | its size today |
| Top Short found | the video that put it on the list |
| Latest Shorts | the views of its 5 newest Shorts, so you can tell a steady channel from a single hit |

## 1. Install
You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer.

**Mac or Linux**
```bash
git clone https://github.com/celticmatheus/claude-new-shorts-channels ~/.claude/skills/new-shorts-channels
```
**Windows (PowerShell)**
```powershell
git clone https://github.com/celticmatheus/claude-new-shorts-channels "$HOME\.claude\skills\new-shorts-channels"
```
No git? Click **Code → Download ZIP** and unzip it into that same folder, with `SKILL.md` directly inside it.

## 2. Create your free API key
1. Open the [Google Cloud Console](https://console.cloud.google.com/) and sign in with your Google account.
2. In the project menu at the top, click **New project**, give it any name and create it.
3. With that project selected, open [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com) and click **Enable**.
4. Open [Credentials](https://console.cloud.google.com/apis/credentials), then **Create credentials → API key**. Copy the key.
5. In the key's settings, under **API restrictions**, allow only **YouTube Data API v3** and save.
6. Save the key in a text file on your computer. These commands open the file; paste the key on the first line and save:

**Mac or Linux**
```bash
nano ~/.claude/youtube_api_key.txt
```
**Windows (PowerShell)**
```powershell
notepad "$HOME\.claude\youtube_api_key.txt"
```

**Your key is private.** Do not paste it into the chat, a video or a GitHub repository. If it leaks, delete it on the
Credentials page and create another.

## 3. Use it
Open Claude Code in any folder and ask:

> Find new Shorts channels about AI stories

Or run the script yourself, from the skill's folder:
```bash
python tools/find_new_shorts_channels.py --check
python tools/find_new_shorts_channels.py -q "ai story" -q "ai animation" --max-channel-age 60
```
Other languages work too: `--lang pt --region BR`. See every option with `--help`.

## Good to know
- YouTube gives each project 100 free searches a day. Each term uses 2, so a run with 4 terms uses 8.
- The API does not say whether a video is a Short. The skill treats videos of up to 3 minutes as Shorts, so a short
  horizontal video can slip in.
- YouTube search does not return every video. A missing channel does not mean it is not growing.
- Reports are deleted after 30 days, on your next run in the same folder.
- Use the list to study formats, not to copy or reupload other people's videos.

This tool uses YouTube API Services. By using it you agree to the [YouTube Terms of Service](https://www.youtube.com/t/terms);
see also the [Google Privacy Policy](https://policies.google.com/privacy). It runs on your computer and sends requests
only to YouTube's API. Not affiliated with or endorsed by YouTube, Google or Anthropic.

## License
MIT, see [LICENSE](LICENSE).

## About Criadores IA
This skill is part of **Criadores IA**, Matheus Celtic's community that teaches you to make videos with AI and grow YouTube channels, with ready-made skills, lessons and a group of creators. Learn more: https://matheusceltic.com/criadoresia/en/
