# Reels: automatic posting (Baggu + Dealu)

Ye folder Super Deals India ke Reels (5 Baggu + 6 "Dealu: The Art of Deals") ko apne-aap Instagram aur Facebook Page pe post karta hai.

## Kaise chalta hai
- `.github/workflows/reels.yml` din mein har ghante chalta hai (GitHub scheduled runs kabhi kabhi ghanto late chalte hain). Post sirf 12:30 PM se 9 PM IST ke beech hota hai, aur ek din mein maximum ek Reel.
- `content/reels_calendar.csv` mein jis din ka Reel hai, us din: Baggu episode (`ep1`-`ep5`) ho to GitHub `reels/series/` ke code se video banata hai; Dealu episode (`dealu1`-`dealu6`) ho to `reels/dealu/` ka bana hua video seedha use hota hai. Phir Instagram aur Facebook Page pe Reel post hota hai.
- Jo Reel post ho chuka hai, wo `posts/reels_posted.json` mein likha jaata hai, isliye koi Reel do baar post nahi hota.
- Agar kisi din post miss ho jaaye, to agle din wahi Reel pehle jaayega (ek din mein ek hi).
- Wahi `IG_ACCESS_TOKEN` aur `IG_USER_ID` secrets use hote hain jo daily carousel use karta hai. Kuch naya set nahi karna.

## Schedule
| Date | Reel |
|------|------|
| 1 Dec 2026 | Baggu Ep1 Electronics: Price Shock (posted) |
| 3 Dec 2026 | Baggu Ep2 Beauty: The Long Bill (posted) |
| 6 Dec 2026 | Baggu Ep3 Fashion: Window Shopping (posted) |
| 6 Dec 2026 | Dealu Ep1 Pehli Galti (Sale ka Sabr) (posted) |
| 7 Dec 2026 | Dealu Ep2 Coupon Combo |
| 8 Dec 2026 | Dealu Ep3 Nakli Sale ka Jaal |
| 9 Dec 2026 | Dealu Ep4 Flash Sale ki Raftaar |
| 10 Dec 2026 | Dealu Ep5 Cart ka Dhyaan |
| 11 Dec 2026 | Dealu Ep6 Antim Pariksha (Finale) |
| 12 Dec 2026 | DEALVERSE Ep1 Captain Coupon ki Shuruaat (`dealu7`) |
| 13 Dec 2026 | DEALVERSE Ep2 Radar Rani ka Scan (`dealu8`) |
| 14 Dec 2026 | DEALVERSE Ep3 Turbo Tez vs Fake Timer (`dealu9`) |

Baggu Ep4 aur Ep5 abhi schedule se hata diye gaye hain (code `reels/series/` mein hai; wapas lagane ho to calendar mein row add karo).

Custom cover: `reels/dealu/<episode>_cover.jpg` (jaise `dealu7_cover.jpg`) rakho to Instagram wahi cover lagata hai; na ho to `thumb_offset_ms` wala frame.

Date ya caption badalna ho to `content/reels_calendar.csv` edit karo. Caption mein `||` ka matlab hai nayi line.

## Test (kuch post nahi hoga)
GitHub > Actions > "Scheduled Reels (Baggu + Dealu)" > Run workflow > date mein `2026-12-01` likho > "dry_run" tick karo > Run.
Agar "DRY RUN OK" aaye, to sab theek hai. Ye video bana kar Instagram pe upload karta hai par publish nahi karta.
Bana hua video us run ke "Artifacts" mein milta hai.

## Ek Reel abhi post karna ho
Actions > Run workflow > date mein us Reel ki calendar date likho, dry_run khaali chhodo > Run.

## Facebook band karna ho
Settings > Secrets and variables > Actions > Variables > `POST_TO_FACEBOOK` = `false`.
