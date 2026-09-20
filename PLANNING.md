# 1-Week Resume Sprint: Roadmap & To-Do List

2026-09-20 · @Someone

## 1. Resume assessment

Reading this the way a recruiter would, skimming for 20 to 30 seconds: it would not clear the bar for DA, DE, or PM roles at a big tech or consultancy firm yet. Not because you lack substance, but because the resume doesn't show it.

**The critical problem:** your most relevant and current role, Shopee Business Product Manager Intern, has zero bullet points. That is the single strongest line on the page (real PM experience at a top tech company) and it currently says nothing. A recruiter reading a blank line under your best job assumes either the internship just started or you didn't think it was worth writing up. Fix this first, before anything else on this list.

**No skills section.** DA, DE, and PM screeners often scan for a keyword line (SQL, Python, Excel/VBA, Tableau/Power BI, etc.) before reading anything else. Right now that information is scattered inside project bullets and easy to miss.

**Typos and inconsistencies that undercut credibility:**

- "Industrial & Systems Engorge Principles" should read Engineering
- "Gce A Levels" should read GCE A-Levels
- Your LinkedIn display text and the actual link don't match (`gohyixian` vs `goh-yi-xian`)

**Two entries with no content at all:** Micron X NUS ISE Business Analytics Case Competition and Nebula X Hackathon are listed with no dates, no bullets, no outcome. An empty line here reads worse than leaving them off entirely, unless you fill them in.

**The projects section is real work, but not data work.** The itinerary planner (Excel/VBA) and the two Telegram bots (Node.js, APIs, Google Sheets) prove you can build things end to end, which is good signal. But none of them show you handling a real dataset: no SQL, no cleaning messy data, no analysis, no model. For DA and DE specifically, this is the gap a recruiter will notice immediately, since it's the core of the job.

**No GitHub or portfolio links** on any project. For DA/DE roles especially, a recruiter who can't click through to see your code will discount the bullet.

**What's genuinely working:** strong school and scholarship signal (NUS Merit Scholarship, A-Level rank points, JC leadership awards), a clear leadership pattern (Block Comm, CLExco, tutoring with a measurable outcome), and three shipped side projects with named tech stacks, which is more initiative than most students show at this stage.

**Overall read:** solid raw material, underwritten. The fixes in Section 6 are mechanical and take under an hour. The bigger gap, real data work with something to show, is what this week's project is for.

## 2. Plan assessment

"Six good projects (2 each for DA, DE, PM) in one week" is not realistic, and I'd tell you that as a recruiter too. A project that took a week to rush will look rushed. Recruiters can tell the difference between a project with real depth (a working pipeline, a clean schema, an actual finding) and a weekend hack with a nice README. Six of the latter is a worse signal than one of the former.

**The revised plan:** build one solid, end-to-end project this week, then get three different resume narratives out of it by writing the bullets differently depending on which part you highlight:

- **DE angle:** the ingestion pipeline, the database schema, the automation
- **DA angle:** the SQL analysis, the findings, the dashboard
- **PM angle:** the data-driven feature recommendation you write off the back of the analysis (see Section 5)

This is not a compromise, it's the stronger move. One well-documented project you can talk about in depth for 20 minutes in an interview beats six you can only describe in one sentence each. It also matches how the earlier career conversation in this chat concluded: the MRT ridership project was already scoped as your flagship, and this week is simply the first sprint of it.

**If you finish early:** Section 4 has a stretch task for a second, smaller project. Don't start it until the first one has a real finding and a working pipeline, half-finished projects are worse on a resume than one finished one.

## 3. This week's flagship project

**Project:** Singapore MRT Ridership Analytics (scoped to a 1-week MVP, not the full multi-month version discussed earlier this chat).

**Question you can actually answer in a week:** how does MRT ridership vary by station, time, and day of week, and what's one clear, defensible finding from it?

**In scope for this week:**

- Pull 1 to 3 months of LTA DataMall Passenger Volume by Train Stations data
- Clean it and load it into PostgreSQL with a simple schema (station, date, day type, tap-in/tap-out volume)
- Run SQL queries to answer the core question
- Produce one chart and one written finding worth putting on a resume, e.g. "identified that X interchange stations see Y% higher weekday morning tap-in volume than single-line stations"
- Automate the monthly pull with a small scheduled script, so the pipeline keeps running after this week

**Explicitly out of scope for this week:** the prediction model, the full dashboard, weather and population joins, the second dataset (origin-destination). These are real next steps, not this week's job. A finished small thing beats an unfinished big thing.

## 4. Day-by-day roadmap

**Day 0 (today, 1 to 2 hours)**

- [ ] Apply the mechanical resume fixes in Section 6
- [ ] Register for an LTA DataMall account key
- [ ] Install PostgreSQL locally, create the project's GitHub repo

**Day 1: ingestion**

- [ ] Write a Python script that pulls Passenger Volume by Train Stations for the current month via the API
- [ ] Save the raw CSV, handle the 5-minute download-link expiry
- [ ] Confirm you can read the file back into pandas

**Day 2: cleaning and loading**

- [ ] Standardise station names/codes, handle any missing or malformed rows
- [ ] Design and create the PostgreSQL schema (station, date, day type, tap-in/tap-out)
- [ ] Load the cleaned data in

**Day 3: analysis**

- [ ] Write SQL queries answering the core question (ridership by station, time, day of week)
- [ ] Pull the results into one chart (matplotlib, seaborn, or Power BI)
- [ ] Write down the one finding that's resume-worthy, in plain English, with a number attached

**Day 4: automate and harden**

- [ ] Turn the ingestion script into a small scheduled job (GitHub Actions cron is free and easy to point to in an interview)
- [ ] Add basic error handling (what happens if the API is down, or the CSV format changes)
- [ ] This is your strongest DE-angle evidence, so don't skip it even if Day 3 ran long

**Day 5: package for three roles**

- [ ] Write the README (question, data, method, finding, how to run it)
- [ ] Draft the three bullet-point versions per Section 5
- [ ] Write the one-page mini PRD for the PM angle (also Section 5)

**Day 6: polish and review**

- [ ] Clean commit history, make sure the repo reads well in under two minutes
- [ ] Update the resume with the new project and the Section 6 fixes
- [ ] Get one outside pair of eyes on it if you can (a senior, a career centre, a friend in the industry)

**Day 7: buffer or stretch**

- [ ] Buffer for anything that slipped
- [ ] Only if genuinely ahead: start scoping a second, smaller project (a good candidate is a from-scratch SQL project on a public dataset you can finish in a weekend, purely to have a second DA-flavoured repo)

## 5. One project, three resume versions

Same project, different bullets depending on which job you're applying for. Swap the whole block in or out; don't mix them.

**For Data Analyst / Data Analytics roles**

- Analysed \[X months\] of Singapore MRT ridership data (SQL, Python, pandas), identifying \[your Day 3 finding\] across \[N\] stations
- Queried a PostgreSQL database of station-level tap-in/tap-out volumes to surface weekday vs weekend and peak vs off-peak demand patterns
- Built a chart-based summary translating raw ridership data into one actionable finding

**For Data Engineer roles**

- Built an automated ETL pipeline (Python, PostgreSQL, GitHub Actions) ingesting monthly LTA DataMall ridership data, handling API rate limits and download-link expiry
- Designed a normalised station/date schema to support repeatable monthly loads without manual intervention
- Implemented error handling and a raw-data archive to make the pipeline resilient to upstream format changes

**For (data-oriented) Product Manager roles**

- Analysed MRT ridership data to identify \[your finding, e.g. a crowding pattern at specific stations\], then wrote a one-page PRD proposing \[a feature idea\] with success metrics and a rough prioritisation (RICE or similar)
- Translated a raw dataset into a scoped, data-backed product recommendation, including problem statement, target user, and measurable outcome

**The PM mini-PRD (write this on Day 5, half a page is enough):** problem statement grounded in your actual finding, who it affects, one proposed feature or intervention, how you'd measure success, and a one-line prioritisation call. This is the artifact that makes the PM bullet credible instead of just a claim.

## 6. Resume fixes to make today

- [ ] Fix "Engorge" to Engineering, and "Gce A Levels" to GCE A-Levels
- [ ] Fix the LinkedIn link so the display text and the URL match
- [ ] Write 2 to 3 bullets for the Shopee PM internship. I can't write these for you since I don't know what you've actually done there, but pull from: any metrics/data you've touched, any features or experiments you've supported, any stakeholders you've worked with. Even one concrete bullet is far better than none
- [ ] Add a Skills line near the top: languages/tools (Python, SQL, VBA, JavaScript, Node.js), and separately, platforms (PostgreSQL, Google Sheets API, Power BI once you've used it)
- [ ] Either fill in the Micron X NUS ISE case competition and Nebula X Hackathon with real bullets and dates, or remove them
- [ ] Add a GitHub link next to each project, once this week's repo exists, link that one first
