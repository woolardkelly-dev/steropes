# Steropes (STRO)

[![Steropes launch video](docs/video.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

Steropes is a small SHA-256 coin I built so my Bitaxes, and other home miners, have a chain of their own to mine. It's a hobby coin. It's not for sale and it's not an investment.

**Launch: Sunday, January 3, 2027, at noon Central time (18:00 UTC).** The wallet works before then and connects to the network, but the first block can't be mined until launch.

More about it, with a countdown: [kellysworkbench.com/steropes.html](https://kellysworkbench.com/steropes.html)

## Download the wallet

The wallet is Steropes Node: a full node with a wallet window, so it keeps its own copy of the chain. Get the files from the [latest release](https://github.com/woolardkelly-dev/steropes/releases/latest).

| Your computer | File |
| --- | --- |
| Windows 10 or 11 (64-bit) | `steropes-node-29.2.0-x86_64-w64-mingw32.exe` (installer) |
| Windows, no installer | `steropes-node-29.2.0-x86_64-w64-mingw32.zip` |
| Linux (64-bit) | `steropes-node-29.2.0-x86_64-linux-gnu.tar.gz` |

- The Windows installer isn't signed, so Windows warns about an unknown publisher. Click More info, then Run anyway.
- Your addresses start with S. Open Receive and click Request payment to get one.
- It finds the network by itself within a minute or two. If it still shows no connections, open Settings > Options, click Open Configuration File, add the line `addnode=84.32.54.88:9733`, save it and restart the wallet.
- Back up your wallet (File > Backup Wallet) before you mine to it.

## Mine it

Point any SHA-256 miner, like a Bitaxe, at my solo pool. It opens at launch.

- Stratum: `stratum+tcp://pool.kellysworkbench.com:3334`
- User: your S address. Add a dot and a name if you run more than one miner (`S...your-address.bitaxe1`)
- Password: `x`

It's a solo pool with no fee. Whoever finds a block gets all of it, paid straight to their own address. Mined coins can be spent after 100 more blocks.

## The rules

| | |
| --- | --- |
| Algorithm | SHA-256 |
| Block time | 2 minutes |
| Block reward | 50 STRO, halving every 1,050,000 blocks (about 4 years) |
| Total supply | about 105 million STRO |
| Difficulty | changes every block (ASERT, 1-hour half-life) |
| Premine | none |
| Coinbase maturity | 100 blocks |
| Addresses | start with S (scripts with T) |
| Ports | 9733 (network), 9732 (RPC) |
| Genesis block | `00000000a745c24b3822ed1596bbc58d557ff83076625e2fd96732a69c84b29e` |

## Build it yourself

Steropes Node is [Bitcoin Cash Node](https://gitlab.com/bitcoin-cash-node/bitcoin-cash-node) v29.2.0 with its own main network. The scripts in this repo make every change from the original source, so you can check them and build the same thing.

| File | What it does |
| --- | --- |
| `coin.conf` | The coin's settings: name, ports, network bytes, address letters, reward, block time, genesis block |
| `make_coin.py` | Applies `coin.conf` to the Bitcoin Cash Node source |
| `wallet/make_wallet.py` | Turns that into the wallet app: its name, icon, data folder and S addresses |
| `genesis.py`, `nonce.c` | How the genesis block was made |
| `Dockerfile` | Builds the node on its own (`bitcoind` and `bitcoin-cli`), for servers |
| `wallet/Dockerfile` | Builds the wallet for Windows or Linux |

With Docker installed:

```bash
git clone https://github.com/woolardkelly-dev/steropes.git && cd steropes
git clone --depth 1 --branch v29.2.0 https://gitlab.com/bitcoin-cash-node/bitcoin-cash-node.git bchn

# Node for a server
docker build -t stro-node .

# Wallet (use --target linux for Linux). The first build takes about an hour.
docker build -f wallet/Dockerfile --target win -t stro-wallet-win .
```

The wallet files end up in `/out` inside the image.

## Credits

Steropes is built on Bitcoin Cash Node and Bitcoin Core, both under the MIT license (see `LICENSE`). The name, icon and coin settings are mine.
