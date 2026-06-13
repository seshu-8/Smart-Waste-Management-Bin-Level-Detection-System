# ThingSpeak React: Email Alert Setup (Step-by-Step)

This walks you through configuring ThingSpeak's **React** app so that an email lands in your inbox automatically the moment your bin's `Alert Status` field (Field 4) becomes `1` (i.e., bin status = FULL).

---

## Prerequisites

- A ThingSpeak account with your `Smart Waste Bin Monitor` channel already created (Field 4 = Alert Status, 0/1).
- Your channel must have received **at least one data point** before React can be configured against it (React needs to read the field list from existing data).

---

## Step 1: Verify your email with ThingSpeak

1. Log into https://thingspeak.com
2. Click your username (top right) → **My Profile**.
3. Confirm the email address listed is correct and verified (check for a verification email if you just signed up — click the link inside it).
4. This is the address ThingSpeak's React app will send alerts to.

---

## Step 2: Send at least one test reading

Before setting up React, push one data point so the field exists:

```bash
python main.py --cycles 1 --thingspeak YOUR_WRITE_API_KEY
```

Or trigger one upload from the ESP32/Wokwi firmware. Check your ThingSpeak channel's **Private View** to confirm Field 4 shows a value (0 or 1).

---

## Step 3: Create a new React

1. Go to **Apps** (top menu) → **React**.
2. Click **New React**.
3. Fill in the form exactly as below:

| Field | Value |
|---|---|
| **React Name** | `Bin Full Alert` |
| **Condition Type** | `Numeric` |
| **Test Frequency** | `On Data Insertion` |
| **Condition** | Channel = your `Smart Waste Bin Monitor` channel → Field = **Field 4 (Alert Status)** → is `greater than or equal to` → `1` |
| **Action** | `Send Email` |
| **Subject** | `🚨 Smart Bin Alert: BIN-01 is FULL` |
| **Message** | See template below |
| **Options** | Check **"Run this React only once"** = **OFF** (leave unchecked) so it fires every time the bin becomes full again, not just the first time |
| **Re-arm condition (optional)** | If available, set "Run again when condition is" → `not met` first — this ensures you get a fresh alert each time the bin transitions from not-full → full, rather than spamming on every full reading |

### Email message template

```
Smart Waste Management Alert

Bin ID: BIN-01
Status: FULL
Fill Level: Check dashboard for exact %
Time: %%timestamp%%

Action required: Schedule collection for this bin.

View live dashboard: https://thingspeak.com/channels/<YOUR_CHANNEL_ID>
```

(Replace `<YOUR_CHANNEL_ID>` with your channel's numeric ID, visible in the channel URL.)

4. Click **Save React**.

---

## Step 4: Test it

1. Force a "FULL" reading so Field 4 = 1:

```bash
python main.py --cycles 1 --thingspeak YOUR_WRITE_API_KEY
```
   (Run it a few times — the simulation cycles through scenarios, so eventually one will be FULL. Or temporarily edit `SCENARIO_SEQUENCE` in `main.py` to `["full"]` for a guaranteed test.)

2. Within ~1 minute, check your inbox (and spam folder) for the alert email.
3. In ThingSpeak, go to your React → check the **"Last Run"** status. It should say **"Ran successfully"** with a green checkmark. If it shows an error, see Troubleshooting below.

---

## Step 5 (Optional): Avoid duplicate alert spam with hysteresis

If the bin stays FULL for many readings, React (without re-arm) will email you every single time. Two ways to handle this:

**A. Use ThingSpeak's built-in re-arm option** (if your account/plan shows it):
- Set the React to only re-trigger after the condition becomes false (fill % drops below threshold) and then true again — i.e., one email per "became full" event, not per reading.

**B. Software-side debounce (more reliable, works on free tier)**
Modify `python_simulation/alert_system.py` or the ESP32 firmware to only set Field 4 = 1 on the **first** reading that crosses into FULL, and reset it to 0 once the bin is emptied (status returns to EMPTY/HALF-FULL). This way Field 4 transitions 0→1 only once per fill cycle, and the React (even without re-arm) effectively fires once per "bin needs collection" event.

Example tweak to `main.py` simulation loop:
```python
was_full = False
...
if status == "FULL" and not was_full:
    alert_flag = True   # rising edge -> trigger email
    was_full = True
elif status == "FULL":
    alert_flag = False  # already alerted, don't re-trigger
else:
    was_full = False
    alert_flag = False
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| React shows "Condition not met" forever | Confirm Field 4 actually reaches `1` — check channel's data table, not just the chart |
| No email received, React shows "Ran successfully" | Check spam folder; confirm verified email in profile (Step 1) |
| React never runs at all | Make sure "Test Frequency" = `On Data Insertion`, and that you're actually sending new data points (not editing old ones) |
| Email arrives but with no field values filled in | ThingSpeak placeholders like `%%value%%` only populate for the *condition field* (Field 4 here); for Field 2 (fill %) include it in the message manually via a second React, or link to the dashboard instead |
| Getting emailed on every reading while bin is full | Implement the debounce logic in Step 5B |

---

## Alternative: Telegram/Slack instead of email

ThingSpeak React also supports **ThingHTTP** actions, which can POST to a Telegram bot or Slack incoming webhook URL instead of (or in addition to) email — useful if your collection team monitors a group chat rather than inboxes. Create a **ThingHTTP** first (Apps → ThingHTTP) pointing at your webhook URL with the alert message as the body, then select that ThingHTTP as the React's action instead of "Send Email".
