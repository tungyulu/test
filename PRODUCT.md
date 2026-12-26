# Product

<!-- impeccable:product-schema 1 -->

> Scope: this record covers three surfaces of the personal site **我的小工具** (GitHub Pages, `https://tungyulu.github.io/test/`): the **site hub** (`index.html`), the **blackjack table** (`blackjack-game.html`) and its strategy trainer (`blackjack.html`), which share one look, the trip's **live-camera page** (`livecam.html`), the **Yacht dice game** (`yacht.html`), the **NBA fantasy board** (`nba-auction.html`) and the **investment plan** (`invest.html`), each in its own section directly below, and the **Japan autumn road-trip itinerary** (`trip.html`, every section after them). The other pages (betting tracker, usage dashboard, golf analyzer, Yōtei checklist, Tamagotchi guide, Congress trades daily, etc.) are independent personal tools with their own looks and are not described here beyond their one-line entry in the hub.

## Site hub · 我的小工具 (`index.html`)

**Users.** The owner (Traditional Chinese, Taiwan), on phone and desktop about equally, opening the hub to jump into one of their tools. The hub link is also shared with friends, who should understand what each tool is from its entry alone.

**Purpose.** The front door to nineteen single-file tools. Success: the owner finds and opens any tool in a couple of seconds, and a friend can tell what each one does and pick one that interests them.

**Content (confirmed grouping, in this order).**
- 旅行: 關東秋季紅葉巡航 (`trip.html`), 東京近郊即時影像 (`livecam.html`)
- 遊戲: 快艇骰子 (`yacht.html`), 21點實戰牌桌 (`blackjack-game.html`), 21點機率決策挑戰 (`blackjack.html`), 羊蹄山戰鬼 收集清單 (`yotei.html`), 塔麻可吉樂園攻略 (`tamagotchi.html`), 電子雞飼養箱 (`pet-tank.html`), GTA VI 攻略清單 (`gta6.html`), 轉刀球 (`orbit-blades.html`)
- 運動: NBA 拍賣選秀板 (`nba-auction.html`), 高爾夫球軌跡追蹤 (`golf.html`), 運彩投注紀錄 (`betting.html`), 台灣百岳攀登清單 (`baiyue.html`)
- 理財與筆記: 投資作戰表 (`invest.html`), 國會交易日報 (`congress-trades.html`), Dyson 選購比對 (`dyson.html`), Usage Dashboard (`usage.html`)

**Constraints.** Static single HTML file at the Pages root, no build step. The name 「我的小工具」 is kept. The hub never restyles the tools themselves; each keeps its own look. Every tool must stay reachable; adding a tool later must be a small, obvious edit. No tracking, accounts or invented usage numbers: the hub does not know how often a tool is used.

**Evidence on hand.** The tool names, file names and one-line descriptions from the existing hub and CLAUDE.md. No screenshots, logos or usage data exist; none may be invented.

## Blackjack table · 21點實戰牌桌 (`blackjack-game.html`)

**Users.** The owner, on phone and desktop about equally (one-handed phone sessions matter as much as a desk session with the data panels open). Linked from the hub, so friends open it too.

**Purpose.** A playable blackjack table with virtual chips that doubles as a basic-strategy gym. Playing feel and learning matter equally: the table is the lead, and the coaching and odds stay one glance away, never buried. Success: a round deals, plays and settles with real table feel, and after any decision the player can see whether the chart agrees and why.

**Capabilities that must survive any redesign.**
- The rule set, shared with `blackjack.html`: 6 decks, S17, DAS, late surrender, dealer peek, blackjack 3:2, split to 4 hands, split aces one card, insurance / even money 2:1. Every two-card hand must give the same chart answer on both pages.
- Casino-style betting: pick a chip (10 / 50 / 100 / 500), tap a bet circle. Main bet 10–2,000 (required); side bets 完美對子 Perfect Pairs and 21+3, each ≤ 500. Undo, clear, last bet, double the bet, deal; deal-same-bet after a round; a 1,000 refill when broke.
- A real shuffled 6-deck shoe with a 72–78 % cut card; 0–4 computer players seated before the user who play perfect basic strategy.
- Actions hit / stand / double / split / surrender, with insurance and even money when the dealer shows an A.
- The strategy coach grading every decision, an optional 策略提示 that marks the recommended action, the full 繁體中文 strategy chart and the rules-and-probability explainer.
- Live odds (next-card bust, dealer final distribution, stand outcome, dealer up-card strength, dealer blackjack chance during insurance), the side-bet paytable with exact odds and house edge, shoe penetration and the Hi-Lo running / true count (hidden until shown), stats and recent-round history.
- An always-visible 本次輸贏 (session net); the data panels can be hidden as a whole and collapsed one by one; keyboard shortcuts (1–4, Backspace, C, Space/Enter, H S D P R, Y/N, B, Esc).
- Nothing is saved, by request: a refresh restarts at 1,000 chips with empty stats and default switches.
- Static single self-contained HTML file (no CDN), Traditional Chinese.

**The trainer (`blackjack.html`, 21點機率決策挑戰).** The same device, as a drill page: a 10 / 20 / 50 / 100-question challenge of random hands (including insurance questions) graded against the same strategy tables, with score, streak and accuracy, a four-part explanation after each answer, next-card bust odds, a per-situation Monte Carlo EV comparison (1,000 / 4,000 / 10,000 runs), the strategy chart and rules leaflet, and an end-of-round summary. Nothing is saved.

**Evidence on hand.** The rule texts, paytables and strategy tables already in the two pages. Chips are virtual; nothing may suggest real-money play, a real casino brand or invented odds.

## Orbit blades · 轉刀球 (`orbit-blades.html`)

**Users.** The owner, mostly one-handed on a phone; friends through the hub.

**Purpose.** A game that plays like the one in a screen recording the owner supplied on 2026-12-26 (a playable ad for "Ball of Ages"): one drag moves the ball, the blades circling it do the fighting, eating makes it grow. The recording is the reference for look, pace and rules; the name, logo, ball names and all sprites are this site's own, and the original's must not be copied in.

**Capabilities that must survive any redesign.** Floating drag stick, mouse and arrow / WASD keys; rings of 4 / 6 / 8 / 10 … blades turning against each other; HP shown as the fill of the ball; the gold food ring; +1 BLADE / MAX HP / SIZE callouts with a kill combo; a full ring brings NEW CHALLENGERS and pulls the camera back; red arrows for bigger balls off screen; EATEN! and a result card; pause, mute, best result kept on the device. Endless, no ads, no accounts, works offline.

**Two modes, chosen on the start card (2026-12-27).** 經典 is the first version; the owner likes it, so its rules and pace stay as they were. 升級路線 answers "it levels too fast": slower levels, tougher balls, and at every level the game stops, gives one blade and offers one card from each route (刀刃 attack, 身體 survival, 節奏 tempo), with a breakthrough card at the 4th and 8th pick of a route. Every route must stay playable on its own. Each mode keeps its own best result.

## Live cameras · 東京近郊即時影像 (`livecam.html`)

**Users.** The two travellers of the trip, on phone and desktop about equally, and equally before the trip (at home, looking at the places) and during it (on the road in Kanto). Linked from the hub and from `trip.html`.

**Purpose.** Show what the trip's places look like right now and whether now is the time to go. Opening the page answers today's plan and the weather there first (before the trip: day 1), cameras second. Success: in a few seconds either traveller knows what is booked today, what to wear where they are going, whether Fuji is out, and can open a live camera of any stop.

**Capabilities that must survive any redesign.** About a hundred verified YouTube live cameras grouped by region and area with Chinese names, live frame thumbnails refreshed every minute (only while on screen), 載入中 / LIVE / 夜間 / 停格 / 無畫面 states from frame loading, the network and the sun position (a YouTube placeholder is 無畫面), the last good weather kept for offline use, favourites, region and mode filters (收藏, 自駕・路面, 富士山); TW and JP clocks; Open-Meteo weather per area with clothing advice, a ticker and a comparison table, a pack list, Fuji visibility from cloud / code / visibility, a road reading (not official road status) and the 2026-09-01 30 km/h residential-road law note with official links; three automatic picks with their reason; the 8-day trip panel that mirrors `trip.html` (route, note, that day's weather or forecast, that day's cameras); light / dark / system theme; the credits and legal notes (no images stored or rebroadcast; weather CC BY 4.0).

**Evidence on hand.** The camera list, routes and notes already in the page and `trip.html`. Readings (rec, Fuji, road) are derived estimates and must say so; nothing may suggest official status.

## Yacht dice · 快艇骰子 (`yacht.html`)

**Users.** The owner, on phone and desktop about equally, alone against the CPU or with a friend passing one device. Linked from the hub's 遊戲 lot.

**Purpose.** A quick game of Yacht that is fun to watch: the race between the two scores should be visible at a glance, not read off a table. Success: a turn is roll → keep → roll → pick a row with no explanation needed, and either player can tell who is ahead and by how much from across the table.

**Capabilities that must survive any redesign.** Five dice, up to three rolls a turn, holding any dice between rolls; thirteen categories (一點–六點, 三同, 四同, 葫蘆 25, 小順 30, 大順 40, 快艇 50, 機會) with the upper bonus of 35 at 63; 1P vs CPU (the greedy CPU: best-scoring open row, holds for it, rerolls twice) and 2P on one device; a preview of every open row's score for the current roll; the final board with the winner or a tie; a way back to the hub. Nothing is saved (by design: a refresh starts a new game). No new rules or features without the owner asking.

## NBA fantasy board · NBA 拍賣選秀板 (`nba-auction.html`)

**Users.** The owner, manager of the team 創沒有未來 in a 14-team 2026-27 fantasy league on Yahoo, on phone and desktop about equally, all season long. Linked from the hub's 運動 lot.

**Purpose.** Built as an auction board for the 2026-09-29 draft; since the draft it is the owner's season tool. Opening the page answers "where does my team stand and what is weak" first (rank, average categories won per week, the weekly money at the league's bet, weak categories), then the 14-team table, the trade calculator, suggested trades and free agents. Success: in a few seconds the owner knows their standing and what to fix, and can price any trade offer from a league-mate in a few taps.

**Capabilities that must survive any redesign.**
- The league's rules: traditional 9-cat (PTS, REB, AST, STL, BLK, 3PM, FG%, FT%, TO), head-to-head with every category its own win or loss, daily lineups, 14 teams of 14 (11 starters + 3 bench), 4 IL slots, $200 auction; the bet is $60 × (categories won − lost) per week over a 20-week regular season.
- About 240 hand-made 2026-27 projections and the valuation built on them: per-game z-scores, suggested price, the 0–100 recommendation index with S/A/B/C/D grades, the tags (值得搶, 易溢價, 適合 punt, rookie classes), each player's nine-category heatmap, punt toggles that re-price everything.
- League mode: the 聯盟戰力 table (14 teams by weekly W–L and $/week, nine category ranks, each roster with draft price against value, strengths and weaknesses); my team's rank, weekly record, $/week and season estimate, category ranks and weekly margin against every team; the 交易試算 calculator (any players with any team or the free-agent pool, before → after for both teams and the nine category win rates, apply and undo); 1-for-1 trade suggestions that do not hurt the partner and pass the draft-price check, and free-agent pickups; changing any player's owner; the two-step 還原成選秀名單.
- The auction tracker (budget, max bid, inflation, tiers, $200 plans, tips) stays in the page for next season's draft and is hidden in league mode.
- Search, sort, position / rookie-class / 值得搶 / free-agent filters; tooltips on heat cells and tiers.
- Rosters, applied trades and settings persist per device (localStorage `nba-auction-2026-v1`); a new embedded draft list (`DRAFT_ID`) replaces local edits on every device.
- The league numbers come from the analytic engine (no sampling noise); the 14 fantasy team names show exactly as the managers named them.
- Static single HTML file on GitHub Pages, Traditional Chinese.

**Binding preferences (2026-10-02).** Numbers stay easy to compare: league, roster and player data stay in aligned rows and columns, never split into separate cards. Nothing the owner checks often (standing, category ranks, trade results) hides behind extra taps or nested panels.

**Brand commitment (2026-10-02, after the critique).** The owner retired the tactics-board look (it read as cheap: hardware chrome, magnets and tape on every element, a handwriting face for numbers). The page is the category standard played straight: a clean fantasy-sports data app at the craft level of Yahoo Fantasy, Sleeper, ESPN Fantasy and Basketball Monster. Those products set the bar for finish, not a template to copy: none of their branding, colours-as-identity, logos or layouts. No metaphor costume of any kind. The player table keeps all of its information; only explanation that repeats what is already on screen goes.

**Evidence on hand.** The projections (estimates compiled 2026-09-28 from ESPN's rankings, team news and 2025-26 stats, with camp-news adjustments), the official 196 draft picks, the league's rosters as re-pasted on 2026-11-02 (every trade and pickup since the draft, 220 players including IL) and the team names exactly as the league shows them. The projections are estimates and the page says so. No NBA, team or Yahoo logos and no player photos are on hand; none may be added or imitated, and nothing may look like an official NBA or Yahoo product.

## Investment plan · 投資作戰表 (`invest.html`)

**Users.** The owner (Traditional Chinese, Taiwan), a small retail investor in Taiwan stocks and ETFs, on phone and desktop. Linked from the hub's 理財與筆記 lot; the page is public on GitHub Pages, so it never shows account numbers or the owner's name.

**Purpose.** The owner's own forward plan for the portfolio: what happens next and how far the plan has come. Opening the page answers "where is the plan now" first (the next dated action, the cash buffer against its floor, the open short-term position and its exit date), then the standing rules, the price conditions, the current allocation against its targets and the short-term ETF choice. Success: in a few seconds the owner knows the next thing to do and whether any rule applies today.

**Content that must survive any redesign.**
- The monthly DCA: 0050 NT$15,000 + 00878 NT$5,000 (the whole NT$20,000), never paused; 0050 is not sold to rebalance.
- The cash buffer: floor NT$10,000, at NT$3,168 after the 2026-09-29 sale; it fills from selling one MediaTek share when the price is ≥ 5,000, 00878 dividends and extra income; kept outside the settlement account.
- The rules: individual stocks and theme / active ETFs only with extra money, at most 20 % together and 6 % per stock; known large expenses saved ahead by lowering that month's DCA; the emergency sell order buffer → satellites → 00878 → 0050; sale proceeds are not reinvested before their purpose is done; no buying after a +5 % gap.
- The October short-term plan (decided 2026-10-05): with about NT$40,000 of extra money, top the buffer up first (~6,832), then at most ~33,000 into one active ETF — 00981A, or 00985A for lower volatility — with a −8 % stop and a full exit before 11/4 so cash settles 11/6, before the 11/7 trip.
- The price conditions: MediaTek (sell 1 at ≥ 5,000, buy back < 4,500, re-check < 3,900), GUC (1 share at 5,600–5,800, 1 more at 5,200–5,400, cap 2, no chase > 6,300, re-check < 4,900), Shin Zu Shing (wait for October revenue), Macronix (no buy-back), 00757 (hold).
- Current holdings in brief (value, share, role) and the allocation targets: 0050 70–80 %, 00878 15–25 %, satellites ≤ 20 %.
- Past material (the 9/29 trades, the September review, the version log and every source) stays reachable but folded away at the end, by the owner's choice on 2026-10-05.
- Static single self-contained HTML file, Traditional Chinese; gains and losses are never coloured red/green (Taiwan broker apps use red = up).

**Evidence on hand.** The holdings snapshot from the 2026-09-29 broker screenshot, the 9/29 trade records, prices and fund facts from 10/1–10/2 search results (cited on the page). Everything is the owner's personal note, not investment advice, and the page says so. No bank, broker or fund logos; nothing may look like a real bank's or broker's document.

## Active ETF portfolio · 持股異動日報 (`etf-00981a.html`)

**Users.** The owner, following Uni-President's active ETFs — 00981A 台股增長 (the active ETF named in the October short-term plan), 00403A 升級50, 00988A 全球創新 and 00411A 前沿科技 (added 2026-10-19) — one at a time behind fund tabs, plus an overview tab of what all four bought and sold on the same day (which stocks two or more funds bought or sold together, and where they disagreed), mostly on the phone after the close. Linked from the hub's 理財與筆記 lot.

**Purpose.** Answer every trading evening: what did the manager buy and sell today (new, removed, added, cut — in lots and an estimated amount at the close), how did the holdings move today (each stock's change, and which ones pulled or dragged the fund via previous-day weight × change), and how a single stock's position has changed since listing. Any past day can be opened and compared with 1 / 5 / 20 / 60 trading days earlier.

**Content that must survive any redesign.**
- Data is each fund's own published basket (統一投信 PCF), one snapshot per trading day since the fund started, kept in `data/etf-<ticker>.json` by a daily GitHub Actions job; Taiwan funds' prices are TWSE / TPEx closing quotes. Global funds' holdings are priced from the basket's own valuation in their own currency (the change is against the previous basket, without FX), amounts are converted to NTD and say so, and the page explains that a global basket is two business days behind. Sources and the update time are on the page.
- A position the fund reports at 0.00 % (usually one lot kept after selling out) counts as sold; buying it back counts as new; changes that never touch a real weight (parked → gone, parked → parked) are not trades. Trade amounts are estimates at the closing price and say so. On an ex-dividend day a listed stock's change is measured from TWSE's ex-dividend reference price, never shown as 0; OTC ex-dividend days show no change (—).
- Price changes use the Taiwan quote convention (red up, green down) and always carry a sign and an arrow; buy / sell are never coloured red / green (filled vs outlined tags).
- Not investment advice, and the page says so. No fund-company or exchange logos.

## Virtual pet · 電子雞飼養箱 (`pet-tank.html`)

**Users.** The owner (and friends opening the hub), mostly on the phone in short visits through the day and before bed, sometimes on desktop. Linked from the hub's 遊戲 lot.

**Purpose.** A web virtual pet that lives on the real clock, with rules simplified from Tamagotchi Paradise as documented in `tamagotchi.html`. Opening the page answers "how is it doing and what does it need" first (the pet in its tank, hunger, mood, poop, whether it is calling, asleep or sick), then what it will grow into. Success: in a few seconds the owner knows what to do, does it in one or two taps, and over days watches care choices turn into a different character.

**Content that must survive any redesign.**
- Real time (owner's choice, 2026-10-20): life goes on while the page is closed and is caught up on reopen (up to 30 days), with a summary of what happened. No fast-forward in the UI.
- Simplified Paradise rules (owner's choice): six fields as six tanks; egg (1 min) → baby (~1 h, 4 field cells every 15 min in one tank) → kid of that field (1 day; food cells grown from 5 points of one cell's foods) → young (1 day; one food cell = that line, none or two = omnivore) → adult by the young stage's tornado count (0–1 / 2–5 / 6+) or the field's hidden character (0 tornadoes, 5 rice balls, 5 suns, not omnivore). Care: feeding (milk for babies; +1 / +2 foods always, +4 foods restocked to 2 at 06:00; pellets; snacks), play (a best-of-five guessing game), poop, grooming, lamp and the sleep schedule (22–6 asleep, 6–10 wakeable, 19–22 sleeps when the lamp goes off), illness and medicine, calls that turn into tornadoes after 15 minutes. No planet levels, space travel, marriage or shop money.
- 86 original characters (owner's choice): egg, baby, 6 kids, 18 youngs, 54 adults, 6 hidden, each with an original name and one-line description, drawn as flat colour planes. No Bandai names, sprites or logos; the page says the characters are original.
- Retired adults live in their tank on the shelf (4 per tank); tapping any tank on the shelf shows it in the big glass with its residents walking about, and a visit bar leads back to the pet (or moves an egg / baby there); the binder shows every character, seen ones with name and picture, unseen as silhouettes, each with how to raise it; a care sheet explains the rules.
- Progress is saved in this browser only (localStorage `pet-tank-v1`); a blocked store is reported; 全部重來 is two-step.

**Evidence on hand.** The Paradise mechanics in `tamagotchi.html` (compiled from two Traditional Chinese guides). Everything else (names, art, foods) is the page's own invention and is labelled as original.

## GTA VI guide · GTA VI 攻略清單 (`gta6.html`)

**Users.** The owner, playing Grand Theft Auto VI (released 2026-11-19, PS5 / Xbox Series; no PC version, GTA Online not live) on a TV, with the page open on a phone beside them as a second screen. Linked from the hub's 遊戲 lot.

**Purpose (owner's decisions, 2026-11-27).** One page to look up where the rare vehicles are, what each gang operation holds worth taking, plus collectibles, weapons, money making and mission unlocks, and to tick off progress while playing. Spoilers are shown, not hidden.

**Content rules.**
- Five categories: 稀有車, 幫派據點, 收集品, 武器, 賺錢與任務.
- Accuracy over volume: an item is 「兩站一致」 only when two independent guide sites agree on its key fact (location, price, unlock); otherwise 「待確認」, with the conflict written out. Every item links its sources. Nothing is filled from memory; unknown fields stay empty.
- Names in Chinese with the English original beside them. No official in-game Traditional Chinese place names could be found, so region names are Taiwanese-media renderings (雷歐奈達州, 罪惡市 …), labelled as unofficial.
- Locations as region + county > place in English, plus links to external interactive maps (op.gg zh-tw, GTABase). The game's map is not copied.
- Collectibles are one row per type with a count (− / + counter), not one row per item (about 3,000).
- Each item carries its unlock chapter when a source states it; 「我目前在」 marks later-chapter items without hiding them.
- MeowDB is not used as a source (its terms require permission and a credit link).
- Updated only when the owner asks (「更新 GTA 攻略」): re-check the sources and add what they have added since.

**State.** Ticks, collectible counts and personal notes per item live on the device (localStorage), with export / import like `yotei.html`.

**Constraints.** Public repo: no copied game art, logos or map images. A practical list page at `yotei.html`'s level, phone first, system fonts, no external requests apart from the outbound links.

## Taiwan 100 Peaks checklist · 台灣百岳攀登清單 (`baiyue.html`)

**Users.** The owner, a hiker starting the 百岳 from zero (2026-12-07), mostly on a phone. Linked from the hub's 運動 lot.

**Purpose (owner's decisions, 2026-12-07).** Tick off the 100 peaks and see progress, overall and per classification. Each peak keeps a summit date (defaults to today, editable) and one line of notes. A route segment (e.g. 南一段) can be ticked in one go with one date, ticking only the peaks not yet done, with undo. Filters help pick what is next, but the page does not plan trips.

**Content rules.**
- The list is the 百岳俱樂部's 100 peaks. Heights are the latest survey (國土測繪中心 2017–2022, via zh.wikipedia 「台灣百岳」); the 1956 height is shown in the detail. Rank follows that table (上河文化 2021). There is no official numbering, so the peak name is the id; **never rename an id** (progress is keyed by it).
- Classifications: 山脈 + 山塊; 名峰 (五嶽、三尖、一奇、十峻、十崇、八秀 — mainstream membership counts towards progress, older variants such as the 大霸尖山 五嶽 and the 詩崙山 武陵四秀 are written in a note); 國家公園; 國家公園步道分級 0–6; 路線段, where a peak may belong to several segments.
- Two-source rule: a route-segment membership or a coordinate counts as confirmed only when two independent sources agree; otherwise it is marked 待確認 with its one source. The per-peak grade comes from zh.wikipedia only and is labelled so. Nothing is filled from memory.
- Each peak links to 健行筆記 (search), Wikipedia, 台灣登山申請一站式服務網 (home page only) and Google Maps (its coordinates).
- Obscure groupings (九嶂、九峨、十潤 …) are left out: single source, and mostly mixed with non-百岳 peaks.

**State.** Ticks, dates and notes live on the device (localStorage), with export / import like `yotei.html`. Unticking asks first, because the date goes with it.

**Map.** An inline SVG sketch of Taiwan with one dot per peak (done ones lit), plus an opt-in OpenTopoMap terrain map (Leaflet) that loads only when asked.

**Constraints.** Offline use is not required (owner, 2026-12-07): Google Fonts and CDN scripts are allowed. Public repo: no copied map images or guide text.

**Brand commitment (2026-12-07).** The owner chose a clean sports app — the craft level of Strava or Peakery without their branding: white surfaces, a large progress ring, badges for the 名峰 groups (lit only when complete, otherwise n/total), bars for the other classifications. No metaphor costume. The first screen is the progress overview; the list follows below it.

## Dog-sitting handbook · 欸哩照顧手冊 (`eri.html`)

**Users.** The owner's parents (Traditional Chinese, Taiwan, elderly), who keep the owner's dog Eri (欸哩, long-haired Chihuahua, male, 1.5 years, 3.3 kg, not neutered) while the owner is in Japan 2026-11-07 to 11-14. They open the page from a link in LINE, on their phones, at home, morning and evening while caring for him. Not linked from the hub.

**Purpose.** Hand over how Eri is raised and what his habits are. The owner's real worry (2026-10-27): on weekend visits the father dotes on Eri — long walks of about 2 km and mountain hikes, frequent snacks, snacks mixed into the kibble — so the page leads with four requests, kindly worded: walks of 10–20 minutes only (no hiking, no 2 km), at most 3 small snacks a day and never mixed into the food, no human food at all (nothing passed from the table), ignore the paw-begging. Opening the page answers "what matters most" first (the four requests), then the daily routine (walks and meals, the evening portion written out for both cases), feeding rules, walks, habits and what to do when he is unwell. Notes and reminders only: no checklist to tick (owner, 2026-10-27). Success: either parent knows the routine and the three requests in a few seconds and never has to call to ask how much to feed.

**Content that must survive any redesign (owner's facts, 2026-10-27).**
- Looks (owner's photo, 2026-10-27; the photo itself is not published): chocolate tricolour long coat — dark chocolate head and ears with long ear fringes, a white blaze down the forehead, white muzzle and chest ruff, tan eyebrow spots and cheeks, pinkish-brown nose, big round dark eyes — and a yellow harness. The page's drawn avatar follows this.
- Food: Hill's, 25–30 g (0.8–0.9 scoop) a meal, two meals. If he did not eat the morning meal (e.g. he was out), the evening gets only that leftover portion, no can, and no snacks that day; if he ate, the evening may add 1/3 to half a can. Occasionally a bottle cap of milk in the food. Snacks: at most 3 small pieces a day (owner, 2026-10-27), never on demand; a toilet reward comes out of those 3. No special allergies.
- Walks 10–20 minutes morning and evening; he recently toilets at home before bed, and 22–23 h he can go out once more. Hold the leash tight. Wipe his paws and his pee / poop area after every walk. Restless and agitated = he wants to go out to toilet.
- At the parents' home: the owner brings pee pads and a dog toilet; avoid letting him jump on and off the sofa or bed (a stool beside the sofa as a step); no bath during the 8 days; no clothes for walks; he sleeps wherever he likes.
- Commands 坐下, 趴下, 握手, give me five, 等等 (before eating). Not afraid of anything. He begs with his paws (拜拜): ignore it. Dig out anything he picks up and eats. Stop him barking at people outside the door.
- Japan is one hour ahead; contact the owner on LINE first.
- Records (owner, 2026-10-27): microchip 900073001044172; 2026-10-01 10-in-1 and rabies vaccines; 2026-10-19 an injection for conjunctivitis, now healed. No vet or emergency-vet contacts on the page.
- General (not Eri-specific) go-to-the-vet signs and the common toxic foods may be listed as general guidance; nothing else about Eri may be invented.

**Constraints.** Static single HTML file on public GitHub Pages: no home address, no private phone numbers. Large type and high contrast for elderly readers; phone first.

**Brand commitment (2026-10-27).** The owner chose the category standard: a clean care checklist in the native-app manner, at the craft level of Apple Reminders and Apple Health (their finish, not their branding). No metaphor costume; nothing childish or sticker-like, nothing cold or settings-like, nothing busy, nothing small or faint.

---

# Trip itinerary (`trip.html`)

## Platform

web

## Users

Two travellers, the owner and one travel companion, each opening the page on their own phone (Traditional Chinese, Taiwan). The same two people use it in two equally important moments:

- **Before the trip, at home:** reading the plan, comparing optional stops, ticking off the pre-trip checklist, recording bookings as they land.
- **During the trip, on the road in Japan:** a quick glance at today — where we go, what is booked and at what time, which restaurant, one tap to Google Maps — often from a passenger seat, a train platform or a shop, frequently with poor or no mobile data.

## Product Purpose

A single personal itinerary for an 8-day, 7-night trip, 2026-11-07 (Sat) to 11-14 (Sat): three self-drive days (Hakone → Kawaguchiko → Enoshima/Kamakura → Yokohama) followed by four days based in Tokyo. It holds the day-by-day plan, every confirmed booking, lodging, food candidates, transport details and a pre-trip checklist in one place.

Success: either traveller can answer "what are we doing today, and what can't we miss?" in a few seconds on a phone, offline, and the plan reads as a relaxed trip rather than a schedule to keep up with.

## Positioning

Not a travel app or a template. It is this one trip, written by the people taking it: real booking numbers, real deadlines, and opinions about which stops are optional. Its job is to separate the few hard commitments (flights, car return, reservations) from the large pool of nice-to-have options, and to know what day it is.

## Operating Context

- Phones first (≈390 px wide); desktop is occasional.
- Poor or absent connectivity is the normal case on the road; the page must render fully styled with no network.
- Navigation happens through Google Maps links; Suica/trains in Tokyo; a rental car (Toyota GR Yaris) on days 2–4.
- A companion live-camera/weather page, `livecam.html`, is linked from the itinerary and mirrors its eight days.

## Capabilities and Constraints

Must be preserved in any redesign:

- All content: flights (CX450 / CX451), eight day plans, lodging for every night, food candidates by area, transport (rental car booking, N'EX, drive routes, Tokyo rail routes from the hotel), pre-trip checklist, rain/alternate plans, shopping and ACG lists.
- Confirmed bookings and their hard facts: Toyota Rent-a-Car 関内店 (reservation 98119828100, pick-up 11/08 10:30, return **11/10 20:00**, shop closes at 20:00); Hotel BUSTEL (D1), Super Hotel 富士河口湖 (D2), Enoshima Hotel (D3), APA Yokohama Bay Tower (D4), Minn 日本橋水天宮前 (D5–D7); 焼肉 あぶる。池袋店 11/11 **19:30**, 2 people, Tabelog GYSPCX8TK7 (10 minutes late without calling counts as a no-show).
- Open deadlines still to act on: Nissan HQ Gallery FAIRLADY Z test drive booking opens **10/28** (and whether a Taiwan licence + Japanese translation is accepted must be confirmed first).
- Pre-trip checklist state persists per device (localStorage `trip-checklist-v1`, keyed by stable item ids).
- Knows the date: countdown before departure; during the trip, opens on today's day and marks it.
- Deep links to a day or section; Google Maps link per place; printable.
- Static single HTML file on GitHub Pages, no build step, no runtime CSS framework (offline).
- The earlier versions stay reachable from the current page: `trip-v2.html` (the 旅のしおり booklet) and `trip-v1.html` (the first tabbed page).
- Optional material (timelines, alternates, shopping lists, sightseeing notes) stays available but out of the way.

User-stated preferences that bind:

- A visible hour-by-hour timeline on the plan "feels like pressure" — time estimates may exist only on request.
- Nothing may waste horizontal space on a phone (a decorative left rail was explicitly rejected).
- The page name "Autumn Road Trip / 關東秋季紅葉巡航" is open to change in the redesign.

## Evidence on Hand

Real content only: the bookings, addresses, phone numbers and links already in `trip.html`. There are no trip photos, logos or illustrations; none may be presented as the travellers' own. The companion is referred to only as "同行的人"; their name is not recorded. Eri is the travellers' chihuahua (pet-shop picks mention her).

## Product Principles

1. **Hard commitments first, options second.** A booking time or a deadline must never be as easy to overlook as a suggestion.
2. **Today, at a glance.** The page should answer "what now?" before it answers "what else?".
3. **Relaxed, not scheduled.** Frame days as a plan with slack, not a minute-by-minute programme.
4. **Works in the field.** Offline, one-handed, sunlight, patchy data.
5. **Everything is kept, not everything is shown.** Optional detail is one tap away, never deleted.

## Accessibility & Inclusion

Readable outdoors on a phone: body text meets WCAG AA contrast; tap targets comfortable for one-handed use; respects reduced-motion.
