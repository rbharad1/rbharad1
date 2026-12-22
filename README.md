<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg">
    <img alt="Ramendra Bharadwaj — Graduate Intern at Intel, agentic AI and deep learning for firmware validation" src="assets/header-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/bh-ramendra/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-bh--ramendra-0A66C2?style=for-the-badge"></a>
  <a href="https://bh-ramendra.github.io/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-bh--ramendra.github.io-0071C5?style=for-the-badge&logo=githubpages&logoColor=white"></a>
  <a href="https://www.iitp.ac.in/"><img alt="IIT Patna" src="https://img.shields.io/badge/IIT_Patna-M.Tech_AI_'27-8B0000?style=for-the-badge"></a>
  <a href="https://github.com/bh-ramendra"><img alt="Personal GitHub" src="https://img.shields.io/badge/Personal_GitHub-bh--ramendra-24292f?style=for-the-badge&logo=github&logoColor=white"></a>
  <a href="mailto:bharadwaj.ramendra1@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-say_hi-00C7FD?style=for-the-badge&logo=gmail&logoColor=white"></a>
</p>

---

## 👋 About me

I build **AI that helps validate hardware**. At Intel I work in ChromeOS platform engineering, turning slow, manual firmware checks into **LLM agents, deep learning models and automated tests**.

<!-- ABOUT:START -->

- 🔭 **Now:** Graduate Intern at **Intel**, Bengaluru · **day 219** (7 months in). I build agentic AI tooling and automated validation for ChromeOS firmware.
- 🎓 **Studying:** M.Tech in **Artificial Intelligence** at **IIT Patna** · semester 3 of 4.
- 🔥 **Last 30 days:** 56 contributions · 15 PRs merged · current streak 2 days.
- 📊 **Before:** 3.5+ years as a **Data Scientist** in BFSI at PwC Acceleration Centers and Trellance, building fraud/AML, attrition and pre-delinquency models.
- 📝 **Research:** 5+ papers (IEEE, CRC Press, AIP) and 3+ patents in AI and robotics.
- 💬 **Ask me about:** AI agents and MCP, multimodal deep learning, firmware test automation, ML for banking.

<!-- ABOUT:END -->

---

## 🛠️ What I'm building at Intel

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>🧠 Agentic firmware-config review</h4>
      An AI toolkit (MCP tools, agent skills, LLM review) that diffs coreboot firmware configuration across boards, SoCs and Git branches during platform bring-up.
      Deterministic parsers compute every difference and the LLM only writes the explanation, so it <b>can't hallucinate a result</b>.
      Scheduled jobs and bots deliver the HTML reports.
    </td>
    <td width="50%" valign="top">
      <h4>🤖 AI assistant in Microsoft Teams</h4>
      A secure agentic assistant that answers team questions with Claude across all auto-synced MCP toolkits.
      It also triages and drafts Outlook mail through <b>Microsoft Graph</b>, with a human approving every action.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>🔊 CNN boot-beep classifier</h4>
      A mel-spectrogram <b>CNN</b> that confirms the firmware boot beep in unattended lab runs, so nobody has to listen for it.
      Teams can train new models for other boards and buzzers.
    </td>
    <td width="50%" valign="top">
      <h4>🔌 Firmware validation automation</h4>
      Python autotests for <b>USB4 / Thunderbolt</b>, audio and <b>S0ix / G3</b> power-state transitions on ChromeOS platforms.
      Also fixes to make lab automation more reliable.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>⚙️ CI and developer tooling</h4>
      <b>GitHub Actions</b> that request LLM-assisted review on every pull request, plus a tool that publishes team agent skills and MCP servers to <b>GitHub Copilot</b>.
    </td>
    <td width="50%" valign="top">
      <h4>📈 By the numbers <sub>(live)</sub></h4>
      <!-- NUMBERS:START -->
<b>34 pull requests merged</b> (43 opened, 87% merge rate) across <b>12 repositories</b> in 7 months.<br><b>+68,415 / −3,699</b> lines over 614 files · <b>3</b> code reviews given · median merge in 1.6h.
<!-- NUMBERS:END -->
    </td>
  </tr>
</table>

---

## 🌳 Commit tree

The tree grows from my contribution calendar. Each month since I joined adds a limb, with the oldest at the roots and the newest at the crown.
Each week of that month adds a twig. Active weeks grow leaves and quiet weeks stay bare.
Foliage follows the seasons, and the pulsing bud marks the month that is still growing.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/tree-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/tree-light.svg">
    <img alt="A commit tree with one limb per month since May 2026 and one leaf cluster per active week, coloured by season" src="assets/tree-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
<!-- TREE:SUMMARY:START -->
<strong>164 contributions</strong> · 8 months · 50 active days · longest streak 3 days<br><sub>regrown daily by GitHub Actions from my contribution calendar</sub>
<!-- TREE:SUMMARY:END -->
</p>

<details>
  <summary><sub>how does this work?</sub></summary>
  <br>

  [`scripts/build.py`](scripts/build.py) reads my daily contribution counts through the GitHub GraphQL API and draws every card here as an animated SVG, with no third-party stat services.
  Limb length follows that month's activity on a log scale, so one big month can't swamp the rest.
  Leaf clusters grow with the square root of the weekly count. After 20 months the tree switches to one limb per quarter so the crown stays readable.

  Most of my work lives in private organisation repositories, so the script **stores only counts per day** ([`data/history.json`](data/history.json)). Repository names never leave GitHub.
  Leaves are illustrative, not one per commit.
</details>

---

## 📈 Activity

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg">
    <img alt="Contribution heatmap for the last 12 months with totals and streaks" src="assets/activity-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
    <img alt="GitHub stats: repositories contributed to, weekday rhythm and contributions by month" src="assets/stats-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/shipping-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/shipping-light.svg">
    <img alt="Pull requests: merged count, merge rate, lines changed, merges per month and PR opening hours" src="assets/shipping-dark.svg" width="100%">
  </picture>
</p>

---

## 🧰 Tech stack

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/languages-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/languages-light.svg">
    <img alt="Languages by code size across the repositories I contribute to" src="assets/languages-dark.svg" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Python, PyTorch, TensorFlow, scikit-learn, C++, C, Bash, Linux, Ubuntu, Git, GitHub, GitHub Actions, Docker, MongoDB, AWS, Azure, VS Code" src="https://skillicons.dev/icons?i=py,pytorch,tensorflow,sklearn,cpp,c,bash,linux,ubuntu,git,github,githubactions,docker,mongodb,aws,azure,vscode&perline=9" width="80%">
</p>

<p align="center">
  <img alt="LLMs" src="https://img.shields.io/badge/LLMs-0071C5?style=flat-square">
  <img alt="AI Agents" src="https://img.shields.io/badge/AI_Agents-0071C5?style=flat-square">
  <img alt="MCP" src="https://img.shields.io/badge/MCP-0071C5?style=flat-square">
  <img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-0071C5?style=flat-square">
  <img alt="Claude" src="https://img.shields.io/badge/Claude-191919?style=flat-square&logo=anthropic&logoColor=white">
  <img alt="GitHub Copilot" src="https://img.shields.io/badge/GitHub_Copilot-24292f?style=flat-square&logo=githubcopilot&logoColor=white">
  <img alt="Keras" src="https://img.shields.io/badge/Keras-D00000?style=flat-square&logo=keras&logoColor=white">
  <img alt="CLIP and Transformers" src="https://img.shields.io/badge/CLIP_·_Transformers-6f42c1?style=flat-square">
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white">
  <img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white">
  <img alt="Snowflake" src="https://img.shields.io/badge/Snowflake-29B5E8?style=flat-square&logo=snowflake&logoColor=white">
  <img alt="Tableau" src="https://img.shields.io/badge/Tableau-E97627?style=flat-square">
  <img alt="SQL" src="https://img.shields.io/badge/SQL-336791?style=flat-square">
  <img alt="coreboot" src="https://img.shields.io/badge/coreboot-555555?style=flat-square">
  <img alt="ChromeOS" src="https://img.shields.io/badge/ChromeOS-4285F4?style=flat-square&logo=googlechrome&logoColor=white">
</p>

---

## 🔬 Featured research

**Multimodal Audio-Visual Question Answering** · *IIT Patna* · under review at *IEEE Transactions on Computational Social Systems*

A model that answers natural-language questions about a video by reasoning over its frames, audio and the question together.
It fuses **CLIP** vision-language features with **AST / VGGish** audio features through deformable multi-head attention, question-guided cross-attention and an agreement–discrepancy fusion module.

| Benchmark | Result | Model size |
|---|---|---|
| MUSIC-AVQA (45K QA pairs, 9K videos) | **78.37% accuracy, state of the art (best of 21 methods)** | 20.9M parameters (3× smaller) |

---

## 🧭 Journey

<!-- JOURNEY:START -->

| When | Where | What |
|---|---|---|
| **May 2026 – now** · 7m | 🔵 **Intel**, Bengaluru | Graduate Intern: agentic AI and automated firmware validation for ChromeOS |
| **Aug 2025 – now** · 1y 4m | 🎓 **IIT Patna** | M.Tech, Artificial Intelligence |
| Sep 2024 – Jul 2025 | PwC Acceleration Centers | Data Scientist L2: feature-selection accelerator, fraud/AML detection (+30% accuracy) |
| Feb 2022 – Sep 2024 | Trellance | Data Scientist: pre-delinquency and attrition models (attrition cut from 3.5% to 1.8%), BI for 800+ banks |
| Aug 2018 – Jul 2022 | Ramaiah Institute of Technology | B.Tech, Electronics |

<!-- JOURNEY:END -->

---

<p align="center">
  <sub>Cards are generated by <a href="scripts/build.py">scripts/build.py</a> and refreshed daily by <a href=".github/workflows/profile.yml">GitHub Actions</a>. Views and opinions are my own.<br>
<!-- UPDATED:START -->
last refreshed Dec 22, 2026 · 04:49 UTC
<!-- UPDATED:END -->
</sub>
</p>
