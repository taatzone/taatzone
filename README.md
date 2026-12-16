# Hi, I'm taatzone 👋

I make plugins for [Omarchy](https://omarchy.org)'s bar: small, offline tools that do one thing well. All five are reviewed and listed in the [Omarchy plugin marketplace](https://omarchyplugins.com).

| Plugin | What it does |
|---|---|
| 📝 [Quick Notes](https://github.com/taatzone/omarchy-quicknotes) | Jot a note from the bar, press Enter, done |
| 🚀 [Boot Time](https://github.com/taatzone/omarchy-boottime) | Your boot time in the bar, and which services slow it down |
| 💳 [Subscriptions](https://github.com/taatzone/omarchy-subscriptions) | What you pay each month and year, with a heads-up before each charge |
| 🪴 [Plant Care](https://github.com/taatzone/omarchy-plantcare) | A watering schedule for your real plants |
| 👂 [Noise Meter](https://github.com/taatzone/omarchy-noisemeter) | How loud your room is, in decibels; never records |

### [Quick Notes](https://github.com/taatzone/omarchy-quicknotes)

Click the icon (or press a key), type, press Enter. Notes stay on your machine in a plain JSON file.

<img src="https://github.com/taatzone/omarchy-quicknotes/raw/main/demo.gif" alt="Quick Notes demo" width="380">

```bash
omarchy plugin add https://github.com/taatzone/omarchy-quicknotes --enable
```

### [Boot Time](https://github.com/taatzone/omarchy-boottime)

Boot duration in the bar. Click for every phase, how this boot compares with your usual one, a 10-boot chart, and the slowest services.

<img src="https://github.com/taatzone/omarchy-boottime/raw/main/demo.gif" alt="Boot Time demo" width="340">

```bash
omarchy plugin add https://github.com/taatzone/omarchy-boottime --enable
```

### [Subscriptions](https://github.com/taatzone/omarchy-subscriptions)

Monthly and yearly totals, every renewal date, and the next charge's name in the bar three days ahead. Fully offline.

<img src="https://github.com/taatzone/omarchy-subscriptions/raw/main/demo.gif" alt="Subscriptions demo" width="400">

```bash
omarchy plugin add https://github.com/taatzone/omarchy-subscriptions --enable
```

### [Plant Care](https://github.com/taatzone/omarchy-plantcare)

Each plant gets its own watering interval. The bar counts what needs water today; one click marks it watered.

<img src="https://github.com/taatzone/omarchy-plantcare/raw/main/demo.gif" alt="Plant Care demo" width="380">

```bash
omarchy plugin add https://github.com/taatzone/omarchy-plantcare --enable
```

### [Noise Meter](https://github.com/taatzone/omarchy-noisemeter)

Approximate dB from your microphone, with a one-minute chart. Off until you click it, never records, visible in the volume mixer while listening.

<img src="https://github.com/taatzone/omarchy-noisemeter/raw/main/demo.gif" alt="Noise Meter demo" width="400">

```bash
omarchy plugin add https://github.com/taatzone/omarchy-noisemeter --enable
```

Found a bug or have an idea? Open an issue on the plugin's repo. Stars help other Omarchy users find these plugins ⭐
