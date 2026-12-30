+++
title = "Projects"
metaDescription = "Projects by Jose Paredes: YOLO detectors for weld and penetrant inspection, Aprova Mossos, subany.site, CleanYourMail, CleanYourPhone, Pro POV CS2 and DocFlow."
translationKey = "projects"
user = "projects"
showMetadata = false
# Gallery page: uses the wide container (see baseof.html).
wide = true
+++

First, my main work: computer vision for industrial quality control. Then the rest of my public and private projects, newest first by repository creation date.

<div class="projectGallery">

<section class="projectRow projectFeatured" id="industrial-vision">
<img src="/images/vision-welding-thumb.jpg" alt="A real prediction from the welding detector: the workpiece, the weld seam and a defect, each boxed with its confidence." width="320" height="180" loading="lazy">
<div class="projectBody">
<p class="projectDate">2024-11 · Main work</p>
<h2>Industrial computer vision</h2>
<p>YOLO11 detectors for fluorescent penetrant indications and welding defects, with 10+ models published on Hugging Face and used in real inspection work.</p>
{{< repo-stats "object-detection-models" >}}
<ul class="projectChips"><li>YOLO11</li><li>Hugging Face</li><li>Production</li></ul>
<p class="projectLinks"><a href="/en/blog/2026/11/23/welding-defects-detection/?lang=en">Blog: welding</a><a href="/en/blog/2026/11/25/fluorescent-penetrant-inspection/?lang=en">Blog: penetrant</a><a href="https://huggingface.co/jparedesDS" target="_blank" rel="noopener noreferrer">Models on Hugging Face</a><a href="https://github.com/jparedesDS/object-detection-models" target="_blank" rel="noopener noreferrer">Code</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/aprovamossos.png" alt="The Aprova Mossos home page: the free test button and today's training plan with psychometrics, a syllabus topic and a review of mistakes." width="320" height="130" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-11</p>
<h2>Aprova Mossos — Mossos d'Esquadra exam prep</h2>
<p>Training app for the Mossos d'Esquadra police exams: psychometric tests at the real exam pace, the syllabus with official questions and a daily plan that tells you what to study. In Catalan, on the web and Android, with an open beta until 31 December.</p>
<ul class="projectChips"><li>Active</li><li>Astro</li><li>Preact</li><li>Cloudflare D1</li><li>Private</li></ul>
<p class="projectLinks"><a href="https://aprovamossos.cat/" target="_blank" rel="noopener noreferrer">Open Aprova Mossos</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/case-subany.png" alt="The subany.site home page: the box for pasting a link or opening a file, the supported platforms, and a laptop subtitling a live stream next to a phone translating a book." width="320" height="180" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-11</p>
<h2>subany.site — subtitles and translation in the browser</h2>
<p>Paste a link or open a file: Twitch or Kick streams, videos, podcasts and books, subtitled or translated locally with Whisper, Silero VAD and ONNX/WebGPU, with no servers. Live streams run on a fixed 15.3 s delay with a median subtitle offset of 0–40 ms.</p>
<ul class="projectChips"><li>Whisper</li><li>Silero VAD</li><li>WebGPU</li><li>Private</li></ul>
<p class="projectLinks"><a href="https://subany.site/" target="_blank" rel="noopener noreferrer">Open subany.site</a><a href="/en/blog/2026/11/09/how-subany-video-works/?lang=en">Blog: how it works</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/cleanyourphone-thumb.png" alt="The CleanYourPhone interface listing the system apps that can be disabled." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-10</p>
<h2>CleanYourPhone</h2>
<p>Reversible Android debloat without root: disables system apps and lets you restore the device to its original state.</p>
{{< repo-stats "cleanyourphone" >}}
<ul class="projectChips"><li>Android</li><li>No root</li></ul>
<p class="projectLinks"><a href="https://www.cleanyourphone.org/" target="_blank" rel="noopener noreferrer">Open CleanYourPhone</a><a href="/en/blog/2026/12/04/cleanyourphone-reversible-debloat/?lang=en">Blog</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/cleanyourmail.png" alt="The CleanYourMail dashboard with the inbox summary and cleanup options." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-10</p>
<h2>CleanYourMail</h2>
<p>Reversible inbox cleanup: it files old mail and newsletters into folders and helps you unsubscribe, and it never deletes anything for good.</p>
{{< repo-stats "cleanyourmail" >}}
<ul class="projectChips"><li>Email</li><li>Python</li></ul>
<p class="projectLinks"><a href="https://www.cleanyourmail.org/" target="_blank" rel="noopener noreferrer">Open CleanYourMail</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/propov-cs2.png" alt="The Pro POV CS2 cover with its logo and examples of Counter-Strike 2 clips." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-09</p>
<h2>Pro POV CS2</h2>
<p>An automated Counter-Strike 2 channel: it finds pro matches on FACEIT and HLTV, records the player's POV and publishes it to YouTube, TikTok and Instagram. The engine is private.</p>
<ul class="projectChips"><li>CS2</li><li>Esports</li><li>Automation</li><li>Private</li></ul>
<p class="projectLinks"><a href="https://propovcs2.com/" target="_blank" rel="noopener noreferrer">Open Pro POV</a><a href="https://www.youtube.com/@Pro.POV.CS2" target="_blank" rel="noopener noreferrer">YouTube</a><a href="https://www.tiktok.com/@propov_cs2" target="_blank" rel="noopener noreferrer">TikTok</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/case-docflow.svg" alt="DocFlow architecture: email and the ERP connected to FastAPI, React and DocuSign, deployed with Docker and CI." width="320" height="180" loading="lazy">
<div class="projectBody">
<p class="projectDate">2026-05</p>
<h2>DocFlow — document control</h2>
<p>Internal SaaS built end to end: a FastAPI backend with 21 routers and 24 services, a React frontend with 24 screens, DocuSign signatures and Docker + CI deployment. The public repository is DocFlow Lite.</p>
{{< repo-stats "docflow" >}}
<ul class="projectChips"><li>FastAPI</li><li>React</li><li>DocuSign</li><li>Private</li></ul>
<p class="projectLinks"><a href="https://github.com/jparedesDS/docflow" target="_blank" rel="noopener noreferrer">DocFlow Lite on GitHub</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/cs2-weapons.svg" alt="Illustration of the CS2 weapon detector: a rifle and a pistol inside their detection boxes." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2025-04</p>
<h2>CS2 Weapon Detection</h2>
<p>A 19-class weapon detector for Counter-Strike 2, built on YOLO12m, with the model published on Hugging Face.</p>
{{< repo-stats "cs2-yolo12m-weapon-detection" >}}
<ul class="projectChips"><li>YOLO12m</li><li>CS2</li><li>Hugging Face</li></ul>
<p class="projectLinks"><a href="/en/blog/2026/11/29/cs2-weapon-detection/?lang=en">Blog</a><a href="https://github.com/jparedesDS/cs2-yolo12m-weapon-detection" target="_blank" rel="noopener noreferrer">Code on GitHub</a><a href="https://huggingface.co/jparedesDS/cs2-yolo12m-weapon-detection" target="_blank" rel="noopener noreferrer">Model on Hugging Face</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/erp-desktop.svg" alt="Sketch of the ERP desktop window: a sidebar with one section per role and a table of orders with their status." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2024-09</p>
<h2>Industrial desktop ERP</h2>
<p>Windows desktop ERP for an industrial company: one system for the daily work of every department, with role-based access and traceability of every process. PyQt6 interface over a PostgreSQL database, with Excel, Word and PDF reports and email. Developed by <a href="https://github.com/e-serrano" target="_blank" rel="noopener noreferrer">e-serrano</a>.</p>
{{< repo-stats name="ERP_EIPSA" lang="Python" >}}
<ul class="projectChips"><li>Python</li><li>PyQt6</li><li>PostgreSQL</li></ul>
<p class="projectLinks"><a href="https://github.com/jparedesDS/ERP_EIPSA" target="_blank" rel="noopener noreferrer">Code on GitHub</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/hltv-dark.png" alt="The HLTV.org logo: the scraper reads its team and player statistics from HLTV." width="320" height="160" loading="lazy">
<div class="projectBody">
<p class="projectDate">2024-09</p>
<h2>HLTV Team &amp; Player Stats Scraper</h2>
<p>Scraping and analysis of CS2 team and player statistics from HLTV.</p>
{{< repo-stats "hltv-scraper" >}}
<ul class="projectChips"><li>Python</li><li>Scraping</li><li>CS2</li></ul>
<p class="projectLinks"><a href="https://github.com/jparedesDS/hltv-scraper" target="_blank" rel="noopener noreferrer">Code on GitHub</a></p>
</div>
</section>

<section class="projectRow">
<img src="/images/mydxf.png" alt="A DXF technical drawing with the detected entities highlighted." width="320" height="149" loading="lazy">
<div class="projectBody">
<p class="projectDate">2024-05</p>
<h2>Technical Drawing Data Extraction</h2>
<p>Deep learning to identify entities in DXF technical drawings and automate their documentation.</p>
{{< repo-stats "extract-data-dxf" >}}
<ul class="projectChips"><li>Deep Learning</li><li>DXF</li><li>OCR</li></ul>
<p class="projectLinks"><a href="https://github.com/jparedesDS/extract-data-dxf" target="_blank" rel="noopener noreferrer">Code on GitHub</a></p>
</div>
</section>

</div>

More repositories and models on [GitHub](https://github.com/jparedesDS) and [Hugging Face](https://huggingface.co/jparedesDS).
