<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./header/still.webp">
  <source type="image/avif" srcset="./header/noise-to-name.avif">
  <img src="./header/noise-to-name.webp" width="100%" alt="Pratham Pednekar. Scattered particles assemble into Pratham standing with arms outstretched as explosions roll across the mountains behind, then break apart and settle into the name.">
</picture>

<div align="center">
<a href="#about-me"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/identity-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/identity-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/identity-light.svg"><img src="./profile/panels/identity.svg" alt="When Curiosity Meets Intelligence, Then Imagination Becomes Reality. AI and Machine Learning, Data Science, Software Engineering." width="100%"></picture></a>
</div>

<p align="center">
<a href="https://my-website-7195.onrender.com/"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/pill-portfolio-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/pill-portfolio-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-portfolio-light.svg"><img src="./profile/panels/pill-portfolio.svg" alt="Portfolio"></picture></a>&nbsp;
<a href="https://github.com/PrathamRajendraPednekar/PrathamRajendraPednekar/blob/main/Pratham_Pednekar_Resume.pdf"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/pill-resume-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/pill-resume-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-resume-light.svg"><img src="./profile/panels/pill-resume.svg" alt="Resume (PDF)"></picture></a>&nbsp;
<a href="https://www.linkedin.com/in/pratham-pednekar-1881822b5/"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/pill-linkedin-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/pill-linkedin-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-linkedin-light.svg"><img src="./profile/panels/pill-linkedin.svg" alt="LinkedIn"></picture></a>&nbsp;
<a href="https://www.youtube.com/@PrathamPednekar"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/pill-youtube-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/pill-youtube-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-youtube-light.svg"><img src="./profile/panels/pill-youtube.svg" alt="YouTube"></picture></a>&nbsp;
<a href="mailto:prathampednekar1975@gmail.com"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/pill-email-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/pill-email-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-email-light.svg"><img src="./profile/panels/pill-email.svg" alt="Email"></picture></a>
</p>

<h2><img src="./profile/panels/h-about.svg" width="22" height="22" align="center" alt="">&nbsp; About me</h2>

I'm a Computer Engineering student in the integrated MBA Tech programme at **NMIMS, Mumbai**. I build **AI and data products from start to finish**, from the raw data and the model to the interface people actually use. The business half of my degree keeps one question in view: **what will someone do differently because of this?**

<a href="#about-me"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/panels/glance-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/panels/glance-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/panels/glance-light.svg"><img src="./profile/panels/glance.svg" alt="At a glance. Education: MBA Tech in Computer Engineering, NMIMS Mumbai, 2024 to 2028. What I build: AI assistants, analytics tools and the web apps around them. Exploring: Retrieval-augmented generation, and better ways to test what a model says. In development: Beyond Myself, my portfolio, growing into an interactive 3D experience. Business side: Turning forecasts into budget and planning decisions. Problems I enjoy: Messy data, a real decision, and an answer someone can check." width="100%"></picture></a>

<h2><img src="./profile/panels/h-projects.svg" width="22" height="22" align="center" alt="">&nbsp; Featured projects</h2>

<h3>ClaimDost</h3>

<a href="https://claimdost-web.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/p-claimdost-light.svg"><img src="./profile/panels/p-claimdost.svg" width="300" align="right" alt="A quote in a rejection letter matched to the policy wording. 46 of 60 real awards had a same-ground decision in the top five results."></picture></a>

**Checks a rejected health-insurance claim against the policy itself, in English, Hindi and Marathi.**

**Problem:** Rejection letters cite policy clauses that are hard to check without expert help.

**What I built:** The whole product, as its only contributor: hybrid search over policies, regulations and Ombudsman awards, a rules engine that decides the verdict, and a checker that drops any claim whose quote is not found in the source.

**Result:** On 60 real Ombudsman awards, search found a same-ground decision in the top five for 46. Sorting those awards by rejection reason is still weak, at 30 of 60.

`Python` `FastAPI` `PostgreSQL + pgvector` `Next.js` `TypeScript`

<a href="https://claimdost-web.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-demo-light.svg"><img src="./profile/panels/pill-demo.svg" alt="ClaimDost live demo"></picture></a><br clear="both">

<h3>CricEra</h3>

<a href="https://cricera.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/p-cricera-light.svg"><img src="./profile/panels/p-cricera.svg" width="300" align="right" alt="335 dots, one per player, arranged as a cricket field. 335 careers across five formats in 37 PostgreSQL tables."></picture></a>

**Cricket analytics for 335 players, where every number says how far it can be trusted.**

**Problem:** Career records and ball-by-ball data come from different sources, cover different matches and often disagree.

**What I built:** The full platform, as its only contributor: a Python pipeline that reconciles Cricsheet and Wikipedia data, the PostgreSQL schema, a published rating formula, and the interface for search, charts and head-to-heads.

**Result:** 335 careers across five formats in 37 tables, with tests that check the database against its source files. Ratings are my own model, not official rankings.

`Python` `PostgreSQL` `Next.js` `TypeScript` `Drizzle ORM`

<a href="https://cricera.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-demo-light.svg"><img src="./profile/panels/pill-demo.svg" alt="CricEra live demo"></picture></a><br clear="both">

<h3>VitaLens</h3>

<a href="https://vitalens-sandy.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/p-vitalens-light.svg"><img src="./profile/panels/p-vitalens.svg" width="300" align="right" alt="A pulse wave with one unreliable stretch withheld. Average error fell from 1.67 to 0.37 BPM on simulated signals."></picture></a>

**Estimates a pulse from webcam video inside the browser, and declines to answer when the signal is poor.**

**Problem:** Webcam pulse tools tend to show a confident number even when movement or light has spoiled the reading.

**What I built, with a collaborator:** harshpawar1456 wrote the first full version. I moved it to on-device processing with vitallens.js, then added the quality checks, a four-algorithm benchmark, the current interface and the deployment.

**Result:** On simulated signals, the quality checks cut average error from 1.67 to 0.37 BPM while answering 84% of readings. It has not been tested on people and is not a medical device.

`Python` `NumPy` `SciPy` `React` `TensorFlow.js`

<a href="https://vitalens-sandy.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="./profile/panels/pill-demo-light.svg"><img src="./profile/panels/pill-demo.svg" alt="VitaLens live demo"></picture></a><br clear="both">

<sub>The source code for all three is private. Claude Code was used as an AI assistant, as credited in the commits.</sub>

<h2><img src="./profile/panels/h-skills.svg" width="22" height="22" align="center" alt="">&nbsp; Technical expertise</h2>

<img src="./profile/panels/s-genai.svg" width="18" height="18" align="center" alt="">&nbsp; **Generative AI and retrieval**<br>
Assistants that search first, answer with sources, and hold back what they cannot verify.<br>
`RAG` `pgvector` `Hugging Face` `LLM APIs`

<img src="./profile/panels/s-ml.svg" width="18" height="18" align="center" alt="">&nbsp; **Machine learning and computer vision**<br>
Models judged on held-out data against a simple baseline, and signals read from live video.<br>
`scikit-learn` `PyTorch` `NumPy` `SciPy` `OpenCV`

<img src="./profile/panels/s-data.svg" width="18" height="18" align="center" alt="">&nbsp; **Data and analytics**<br>
Pipelines, relational schemas of up to 37 tables, and dashboards that support a decision.<br>
`SQL` `PostgreSQL` `pandas` `Power BI`

<img src="./profile/panels/s-code.svg" width="18" height="18" align="center" alt="">&nbsp; **Software engineering**<br>
The API, interface and deployment that take a model out of the notebook.<br>
`Python` `TypeScript` `FastAPI` `React` `Next.js` `Git`

<h2><img src="./profile/panels/h-interests.svg" width="22" height="22" align="center" alt="">&nbsp; Areas of interest</h2>

**Generative AI that can show its sources** comes first: language models paired with retrieval, so an answer can be traced to the document behind it. I follow **computer vision** and **natural language processing** because most real information never arrives in neat rows, and **predictive analytics** and **business intelligence** because a forecast should change a decision.

<h2><img src="./profile/panels/h-work.svg" width="22" height="22" align="center" alt="">&nbsp; Professional experience</h2>

**AI/ML Intern** · Kenmark ITan Solutions, Mumbai<br>
<sub>May to July 2026</sub>

- Built a **top-clients dashboard** with revenue breakdown charts for a Next.js ERP system.
- Added **search across every visible column** to its data tables, and kept sorting, search and page position in place as users moved around.
- Fixed page-load (hydration) errors and an **endless query loop**.
- Worked on **five client websites**, including moving one from Angular to Next.js.
- Used AI and machine learning tools to add AI features to Next.js applications.

**UI/UX Design Intern** · NSMEDIA Solutions<br>
<sub>July to August 2022</sub>

- Designed layouts and interface mockups in **Figma** and **Photoshop** from real client requirements, then refined them from team feedback.

<h2><img src="./profile/panels/h-education.svg" width="22" height="22" align="center" alt="">&nbsp; Education</h2>

**Integrated MBA + B.Tech, Computer Engineering** · NMIMS University, Mumbai<br>
<sub>2024 to 2028</sub>

**Diploma in Computer Engineering** · Mumbai University<br>
<sub>2020 to 2023</sub>

<h2><img src="./profile/panels/h-certs.svg" width="22" height="22" align="center" alt="">&nbsp; Certifications and achievements</h2>

**Smart India Hackathon 2025** &nbsp;·&nbsp; selected at college level, round 1

<details>
<summary><b>Five certifications and courses</b> &nbsp;·&nbsp; generative AI, data analysis, prompting, accounting, security</summary>
<br>

- **Generative AI with Large Language Models** · Coursera, March 2024
- **Data Analyst Certification** · ExcelR Solutions, February 2024
- **Prompt Engineering for Everyone** · IBM Cognitive Class, February 2024
- **Accounting Fundamentals** · TCS iON, February 2024
- **Cybersecurity Job Simulation** · JPMorgan Chase on Forage, November 2023

</details>

<h2><img src="./profile/panels/h-stats.svg" width="22" height="22" align="center" alt="">&nbsp; GitHub statistics</h2>

<a href="#github-statistics"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/cards/dashboard-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/cards/dashboard-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/cards/dashboard-light.svg"><img src="./profile/cards/dashboard.svg" alt="Live GitHub statistics: all-time totals, contributions by month and year, streaks and languages" width="100%"></picture></a>

<h2><img src="./profile/panels/h-trophies.svg" width="22" height="22" align="center" alt="">&nbsp; GitHub trophies</h2>

<a href="#github-trophies"><picture><source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./profile/cards/trophies-mobile-light.svg"><source media="(max-width: 600px)" srcset="./profile/cards/trophies-mobile.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/cards/trophies-light.svg"><img src="./profile/cards/trophies.svg" alt="Trophies earned for commits, contributions, repositories, languages, streak and years on GitHub" width="100%"></picture></a>

<p align="center"><sub>Public GitHub data, refreshed daily by <a href="./profile/stats.py">a script in this repository</a>.</sub></p>
