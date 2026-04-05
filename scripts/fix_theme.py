import sys
import re

paths = [
  r"c:\Users\jainam\Downloads\JusticeAI\index.html",
  r"c:\Users\jainam\Downloads\JusticeAI\login.html",
  r"c:\Users\jainam\Downloads\JusticeAI\signup.html"
]

for p in paths:
    try:
        with open(p, "r", encoding="utf-8") as f:
            content = f.read()

        # Nav replacement
        if "index.html" in p:
            original_nav = """    <div class="nav-right">
      <button class="nav-btn" id="themeToggleBtn" onclick="toggleTheme()" title="Toggle Theme" style="font-size: 1rem; padding: 0.2rem 0.6rem; background: transparent; border: none; cursor: pointer;">🌙</button>
      <button class="nav-btn active" onclick="switchTab('analyse', event)" data-i18n="nav-analyse">Analyse Case</button>
      <button class="nav-btn" onclick="switchTab('rti', event)" data-i18n="nav-rti">RTI Guide</button>
      <button class="nav-btn" onclick="switchTab('history', event)" data-i18n="nav-history">Case History</button>
      <span id="userGreeting"></span>
      <button class="nav-btn" id="profileNavBtn" onclick="window.openProfileModal()" style="display:none;">⚙ My Profile</button>
      <a href="login.html" class="nav-btn" id="authBtn" style="text-decoration:none; display:inline-flex; align-items:center;">Sign In</a>
      <span class="nav-tag">Legal Co-Pilot</span>
    </div>"""
            replacement_nav = """    <div class="nav-right">
      <span id="userGreeting"></span>
      <button class="nav-btn active" onclick="switchTab('analyse', event)" data-i18n="nav-analyse">Analyse Case</button>
      <button class="nav-btn" onclick="switchTab('rti', event)" data-i18n="nav-rti">RTI Guide</button>
      <button class="nav-btn" onclick="switchTab('history', event)" data-i18n="nav-history">Case History</button>
      <button class="nav-btn" id="profileNavBtn" onclick="window.openProfileModal()" style="display:none;">⚙ My Profile</button>
      <a href="login.html" class="nav-btn" id="authBtn" style="text-decoration:none; display:inline-flex; align-items:center;">Sign In</a>
      <span class="nav-tag">Legal Co-Pilot</span>
      <button class="nav-btn" id="themeToggleBtn" onclick="toggleTheme()" title="Toggle Theme" style="font-size: 1rem; padding: 0.2rem 0.6rem; background: transparent; border: none; cursor: pointer;">🌙</button>
    </div>"""
            content = content.replace(original_nav, replacement_nav)

        # Color replacement globally
        # background: white; -> background: var(--white);
        content = re.sub(r"background:\s*white\b;?", "background: var(--white);", content)
        content = re.sub(r"background:\s*#ffffff\b;?", "background: var(--white);", content)
        content = re.sub(r"background:white\b;?", "background:var(--white);", content)
        
        # some inputs look like `background:white; color:var(--ink)`
        # `background: white` -> `background: var(--white)`

        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        print("Fixed", p)
    except Exception as e:
        print("Error on", p, str(e))
