## 9. Polar Terror hunt

- The Polar Terror hunt is an addition and a separate game mode. It does not use the Intel screen.
- The player starts it with the mode **`polar-terror-hunt`** as command-line argument.
- The hunt holds **rallies** against Polar Terror beasts found with the world search. Each rally is
  sent with **exactly one troop** (of any kind) and the preset heroes.
- Background (stakeholder): the alliance members who join the rally kill the beast, and the leader's
  single troop dies. Without a surviving troop there is no march back, so the leader's march queue is
  free again right after the attack.
- The mode fills the march queues with rallies, one rally after the other, and ends when the stamina is
  red (9.5).

**Reference images** are in `ref/pb-hunt/`, taken at 720×1280 (§1). All coordinates are approximate.

### 9.1 Screens

| Screen | Distinguishing feature | Reference image |
|---|---|---|
| World map (`WORLD`) | Normal world map, bottom right the button reads **"City"**. Left the round **search button** (magnifier, white on dark blue) at ≈ 45,875, below it the globe button. Top left the panel **"Marching n/6"**, below it one row per march ("Gathering", "Rallying", "Returning", …). The panel moves vertically (header at y ≈ 238 here, y ≈ 214 in `ref/hunt-2-world-queues-busy.png`). **Stamina** top left under the avatar (barrel symbol, green bar, e.g. "91", ≈ x 30–90, y 98–118) | [pbh-search-icon.png](../../ref/pb-hunt/pbh-search-icon.png) |
| Search panel | Panel over the lower part of the map: category tiles in a row (**Beasts, Polar Terror, Great Smelter, Meat, Wo…**, the row continues to the right). The selected tile is framed by four white corner marks (Polar Terror ≈ 245,920). Below: the level label **"Lv.n"** above the slider handle, a minus button (≈ 69,1053), slider, plus button (≈ 487,1053) and the value field (≈ 608,1053). Blue button **"Search"** bottom centre (≈ 360,1215). Bottom right a flag symbol with a timer (≈ 650,1190; presumably the auto-join of rallies, not used). The panel opens with the **level of the last search** (here 6) | [pbh-search-select-polarterror.png](../../ref/pb-hunt/pbh-search-select-polarterror.png) |
| Search panel, level 8 | "Lv.8", value field "8", slider at the right end, the **plus button is grey**: 8 is the highest level | [pbh-search-level-8.png](../../ref/pb-hunt/pbh-search-level-8.png) |
| Target popup | The map is centred on the found beast; the search panel stays open below. Popup above the beast: picture with coordinates ("X:456 Y:494") and lifetime ("06:13:47"), title **"Lv. 8 Abyssal Shelldragon"** (≈ 360,260), "Possible Drops", "Recommended Power 1,356,300,000", orange button **"Rally"** with stamina symbol and **25** (≈ 360,491). The cost stays white even when the stamina does not suffice | [pbh-search-rally-dialog.png](../../ref/pb-hunt/pbh-search-rally-dialog.png), [pbh-stamina-red-rally.png](../../ref/pb-hunt/pbh-stamina-red-rally.png) |
| Rally time dialog | Dialog **"Hold a rally"** (close X ≈ 665,429), "Set Rally Time" with four check boxes: **3 min** (≈ 130,612, preselected with a green check mark), 5 min (≈ 395,612), 10 min (≈ 130,691), 15 min (≈ 395,691). Blue button **"Hold a rally"** (≈ 360,810). Background blurred | [pbh-search-rally-time.png](../../ref/pb-hunt/pbh-search-rally-time.png) |
| Rally squad | Title **"Target: Abyssal Shelldragon"** top left with back arrow (≈ 41,38). Preset tabs (ILA, Ral, Bt1 …), troop counter "172,470/172,470" (≈ 155,195), power, three hero cards, one row per troop type with minus button, slider, value field and plus button (Helios Infantry, Apex Infantry, Apex Lancer, further rows below). At the bottom the toggle **"Withdraw All"** (≈ 69,1200), Equalize, Balance, march time and blue button **"Deploy 25"** (≈ 548,1217). Opens with the troops of the preset filled | [pbh-search-rally-squad.png](../../ref/pb-hunt/pbh-search-rally-squad.png) |
| Rally squad, no troops | After "Withdraw All": counter **"0/172,470"**, power 0, all value fields "0", march time 00:00:00, the deploy button is **grey**, orange "!" on the preset tabs ILA, Ral, Bt1. The heroes stay. The toggle now reads **"Quick Select"** | [pbh-search-rally-squad-none.png](../../ref/pb-hunt/pbh-search-rally-squad-none.png) |
| Rally squad, one troop | After one tap on the plus of the first row (Helios Infantry, ≈ 658,717): value field **"1"** (≈ 475,659), counter "1/172,470", power 7,382, march time 00:00:23, the deploy button is blue again, the toggle reads "Withdraw All" again | [pbh-search-rally-squad-one.png](../../ref/pb-hunt/pbh-search-rally-squad-one.png) |
| Rally squad, stamina red | The stamina cost on the deploy button is **red "25"** (digits ≈ x 545–585, y 1218–1248) instead of white. Measured in that region: 547 red pixels and no white ones, against 454 white and no red ones with enough stamina | [pbh-stamina-red-deploy.png](../../ref/pb-hunt/pbh-stamina-red-deploy.png) |
| World map after the rally | Back on the world map: a new row **"Rallying 00:02:53"** with an eye button in the march panel, the march counter one higher, label **"Rally Team: 1"** above the beast. A chat bubble "I have called for a rally against …" shows only for a few seconds (gone 7 s after the deploy). The red skull button on the right (≈ 663,540) counts the rallies of the whole alliance, not those of the mode | [pbh-hunting-rally-message.png](../../ref/pb-hunt/pbh-hunting-rally-message.png) |
| March queues filling | "Marching 3/6" and "Marching 5/6". At 5/6 two of the rows were not started by the mode ("X:412, Y:525" with a beast symbol, and "Rallying" with a blue symbol – joined alliance rallies) | [pbh-hunting-three-of-six.png](../../ref/pb-hunt/pbh-hunting-three-of-six.png), [pbh-hunting-five-of-six.png](../../ref/pb-hunt/pbh-hunting-five-of-six.png) |
| March queues full | "Marching **6/6**" | `ref/hunt-2-world-queues-busy.png` |
| World map after "back" | The back arrow on the rally squad leads straight back to the world map; the search panel is closed | [pbh-stamina-red-back.png](../../ref/pb-hunt/pbh-stamina-red-back.png) |

### 9.2 Flow

```
start:
  enter the world map (WORLD)

loop:
  if the march queue is full ("Marching 6/6"): wait until one queue is free (9.4)
  tap the search button (magnifier, left)                      → search panel
  tap the tile "Polar Terror" (selected: framed by four corner marks)
  set the search level to 8: tap plus until it is grey         → "Lv.8", value field "8"
  tap "Search" (bottom centre)                                 → target popup
  tap "Rally 25" in the popup                                  → rally time dialog
  select "3 min" (preselected with a green check mark)
  tap "Hold a rally"                                           → rally squad
  if the stamina cost on the deploy button is red: tap the back arrow → WORLD, end the mode (9.5)
  empty the troops: the left button is a toggle between "Quick Select" and "Withdraw All";
        tap it until it reads "Withdraw All", then tap it once more → troops "0", deploy button grey
  tap the plus of one troop row once (e.g. the first)          → troops "1"
  tap "Deploy 25"                                              → WORLD, "Rallying" row, counter +1
  repeat until the march queue is full
```

- The step "tap Rally 25 in the popup" is not in the first note of the stakeholder; the image
  `pbh-search-rally-dialog.png` shows it between "Search" and the rally time dialog. Approved by the
  stakeholder.
- The search level is always **8** (decision of the stakeholder). 8 is the highest level; the panel
  opens with the level of the last search.
- "Quick Select" fills the troops, "Withdraw All" empties them; the label shows what the next tap does.
- The rally carries exactly one troop; the kind of troop does not matter (decision of the stakeholder).
  If a row has no troops, its plus adds none; another row will do.
- The outcome of a rally needs no reaction (decision of the stakeholder).
- The march queue counts **only by the header "Marching n/6"** (decision of the stakeholder), whatever
  the rows below show and whoever started them.

### 9.3 Measured values

Series on 2026-12-02 (UTC from the game header), 720×1280:

| Time (UTC) | Image | Marching | Stamina | Remark |
|---|---|---|---|---|
| 22:48:59 | `pbh-search-icon` | 1/6 | 91 | |
| 22:49:55 | `pbh-search-select-polarterror` | 1/6 | 92 | panel opens with Lv.6 |
| 22:50:32 | `pbh-search-level-8` | 1/6 | 92 | |
| 22:51:17 | `pbh-search-rally-dialog` | – | 92 | Lv. 8 Abyssal Shelldragon |
| 22:54:11 | `pbh-hunting-rally-message` | 2/6 | 67 | first rally ≈ 22:54:04 |
| 22:54:58 | `pbh-hunting-three-of-six` | 3/6 | 43 | |
| 22:55:42 | `pbh-hunting-five-of-six` | 5/6 | 18 | third rally; two joined marches |
| 22:57:55 | `pbh-stamina-red-rally` | – | 18 | "Rally 25" white |
| – | `pbh-stamina-red-deploy` | – | 18 | "Deploy 25" red |
| 23:00:01 | `pbh-stamina-red-back` | 1/6 | 19 | all rallies over |

A first series (2026-12-02, 20:59–21:01, taken at 1080×1920, images replaced) showed the same:
195 → 170 → 145 → 120 → 95 → 70 over five rallies up to "Marching 6/6", Lv. 4 Saber-tooth Tigers and
Lv. 8 Abyssal Shelldragons.

- One rally costs **25 stamina**; the cost is shown on "Rally" and "Deploy".
- One rally takes about 15 to 45 s from the search button to the deploy (operated by hand).
- A new rally counts down from 3 minutes. Three rallies started between 22:54:04 and about 22:55:30 were
  all over at 23:00:01: a rally holds its queue for **at most about 5 minutes**.
- The march queues are shared with marches that the mode did not start (gathering, joined rallies).
- Stamina regenerates slowly (18 → 19 between 22:57:55 and 23:00:01).
- Every search finds another beast (different coordinates).

### 9.4 Problem: the march queue is full

- Wait until one queue is free ("Marching 5/6" or lower): check the header **every 30 seconds**
  (decision of the stakeholder).
- Then carry on with the Polar Terror hunt (9.2).
- If no queue gets free within 15 minutes (configurable), the hunt ends regularly (proposed by
  Claude after the rule of the Intel run, §5; approved by the stakeholder).

### 9.5 Problem: not enough stamina

**Decision:** the mode **ends when the stamina is red**: the stamina cost on the deploy button of the
rally squad is red. The mode then leaves the rally squad with the back arrow, without deploying. The
target popup does not show it (its cost stays white).

Refilling the stamina is **not part of this version**: the stakeholder first collects screenshots and
the exact flow for it. The notes below are kept for that later version.

- The deploy button shows a red number (first note: "−25"; measured: a red "25").
- Tap the deploy button anyway.
- A dialog appears with different stamina options.
- Use a stamina delivery from the cook ("A Warm Welcome").
- Buy stamina from the store ("use and 19").
- When the stamina is restored, carry on with the Polar Terror hunt (9.2).

There are no reference images for the refill yet (stamina dialog, cook delivery, store). Buying in the
store contradicts §6 ("never confirm shop, purchase, offer or diamond dialogs"); the later version needs
an explicit exception to it, with the meaning of "use and 19" and a limit.

### 9.6 Still open

1. **Reference image "Marching 6/6"** from a Polar Terror run: `ref/hunt-2-world-queues-busy.png`
   stands in for it; take `pbh-hunting-six-of-six` when the stamina allows five rallies (≥ 125).

### 9.7 Problem: The Beartrap event is running

if the beartrap icon is present, no hunt for polar terror is allowed.
Pause the hunt for the duration of the Beartrap event, that is written under the beartrap icon.
continue with the hunt after the Beartrap event is over.

Beartrap icon in the city screen is in [ref-btrap-icon-city.png](../../ref/pb-hunt/beartrap/ref-btrap-icon-city.png)

Beartrap icon in the world screen is in [ref-btrap-icon-world.png](../../ref/pb-hunt/beartrap/ref-btrap-icon-world.png)

The icon is a white bear face with a fierce open mouth. It sits left to the letter envelope on the lower right corner of the screen.

**Screens** (series of 2026-12-04, 20:04:52–20:09:40 UTC, 720×1280, during "Hunting Trap 2"; added by
Claude from the series):

| Screen | Distinguishing feature | Reference image |
|---|---|---|
| World map, Bear Trap running | Round icon with a blue ring and the white bear face, centre ≈ 558,1044, radius ≈ 34, left of the mail envelope (≈ 663,1048) and right of the coordinates bar. Below it, over the ring, the white label **"25min"** (≈ x 539–581, y 1075–1087) | [ref-btrap-icon-world.png](../../ref/pb-hunt/beartrap/ref-btrap-icon-world.png), [ref-btrap-world-23min.png](../../ref/pb-hunt/beartrap/ref-btrap-world-23min.png), [ref-btrap-world-22min.png](../../ref/pb-hunt/beartrap/ref-btrap-world-22min.png), [ref-btrap-world-21min.png](../../ref/pb-hunt/beartrap/ref-btrap-world-21min.png), [ref-btrap-world-20min.png](../../ref/pb-hunt/beartrap/ref-btrap-world-20min.png) |
| City, Bear Trap running | The same icon at the same place, label "24min" | [ref-btrap-icon-city.png](../../ref/pb-hunt/beartrap/ref-btrap-icon-city.png) |
| World map, trap popup open | The popup of the trap ("Lv. 1 Raging Bear", "Damage Ranking", "Rally") covers the left half of the icon: the icon does not count as shown | [ref-btrap-world-popup.png](../../ref/pb-hunt/beartrap/ref-btrap-world-popup.png) |

The trap itself stands on the world map with the label **"Ends in: 00:20:21"** (at 20:09:39). The
other screens of the series (the "War" list of the alliance rallies against the "Lv. 1 Raging Bear"
with "Auto-Join", the "Deploy" screen of a joined rally, the "Icefire Warhymn League") do not show the
icon.

**Measured values:**

- The label shows the **whole minutes left**, rounded down: "25min" at 20:04:52, "24min" from
  20:05:04, "23min" from 20:06:09, "22min" from 20:07:02, "21min" from 20:08:06, "20min" from
  20:09:04. At 20:09:39 the trap shows "Ends in: 00:20:21" and the icon "20min": the event ends
  at 20:30:00 UTC, and every change of the label matches the minutes left, rounded down.
- The icon stands at the same place on the world map and in the city, in all 56 frames that show it.
- The hunt has to wait at least the minutes shown plus one, so that the label never ends the pause
  before the event.

**Decisions (stakeholder, 2026-12-04):**

1. The icon shows **only from the start of the trap** on. Before the start a popup appears on the
   top-level screen; there are no screenshots of it yet, and several announcements look alike, so
   they are collected first. For now the Bear Trap counts as running as soon as the icon appears.
2. The trap runs **at most 30 minutes**. If its minutes cannot be read, the run does not end: the hunt
   stays paused, looks at the icon again **every 30 seconds** and continues when the icon is gone.
   The label has not been seen below 20 min yet; its digits 6–9 are still missing.
3. Rallies that are already running when the trap starts are not acceptable, but other players
   cancel them, and cancelling a rally also sends the joined players back. For now they keep running;
   handling them is a later, automatic step.
4. The pause of the minutes shown **plus one minute** is approved (proposed by Claude). Unreadable
   minutes are retried as in 2., instead of ending the run.

### 9.8 Remembered Bear Trap times

(Written by Claude from the stakeholder's message of 2026-12-04, with the decisions on Claude's
questions.)

- There can be **two Bear Trap times** over the course of a day. The times can be set in the
  configuration, so that the hunt stops **before** a trap starts and its rallies do not run into it.
- The hunt notices a moved trap and remembers its time: the first time it is caught by the icon
  (§9.7), from then on it knows the time. What the hunt learns is kept in the state file, beside the
  boss lock; the hunt never writes the configuration (proposed by Claude, accepted). The hunt uses
  the configured and the learned times together; configured times stay until the operator removes
  them (proposed by Claude with the decision below).
- **Stop zone:** from **5 minutes before the start** of a trap on, no rally is started, because a
  rally holds its queue for up to 5 minutes (§9.3).
- **Learning the start** when the hunt meets a running trap: the trap runs 30 minutes, so with
  `remaining` minutes shown under the icon it started at `now − 30 min + remaining`. The stop zone
  begins 5 minutes earlier, at `now − 35 min + remaining` (the stakeholder's formula; it already
  contains the 5 minutes). The end of the trap is `now + remaining + 1 min` (§9.7).
- If the minutes cannot be read, the stakeholder's fallback is: stop zone from `now − 35 min`, end at
  `now + 35 min`. Such a sighting does **not change** the remembered time, it only pauses the hunt
  (§9.7, 2.) (proposed by Claude, accepted).
- **A new trap is added** (decision of the stakeholder, replaces "the nearer one is replaced"): a
  sighting at a time the hunt does not know yet is simply added to the state. This happens only
  rarely, so the state may hold three or more traps. A sighting within 30 minutes of a known time is
  the same trap (proposed by Claude).
- **No trap at the remembered time:** the hunt gives the trap a **grace period of 10 minutes** to start
  and then continues the Polar Terror hunt. This also covers a day without a trap.
- **Miss counter** (decision of the stakeholder): the state counts for every learned trap how often in
  a row its window passed without the trap. A trap whose window has not been hit **three consecutive
  times** is removed from the state; a hit sets the counter back to 0. Only windows the hunt was
  running in count.