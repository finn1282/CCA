# FINAL_REFS: citations and reference list in the final Word report

Date: 14 Dec 2026. Scope: **only** in-text citations and the reference list. Content and format are checked separately in `FINAL_DOCX_CHECK.md`.

Files checked (read from `word/document.xml` with the Python standard library, italics kept; neither file was edited or committed):
- **`05_report/REPORT_FINAL.docx`**: the file to verify (D81).
- `05_report/ITS69404_GroupNo.docx`: the stakeholder's earlier Word copy, checked first. Its body from the Executive Summary to the end of the Conclusion is **identical, line for line,** to REPORT_FINAL.docx (416 paragraphs, no diff).
- Baseline: `git show 23214e7:05_report/REPORT_SUBMISSION_v2.md` (62 references, checked in CHECK_V2.md) and `01_research/sources.md`.

Rules applied: the brief (Harvard, at least 10 credible sources), D11 (in-text citations in every section), D35/D40 (target ~22–26; v2 already has 62, accepted under D77), and CHECK_V2.

## Verdict

**FAIL for `REPORT_FINAL.docx` as it stands. PASS WITH FIXES once the reference list and the appendix are restored from `ITS69404_GroupNo.docx` and the fixes below are applied.**

- **REPORT_FINAL.docx has no reference list.** The document ends after the Conclusion. It has no "References" heading and no reference entries (0 occurrences of "Available at", "Accessed" or "doi:"). **Appendix A (Table 11) is also missing.** All 64 sources cited in the body therefore have no list entry. This breaks the brief's Harvard requirement and its minimum of 10 sources. The fix is to restore both sections (M-1, M-2).
- In ITS69404_GroupNo.docx the citations and the list match exactly: 64 entries, every citation has exactly one entry, every entry is cited, and the list is in alphabetical order.
- Since v2: 5 entries were removed or renamed and 7 were added or relabelled. Some 50 others were reworded and their access dates updated. Every new or changed entry was checked on the web.
- **Two must-fix URL errors** were introduced when the stakeholder copy changed British spelling to American. The Star URLs for Chong (2026) and Ramendran (2026) now return **404**, and three article titles no longer match the published headlines.

## 1. Count

| | REPORT_FINAL.docx | ITS69404_GroupNo.docx | v2 (23214e7) |
|---|---|---|---|
| Reference-list entries | **0** | 64 | 62 |
| Distinct sources cited in the text | 64 | 64 | 62 |
| Brief minimum (10) | **not met: no list** | met | met |
| Project target (D40 ~22–26; 62 accepted with v2 under D77) | – | above target; acceptable, all cited | – |

Changes from v2 to the docx list:
- **Removed:** Jelani et al. (2018). Its claim (10–12-day norm, rounds of about 20 days) is now cited to The Star (2020); see the URL/claim check.
- **Relabelled:** Amazon Web Services (2025) became 2025c.
- **Added:** Amazon Web Services 2025a and 2025b, and The Star (2020).
- **Year corrected:** BSI Services Malaysia 2023 → 2024, and MSPO and EFI 2025 → 2024. Both corrections are right (see the checks).
- **Reworded:** Kwang et al. (2025), with changed author names.

Net change: 62 − 1 + 3 = 64.

## 2. Citation ↔ list table (body and Appendix A of ITS69404_GroupNo.docx; the REPORT_FINAL body is identical)

Abbreviated section names: ES = Executive Summary, Intro, Org = 2.1.1, Stake = 2.1.2, Cur = 2.1.3, P1/P2/P3 = 2.2.2–2.2.4, Int = 2.2.5, C-P1/C-P2/C-P3 = 2.3.1–2.3.3, Core = 3.1.2, Users = 3.1.3, Data = 3.2.2, Ingest = 3.2.3, Cog = 3.2.4, Cloud = 3.2.5, Edge = 3.2.6, NLP = 3.2.7, Alt = 3.2.8, Eval = 3.3.1, S1 = 3.3.2, S2 = 3.3.3, IT = 3.4.1, PDPA = 3.4.2, Phase = 3.4.3, Risk = 3.5.1, Resid = 3.5.2, Cost = 3.5.3, Log = 4.1.1, CF = 4.1.2, Casc = 4.1.3, Nov = 4.1 intro and Table 10, Med = 4.2.1, Small = 4.2.2, Sect = 4.2.4, Concl = Conclusion, App = Appendix A.

"In list?" is answered for the GroupNo docx. In REPORT_FINAL every row is **No**, because that file has no list.

| Citation key | Places cited | In list? | Match issues |
|---|---|---|---|
| Abdul Hadi et al., 2026 | Cur, C-P1, Nov | Yes | None (7 authors → et al.) |
| Ahmadi et al., 2023 | Alt | Yes | None (4 authors → et al.) |
| Amazon Web Services, 2025a | S1, Risk, App | Yes | New; suffix order (m-1) |
| Amazon Web Services, 2025b | S1, Risk, App | Yes | New; suffix order (m-1) |
| Amazon Web Services, 2025c | S2, App | Yes | Relabelled from v2 "2025"; OK |
| Amazon Web Services, 2026a | Cost | Yes | URL 404 (S-3) |
| Amazon Web Services, 2026b | ES, S1, Concl, App | Yes | None |
| Amazon Web Services, n.d.a–n.d.g | S1, S2, Resid, App | Yes (7) | None |
| BSI Services Malaysia, 2024 | Org, S2 | Yes | Year changed from v2 (2023); 2024 is correct |
| Che Hassan et al., 2026 | C-P1, Cog, Alt, Nov | Yes | None |
| Chong, 2026 | Stake, Cur, P3 | Yes | **URL 404, title changed (M-3)** |
| Clark, 2022 | S1, App | Yes | None |
| Earthworm Foundation, n.d. | Nov | Yes | None |
| European Commission, 2026 | Stake, P3, Sect, Concl | Yes | None |
| Gerstenhaber and Bachman, 2026 | Eval | Yes | Date changed to 22 April (m-5) |
| Google, 2026 | S1, App | Yes | None |
| Google Cloud, 2026 | S1, App | Yes | None |
| Google Cloud, n.d.a–n.d.e | S1, App | Yes (5) | None |
| Google Earth Engine, n.d. | Data, App | Yes | None |
| IBM, 2026 | S1, App | Yes | None |
| IBM, n.d.a–n.d.d | S1, App | Yes (4) | n.d.a–c are cited only in App (see M-2) |
| IOI Corporation Berhad, 2020 | Org, S2 | Yes | None |
| IOI Corporation Berhad, 2026 | Org, Alt, S2 | Yes | None |
| Khoo and Chong, 2023 (incl. "Olaniyi and Szulczyk, 2020, cited in Khoo and Chong, 2023") | Cur, P2, Int, C-P2, Cog, Casc, Concl | Yes | None; the secondary citation is correct Harvard form (only the secondary source is listed) |
| Kwang et al., 2025 | C-P2, Risk, Resid, Casc | Yes | Author names changed from v2 (S-4) |
| LoRa Alliance, n.d. | Alt | Yes | None |
| Malaysian Palm Oil Board (MPOB), 2026 / MPOB, 2026 / MPOB (2026) / "authors' calculation from MPOB, 2026" | ES (defined), Intro, Cur, P1, P3, Concl | Yes | Title wording (m-2) |
| MPOCC, 2023a | P3, C-P3, Core, S2, IT, Log, Med | Yes | None. MPOCC is now spelled out at first use (2.1.2), which closes CHECK_V2 S-3 |
| MPOCC, 2023b | P3, IT, Med | Yes | None |
| MSPO and EFI, 2024 | Stake, Cur, P3, Nov (Table 10 ×3), Log, Small, Concl | Yes | Year changed from v2 (2025); 2024 is correct |
| Mayer Brown, 2025 | PDPA, Risk | Yes | None |
| Microsoft, 2025 | C-P3, Cloud, S2, CF, Concl, App | Yes | None |
| Microsoft, 2026a | Ingest, NLP, S1, S2, PDPA, Risk, Cost, App | Yes | None |
| Microsoft, 2026b | S2, Resid | Yes | None |
| Microsoft, 2026c | Ingest, App | Yes | Title wording (m-4) |
| Microsoft, 2026d | App only | Yes | Cited only in App (see M-2) |
| Microsoft, 2026e | Ingest, Edge, S2, IT, Risk, Concl, App | Yes | None |
| Microsoft, n.d.a | Log (×2) | Yes | None |
| Microsoft, n.d.b | S2, IT, Risk, Concl, App | Yes | Retitled title breaks a/b/c order (S-5) |
| Microsoft, n.d.c | Cost | Yes | Order (S-5) |
| Microsoft, n.d.d | PDPA | Yes | None |
| Microsoft, n.d.e | S1, PDPA | Yes | Title wording (m-3) |
| Microsoft Planetary Computer, n.d. | Alt, App | Yes | None |
| New Straits Times, 2019 | Org, Users, Small | Yes | No italic element (S-2) |
| Ramendran, 2026 | P1, Users, Risk | Yes | **URL 404, title changed (M-4)** |
| Registry of Open Data on AWS, n.d. | App only | Yes | Cited only in App (see M-2) |
| The Edge Malaysia, 2025 | Org, P2 | Yes | None |
| The Edge Malaysia, 2026a | Intro, P1, Int | Yes | None |
| The Edge Malaysia, 2026b | Org | Yes | None |
| The Star, 2020 | P1, Phase | Yes | New; title spelling and italics (S-1) |
| Yee, 2026 | P1 | Yes | None |

**Citations without a list entry:**
- GroupNo: none.
- REPORT_FINAL: all 64 (no list).

**List entries never cited:**
- GroupNo: none.
- REPORT_FINAL: not applicable. If Appendix A were **not** restored, nine entries would be cited nowhere: AWS n.d.d and n.d.f, Google Cloud n.d.a and n.d.c, IBM n.d.a, n.d.b and n.d.c, Microsoft 2026d, and Registry of Open Data on AWS.

**Other checks:**
- **et al.:** used for 4 or more authors (Abdul Hadi, Ahmadi, Che Hassan, Kwang). Two-author sources are given in full (Khoo and Chong; Gerstenhaber and Bachman). This is consistent with Cite Them Right Harvard.
- **Spelling, years and suffixes:** all match between text and list.
- **Page numbers:** none used, and none required, since there are no direct quotations.
- **Word citation fields:** no citation fields or bibliography sources. The `customXml` Sources part is empty, so every citation is typed text.
- **D11 (citations in every section):** every top-level section and every evidence-bearing subsection carries citations. The subsections without one are the team's own design or reasoning: 2.3.4, 3.1.1, 3.2.1, 3.3.4, 4.1.4, 4.1.5, 4.2.3 and 4.2.5. 3.3.4 restates cited evidence from 3.3.2–3.3.3. This is acceptable; no fix is needed.

## 3. Defects

Locations are given as section plus a short quote, for finding the spot in Word with Ctrl+F.

| ID | Severity | Location | Issue | Exact corrected text |
|---|---|---|---|---|
| M-1 | **must-fix** | REPORT_FINAL.docx, after the Conclusion paragraph ending "…rubber and cocoa (European Commission, 2026)." | The **References section is missing**: no heading and none of the 64 entries. Every in-text citation is left without a list entry, and the brief's Harvard and 10-source requirements fail. | Insert a Heading 1 "References", then copy all 64 entries from ITS69404_GroupNo.docx with their italics, from "Abdul Hadi, N., Amer, M.A. …" through "Yee, J.T.C. (2026) …". Apply M-3, M-4 and the should-fix items while doing so. |
| M-2 | **must-fix** | REPORT_FINAL.docx, end of document; and 3.3.1 "using the score definitions in Appendix B, which also gives the evidence for every score" | **Appendix A (Table 11) is missing.** It holds 28 evidence cells with citations, and it is the only place 9 references are cited (listed in section 2). The body points to it. The body also calls it "Appendix B", while the GroupNo copy titles it "Appendix A". | Restore "Appendix A Score Definitions and Evidence for Table 3" and Table 11 from ITS69404_GroupNo.docx after the References. In 3.3.1, replace "Appendix B" with **"Appendix A"**. If the appendix is deliberately dropped, delete the 9 uncited entries and the 3.3.1 sentence instead; that option is not recommended, because it removes the evidence behind Table 3. |
| M-3 | **must-fix** | References: "Chong, R. (2026) 'Lower palm oil yields loom as Sabah growers cut fertilizer'" | The URL was changed to "…cut-fertilizer" and now returns **HTTP 404**. The original "…cut-fertiliser" URL returns 200. The headline is published as "fertiliser". | Chong, R. (2026) 'Lower palm oil yields loom as Sabah growers cut fertiliser', *The Star*, 20 August. Available at: https://www.thestar.com.my/news/nation/2026/08/20/lower-palm-oil-yields-loom-as-sabah-growers-cut-fertiliser (Accessed: 14 December 2026). |
| M-4 | **must-fix** | References: "Ramendran, C. (2026) 'Plantation sector hit hard by labor shortage'" | The URL was changed to "…labor-shortage" and now returns **HTTP 404**. The original "…labour-shortage" URL returns 200. The headline is published as "labour". | Ramendran, C. (2026) 'Plantation sector hit hard by labour shortage', *The Star*, 1 March. Available at: https://www.thestar.com.my/news/nation/2026/03/01/plantation-sector-hit-hard-by-labour-shortage (Accessed: 14 December 2026). |
| S-1 | should-fix | References: "The Star (2020) 'Labor shortage worsens in oil palm sector amid pandemic'" | The published headline is "Labour shortage worsens…" (MPOB Palm News copy, 08.08.2020). The entry also has no italic element. The URL works. | The Star (2020) 'Labour shortage worsens in oil palm sector amid pandemic', *The Star*, 8 August. Republished by *MPOB Palm News*. Available at: https://prestasisawit.mpob.gov.my/en/palmnews/news/30179 (Accessed: 14 December 2026). |
| S-2 | should-fix | References: "New Straits Times (2019) 'Felda seeking investors…'" | No italic element. Harvard italicises the newspaper title. | New Straits Times (2019) 'Felda seeking investors for hitech agriculture and cash cropping', *New Straits Times*, 25 February. Republished by *MPOB Palm News*. Available at: https://prestasisawit.mpob.gov.my/en/palmnews/news/27078 (Accessed: 14 December 2026). |
| S-3 | should-fix | References: "Amazon Web Services (2026a) AWS Price List bulk offer files…" | The URL `…/offers/v1.0/aws/` returns **HTTP 404**; the folder itself is not served. Its index file returns 200. This defect was carried over from v2. | Amazon Web Services (2026a) *AWS Price List bulk offer files for Amazon SageMaker, AWS IoT Core and Amazon S3, Asia Pacific (Malaysia) region*. Available at: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json (Accessed: 13 December 2026). |
| S-4 | should-fix | References: "Kwang, C.S., Abdul Razak, S.F., … Choo, A.L., …" | The author names differ from v2 and `01_research/sources.md` ("Razak, S.F.A." and "Ling, C.A."). The MMU repository (shdl.mmu.edu.my) returned 503 three times, so this is **not reachable from this network** and the change is unverified. | Check the author line on the paper or the repository page. If it cannot be checked before submission, use the researched v2 form: Kwang, C.S., Razak, S.F.A., Yogarayan, S., Bin Muhammad, A.M.M., Ling, C.A., Bakar, S.A. and Abidin, H. (2025) … (rest of the entry unchanged). |
| S-5 | should-fix | References: "Microsoft (n.d.b) Connect to SAP from workflows in Azure Logic Apps" and "Microsoft (n.d.c) Azure Machine Learning pricing" | The new title starts with "Connect", so n.d.b now sorts **after** n.d.c "Azure…". The a/b/c suffixes are no longer in title order, which the rest of the list follows. The page's own title is "Access SAP from workflows". | Microsoft (n.d.b) *Access SAP from workflows in Azure Logic Apps*. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-using-sap-connector (Accessed: 14 December 2026). No in-text change is needed. |
| m-1 | minor | References: "Amazon Web Services (2025a) AWS expands IoT…" and "(2025b) Amazon SageMaker AI…" | By title ("Amazon…" < "AWS…"), and also by date (5 Feb before 31 Jul), the SageMaker post should be 2025a. All three in-text uses cite "2025a; 2025b" together, so the text is unaffected. | Swap the two labels and their order in the list: "Amazon Web Services (2025a) *Amazon SageMaker AI is now available in Asia Pacific (Malaysia)*, 5 February. …" then "Amazon Web Services (2025b) *AWS expands IoT service coverage to AWS Europe (Spain) and AWS Asia Pacific (Malaysia) Regions*, 31 July. …" |
| m-2 | minor | References: "Malaysian Palm Oil Board (MPOB) (2026) Overview of the Malaysian oil palm industry 2025" | The PDF title is "Overview of the Malaysian Oil Palm Industry **in** 2025". | Malaysian Palm Oil Board (MPOB) (2026) *Overview of the Malaysian oil palm industry in 2025*. Bangi: MPOB. Available at: https://bepi.mpob.gov.my/images/overview/Overview2025.pdf (Accessed: 14 December 2026). |
| m-3 | minor | References: "Microsoft (n.d.e) Products available by region" | The page title is "Product Availability by Region". | Microsoft (n.d.e) *Product availability by region*. Available at: https://azure.microsoft.com/en-us/explore/global-infrastructure/products-by-region/table (Accessed: 13 December 2026). |
| m-4 | minor | References: "Microsoft (2026c) MQTT broker overview – Azure Event Grid" | Paraphrased title. The page heading is "Overview of the MQTT broker feature in Azure Event Grid". | Microsoft (2026c) *Overview of the MQTT broker feature in Azure Event Grid*. Microsoft Learn. Available at: https://learn.microsoft.com/en-us/azure/event-grid/mqtt-overview (Accessed: 14 December 2026). |
| m-5 | minor (no change needed) | References: "Gerstenhaber, M. and Bachman, M. (2026) … 22 April" | v2 and CHECK_V2 have 23 April. The page metadata says `datePublished 2026-04-22`, and the byline shown in Malaysian time is "April 23, 2026". Both are defensible. | Keep "22 April", or revert to "23 April". Either is acceptable. |
| m-6 | minor (optional) | References: Clark (2022) and Google Earth Engine (n.d.) | Access date is 23 November 2026, while all other entries are 13 or 14 December. These are true access dates, so this is not an error. | Optionally change both to "(Accessed: 14 December 2026)". Both URLs returned 200 today. |

**Not defects (checked):**
- Alphabetical order is correct throughout.
- There are no line-broken URLs (no `w:br` inside entries) and no doubled punctuation.
- The three DOI entries (Ahmadi, Che Hassan, Khoo and Chong) correctly have no access date, and all three DOIs resolve.
- Italics are present on the title or container of 62 of the 64 entries; the two without italics are S-1 and S-2.
- CHECK_V2 S-1 is applied (IBM n.d.d "access … restricted and not publicly available"), and so are S-2 (IBM C6 wording) and S-3 (MPOCC spelled out).

## 4. URL and claim check (14 Dec 2026, curl HEAD/GET, from this network)

**Status of all 61 URLs and 3 DOIs:**
- **55 return 200.**
- **404 (3):** Chong (M-3), Ramendran (M-4) and AWS 2026a (S-3). The corrected URLs return 200.
- **403/405/429 to automated requests (4):** IBM n.d.b and n.d.d, Microsoft n.d.e (200 on retry) and Planetary Computer. These are bot filters, not broken links. IBM n.d.b, IBM n.d.d and Planetary Computer were verified in CHECK_V2.
- **503 (1):** shdl.mmu.edu.my, **not reachable from this network** (3 tries).

All entries new or changed since v2 are covered below, plus 12 spot-checks behind key numbers.

| Source | Claim in the docx | Result |
|---|---|---|
| The Star (2020) (**new**, replaces Jelani et al. 2018) | 2.2.2 "planters were forced to extend the harvesting interval to approximately 20 days as opposed to the normal 10-12 days"; reused in 3.4.3 | **Confirmed.** The page quotes "extend the harvesting rounds to a 20-day interval compared with the usual 10-12-day intervals"; dated 08.08.2020. Headline is "Labour…" (S-1). |
| Amazon Web Services (2025a) (**new**) | 3.3.2, Table 6, App C2: IoT Core and Greengrass in the Malaysian region | **Confirmed.** "Posted on: Jul 31, 2025 … AWS IoT Core … and AWS IoT Greengrass are now available in … Asia Pacific (Malaysia)". The title matches. |
| Amazon Web Services (2025b) (**new**) | Same places: SageMaker AI in the Malaysian region | **Confirmed.** "Posted on: Feb 5, 2025 … build, train, and deploy ML models in Asia Pacific (Malaysia)". The title matches. |
| Amazon Web Services (2025c) (relabelled) | 3.3.3, App C7: AppFlow not offered in Malaysia | URL 200. Content unchanged since CHECK_V2 #12 (verified there). |
| BSI Services Malaysia (2024) (year changed) | 2.1.1, 3.3.3: SD Guthrie estate master data in SAP | **Confirmed.** The PDF says "Date of Final Report: 05/04/2024" (so 2024 is correct), and the supply-base section reads "Master listing in SAP System". |
| MSPO and EFI (2024) (year changed) | 2.2.4: 87% certified by April 2024; 31 Dec 2019 cut-off; Table 10: polygons for plantations > 4 ha | **Confirmed.** "© KAMI, 2024" and PDF created Oct 2024 (so 2024 is correct). "As of April 2024, 87% of Malaysia's oil palm planted area…"; "cut-off date of 31 December 2019"; "…plantations larger than four hectares". |
| Kwang et al. (2025) (authors changed) | 2.3.2, 3.5: 74% of early-infected trees, 84% overall | **Not reachable from this network** (503). The figures match `01_research/02_cognitive_capabilities.md` (84% overall, 74% sensitivity). Authors unverified (S-4). |
| Chong (2026) (URL and title changed) | 2.1.2, 2.2.4: fertiliser ≈30% of production cost; a 40% cut → ≥20% yield loss over 18–24 months | **Confirmed** at the original URL: "Fertiliser accounts for about 30% of an estate's cost of production"; "a substantial fertiliser cut of around 40% could reduce yields by 20% or more over the following 18 to 24 months". The docx URL is 404 (M-3). |
| Ramendran (2026) (URL and title changed) | 2.2.2: about 80% foreign workers; RM7.5–20 bn lost a year (MEF) | **Confirmed** at the original URL: "between RM7.5bil and RM20bil annually, says Malaysian Employers Federation"; "about 80% of the workforce". The docx URL is 404 (M-4). |
| Gerstenhaber and Bachman (2026) (date changed) | 3.3.1: Gemini Enterprise Agent Platform | URL 200. Title and authors (Michael Gerstenhaber, Michael Bachman) match. Date: see m-5. |
| Microsoft (n.d.b), (2026c), (2026d), (n.d.e) (titles changed) | Logic Apps SAP connector; Event Grid MQTT; AutoML images; products by region | All URLs 200. The new titles match the page H1 for n.d.b and 2026d. For 2026c and n.d.e see m-4 and m-3; for n.d.b order see S-5. |
| MPOB (2026) (title changed) | ES/Intro: record CPO output of 20.28 Mt; 2.2.2: OER 19.67% → 19.74%; 2.2.4: EU takes 6.8% of exports | **Confirmed** from the PDF: "20.28 million tonnes", "19.74 percent vis-à-vis 19.67 percent", "EU stood at 1.03 million tonnes (6.8%)". The title lacks "in" (m-2). |
| Che Hassan et al. (2026) | 2.3.1: YOLO11, 11,613 images, mAP 98.3%, ~7.7 ms/frame; "published online 17 August" | **Confirmed.** The JOPR page reads "Published Online: 17 August 2026" and the DOI resolves. The figures match the 01_research notes. |
| The Edge Malaysia (2025) | 2.1.1: land-to-labour ratio rose from 10.7 ha (2019) to 13–13.5 ha; 15 ha target by 2028 | **Confirmed.** "jumped to 13ha to 13.5ha per worker from 10.7ha in 2019 … 'Our next target is 15ha by 2028'". |
| Microsoft (2026e) | 3.2.3, 3.2.6, 3.3.3: recovery validated after up to 45 days offline in tested configurations | **Confirmed verbatim.** |
| New Straits Times (2019) | 2.1.1, 3.1.3, 4.2.2: FELDA's 112,635 settler families | **Confirmed** ("There are 112,635 settler families nationwide"). |
| Abdul Hadi et al. (2026) (reformatted, access date) | 2.1.3: mills sample 50–100 bunches per 5–20 t consignment | URL 200 (PDF). Content unchanged since v2 (CHECK_D76). |
| Ahmadi et al. (2023), Khoo and Chong (2023) | 3.2.8: early detection about 64%; 2.2.3: symptoms at ~60–70% infection, up to 43% loss, 860,610 ha by 2040 (secondary citation) | DOIs resolve (Copernicus, Frontiers). The figures match 01_research and v2. |
| All other reworded entries (AWS n.d.a–g, Google Cloud, IBM, MPOCC, IOI, EC, Earthworm, LoRa, Mayer Brown, Edge 2026a/b, Yee, Registry, Earth Engine) | Unchanged claims | URLs 200 (IBM 403 = bot filter). Only punctuation, series names and access dates changed. Claims verified in CHECK_V2 / CHECK_D76. |

**Key numbers:** every number checked matches its cited source or the 01_research notes. No mismatches were found.
