# Installing Obsidian Userstyles

Obsidian Userstyles require [Stylus](https://add0n.com/stylus.html) (Chrome, Chromium, Brave, Edge, or Firefox).

## Option 1: Install All 8 Styles at Once (Recommended)

1. Install **Stylus** for your browser.
2. Download [`stylus-oled-import.json`](../stylus-oled-import.json) (click **Raw** on GitHub and save as `.json`).
3. Open Stylus **Manage** (`Extensions` → **Stylus** → **Manage**).
4. Under **Backup**, click **Import** and choose `stylus-oled-import.json`.

## Option 2: Install Individual `.user.css` Styles (Auto-Updating)

Click any direct Raw link below with Stylus installed and press **Install style** in the Stylus editor tab:

| Style | Direct Raw Install | Native Dark Mode Prerequisite |
| :--- | :--- | :--- |
| **Gemini Obsidian** | [`styles/gemini-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/gemini-oled.user.css) | Settings → Theme → **Dark** |
| **Gemini Notebook Obsidian** | [`styles/gemini-notebook-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/gemini-notebook-oled.user.css) | Settings → **Dark theme** |
| **ChatGPT Obsidian** | [`styles/chatgpt-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/chatgpt-oled.user.css) | Settings → Appearance → **Dark** |
| **YouTube Obsidian** | [`styles/youtube-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/youtube-oled.user.css) | Avatar → Appearance → **Dark theme** |
| **Instagram Obsidian** | [`styles/instagram-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/instagram-oled.user.css) | More → Switch appearance → **Dark mode** |
| **Gmail Obsidian** | [`styles/gmail-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/gmail-oled.user.css) | Works on both **Dark** and default Light Gmail themes; preserves email content & embedded Chat readability |
| **Calendar Obsidian** | [`styles/calendar-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/calendar-oled.user.css) | Settings → Appearance → **Dark** |
| **Google Search Obsidian** | [`styles/google-oled.user.css`](https://raw.githubusercontent.com/Priyansh4444/obsidian-userstyles/main/styles/google-oled.user.css) | Settings → Dark theme → **On** (`data-dt="1"`) |

## Notes & Troubleshooting

- **Only activates in dark mode:** All styles except Gmail gate strictly on the site's native dark theme attribute (`body.dark-theme`, `html[dark]`, `body[data-dt="1"]`, etc.) so switching back to Light mode stays clean.
- **Avoid conflicting themes:** Disable any older theme touching the same domain (such as legacy `Gemini_Oled` themes) before enabling Obsidian styles.
- **ChatGPT font:** ChatGPT Obsidian uses **Iosevka Fixed** for code blocks (with monospace fallback) and Vesper-inspired syntax colors.
- **Google Search:** Styles Homepage, Web Search SERP, AI Overview, AI Mode (`udm=50`), and the Search Google Apps launcher iframe (`ogs.google.com`).
