# 90-day growth roadmap: Scrap My Car Guildford

Starts on 11 December 2026. The baseline (last 3 months of Google Search Console) is 1 click, 1,169 impressions and an average position of 60.95. The site first appeared in Google on 16 October 2026.

None of the steps below happens by itself. The only scheduled automation is the GitHub Actions monitor: a daily technical check and a weekly competitor snapshot. It runs only once it has been merged to the default branch. Everything else is a manual task, and each one names who does it.

## Days 1–30 (11 Dec – 9 Jan): fix the foundations

| # | Task | Who | Needs |
|---|---|---|---|
| 1 | Make the apex domain `scrapmycarguildford.co.uk` do a 301 redirect to `https://www.scrapmycarguildford.co.uk`. It currently shows a GoDaddy parking page. | Owner | GoDaddy domain forwarding, or the custom-domain settings in Lovable |
| 2 | Review and publish the Lovable draft `drft_01m9jdw0qgea5sy0wqrcxsyvsb`, which has 8 changes. | Owner | Approval |
| 3 | After publishing, request indexing for the 18 URLs in `priority-indexing-urls.txt`, about 10 a day. | Owner | GSC access |
| 4 | Install GA4 with events for call clicks, WhatsApp clicks and form submissions. | Owner, then Lovable | GA4 measurement ID |
| 5 | Link and verify the Google Business Profile, and check it against `google-business-profile-audit.csv`. | Owner | GBP access |
| 6 | Merge the monitoring workflow to `main` so the daily and weekly runs start. | Owner | Approval |
| 7 | Answer the open questions in `owner-approval-register.csv`: EVs, salvage and breakers, new towns, and the wording for the Certificate of Destruction. | Owner | — |

## Days 31–60 (10 Jan – 8 Feb): improve the pages that already rank

- Make the homepage the clear target for "scrap my car guildford" (320 a month in Semrush, KD 10). The `/areas` hub currently outranks it, at position 34 against 59.7.
- Strengthen the area pages for the towns with the most demand: Woking, Farnborough, Leatherhead, Camberley and Farnham. Use only real local facts and photos.
- Recheck the jump-start town pages in GSC. Egham, Guildford and Camberley were at positions 9–11 before the draft retitled them.
- Add the salvage, breakers and EV wording only once the owner has confirmed it.
- Add town pages only for towns the owner confirms they collect from. Banstead, Ewell, Oxted, Frimley and Normandy already show impressions.
- Ask for genuine Google reviews after each job.
- Read the competitor-change alerts each week, once the monitor is scheduled.

## Days 61–90 (9 Feb – 10 Mar): measure and decide

- Compare GSC for 10 Jan – 6 Feb against 11 Nov – 8 Dec on clicks, impressions, position, and the jump-start and area queries.
- Once GA4 is in, use its first full month to see which pages produce calls and forms.
- Build on the page types that gained, and review the ones that did not.
- Before 1 March, prepare GBP posts and a homepage message for the March 2027 plate change. Whether that period brings more scrapping is a hypothesis to check against data.
- Plan the next quarter from measured results. Store GSC credentials only if the owner wants the data pulled automatically.

## What success would look like (directional, not a promise)

- The apex domain redirects.
- GA4 is recording leads.
- GBP is verified and has genuine reviews.
- The jump-start town pages move from positions 9–11 onto page one.
- Clicks from Google rise from the baseline of 1 click in 3 months.

No ranking or traffic outcome is guaranteed.
