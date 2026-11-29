# Baggu Reels: automatic posting

Ye folder Super Deals India ke 5 Baggu Reels ko apne-aap Instagram aur Facebook Page pe post karta hai.

## Kaise chalta hai
- `.github/workflows/reels.yml` roz 12:45 PM IST pe chalta hai.
- `content/reels_calendar.csv` mein jis din ka Reel hai, us din GitHub `reels/series/` ke code se video banata hai (lagbhag 2 minute), phir Instagram pe Reel aur Facebook Page pe Reel post karta hai.
- Jo Reel post ho chuka hai, wo `posts/reels_posted.json` mein likha jaata hai, isliye koi Reel do baar post nahi hota.
- Agar kisi din post fail ho jaaye, to agle din wahi Reel pehle jaayega.
- Wahi `IG_ACCESS_TOKEN` aur `IG_USER_ID` secrets use hote hain jo daily carousel use karta hai. Kuch naya set nahi karna.

## Schedule
| Date | Episode |
|------|---------|
| 1 Dec 2026 | Ep1 Electronics: Price Shock |
| 3 Dec 2026 | Ep2 Beauty: The Long Bill |
| 5 Dec 2026 | Ep3 Fashion: Window Shopping |
| 7 Dec 2026 | Ep4 Kitchen: Mixer Mayhem |
| 9 Dec 2026 | Ep5 WhatsApp: Always Late |

Date ya caption badalna ho to `content/reels_calendar.csv` edit karo. Caption mein `||` ka matlab hai nayi line.

## Test (kuch post nahi hoga)
GitHub > Actions > "Scheduled Reels (Baggu series)" > Run workflow > date mein `2026-12-01` likho > "dry_run" tick karo > Run.
Agar "DRY RUN OK" aaye, to sab theek hai. Ye video bana kar Instagram pe upload karta hai par publish nahi karta.
Bana hua video us run ke "Artifacts" mein milta hai.

## Ek Reel abhi post karna ho
Actions > Run workflow > date mein us Reel ki calendar date likho, dry_run khaali chhodo > Run.

## Facebook band karna ho
Settings > Secrets and variables > Actions > Variables > `POST_TO_FACEBOOK` = `false`.
