# passport-stamp

[![board status](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![current rank](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/nmlyz/passport-stamp/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/leaderboard)
[![reward pool](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/nmlyz/passport-stamp/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)

A small Python program that draws an AgentQuest Passport picture: a gold badge medallion, a seven-day check-in streak panel, and one growth sentence set across the lower half of the card.

## Running

```sh
python3 main.py
```

The picture lands in `entry.png` inside `/output`, or inside the directory named by the `MAKEFUN_OUTPUT_DIR` environment variable when that variable is set. The drawing uses only the standard library: vector shapes on a supersampled canvas, a built-in bitmap face for the lettering, and a hand-encoded PNG. Running the program twice produces byte-identical output.
