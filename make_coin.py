#!/usr/bin/env python3
"""Turn a Bitcoin Cash Node source tree into a new coin's main network.
Usage: make_coin.py <bchn-source-dir> <coin.conf>
coin.conf holds KEY=VALUE lines (see sample). Only the main network changes;
testnet/regtest stay as they are."""
import re, sys, pathlib

src = pathlib.Path(sys.argv[1])
cfg = {}
for line in pathlib.Path(sys.argv[2]).read_text().splitlines():
    line = line.strip()
    if line and not line.startswith('#'):
        k, v = line.split('=', 1)
        cfg[k.strip()] = v.strip()
c = lambda k: cfg[k]
magic = bytes.fromhex(c('NET_MAGIC'))
assert len(magic) == 4 and all(b >= 0x80 for b in magic), 'NET_MAGIC: 4 bytes, each 80-ff'
reward, halving = int(c('REWARD')), int(c('HALVING_BLOCKS'))
supply = 2 * reward * halving
magic_lines = '\n'.join(
    f'        diskMagic[{i}] = 0x{b:02x};\n        netMagic[{i}] = 0x{b:02x};' for i, b in enumerate(magic))

new_class = f'''class CMainParams : public CChainParams {{
public:
    CMainParams() {{
        strNetworkID = CBaseChainParams::MAIN;
        // {c('NAME')} ({c('TICKER')}) - new chain, all Bitcoin Cash rules on from the start
        consensus.nSubsidyHalvingInterval = {halving};
        consensus.BIP16Height = 1;
        consensus.BIP34Height = 17;  // ckpool writes heights 1-16 in a form this check rejects
        consensus.BIP34Hash = BlockHash();
        consensus.BIP65Height = 1;
        consensus.BIP66Height = 1;
        consensus.CSVHeight = 1;
        consensus.powLimit = uint256S(
            "00000000ffffffffffffffffffffffffffffffffffffffffffffffffffffffff");
        consensus.nPowTargetTimespan = 14 * 24 * 60 * 60;
        consensus.nPowTargetSpacing = {int(c('BLOCK_SECONDS'))};
        consensus.fPowAllowMinDifficultyBlocks = false;
        consensus.fPowNoRetargeting = false;
        consensus.nASERTHalfLife = {int(c('HALF_LIFE_SECONDS'))};
        consensus.nMinimumChainWork = uint256S("0x00");
        consensus.defaultAssumeValid = BlockHash();
        consensus.uahfHeight = 0;
        consensus.daaHeight = 1;  // block 1 uses the old rule (difficulty 1); ASERT from block 2
        consensus.magneticAnomalyHeight = 0;
        consensus.gravitonHeight = 0;
        consensus.phononHeight = 0;
        consensus.axionActivationTime = 0;
        consensus.upgrade9Height = 0;
        consensus.upgrade10Height = 0;
        consensus.upgrade11Height = 0;
        consensus.upgrade12Height = 0;
        consensus.upgrade2027ActivationTime = 1810382400;
        consensus.nDefaultConsensusBlockSize = DEFAULT_CONSENSUS_BLOCK_SIZE;
        consensus.nDefaultGeneratedBlockSizePercent = 50.0;
        // ASERT anchored on block 1: starting difficulty and the genesis time
        consensus.asertAnchorParams = Consensus::Params::ASERTAnchor{{
            1, {c('START_NBITS')}, {int(c('GENESIS_TIME'))}}};
        consensus.ablaConfig = abla::Config::MakeDefault(consensus.nDefaultConsensusBlockSize, /* fixedSize = */ false);

{magic_lines}
        nDefaultPort = {int(c('P2P_PORT'))};
        nPruneAfterHeight = 100000;
        m_assumed_blockchain_size = 1;
        m_assumed_chain_state_size = 1;

        genesis = CreateGenesisBlock("{c('HEADLINE')}",
            CScript() << ParseHex("04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f") << OP_CHECKSIG,
            {int(c('GENESIS_TIME'))}, {int(c('GENESIS_NONCE'))}, 0x1d00ffff, 1, {reward} * COIN);
        consensus.hashGenesisBlock = genesis.GetHash();
        assert(consensus.hashGenesisBlock == uint256S("{c('GENESIS_HASH')}"));
        assert(genesis.hashMerkleRoot == uint256S("{c('MERKLE_ROOT')}"));

        vSeeds.clear();
        vFixedSeeds.clear();
        base58Prefixes[PUBKEY_ADDRESS] = std::vector<uint8_t>(1, {int(c('ADDRESS_BYTE'))});
        base58Prefixes[SCRIPT_ADDRESS] = std::vector<uint8_t>(1, {int(c('SCRIPT_BYTE'))});
        base58Prefixes[SECRET_KEY] = std::vector<uint8_t>(1, {int(c('SECRET_BYTE'))});
        base58Prefixes[EXT_PUBLIC_KEY] = {{0x04, 0x88, 0xB2, 0x1E}};
        base58Prefixes[EXT_SECRET_KEY] = {{0x04, 0x88, 0xAD, 0xE4}};
        cashaddrPrefix = "{c('CASHADDR_PREFIX')}";

        fDefaultConsistencyChecks = false;
        fRequireStandard = true;
        m_is_test_chain = false;
        checkpointData = {{ /* .mapCheckpoints = */ {{
            {{0, BlockHash::fromHex("{c('GENESIS_HASH')}")}},
        }}}};
        chainTxData = ChainTxData{{0, 0, 0}};
    }}
}};

'''
p = src / 'src/chainparams.cpp'
s = p.read_text()
start, end = s.index('class CMainParams'), s.index('/**\n * Testnet (v3)')
s = s[:start] + new_class + s[end:]
p.write_text(s)

p = src / 'src/chainparamsbase.cpp'
s = p.read_text()
old = 'CBaseChainParams>("", 8332, 8334)'
assert old in s
p.write_text(s.replace(old, f'CBaseChainParams>("", {int(c("RPC_PORT"))}, {int(c("RPC_PORT")) + 2})'))

# The genesis block is set at launch time, which can be days ahead. Skip the "block from the
# future" start-up check for the genesis block only, so nodes can restart before launch.
p = src / 'src/init.cpp'
s = p.read_text()
old = '                    if (tip && tip->nTime >\n                                   GetAdjustedTime() + MAX_FUTURE_BLOCK_TIME) {'
assert s.count(old) == 1, 'future-block check not found'
p.write_text(s.replace(old, '                    if (tip && tip->nHeight > 0 && tip->nTime >\n                                   GetAdjustedTime() + MAX_FUTURE_BLOCK_TIME) {'))

p = src / 'src/validation.cpp'
s = p.read_text()
old = '    Amount nSubsidy = 50 * COIN;'
assert old in s
p.write_text(s.replace(old, f'    Amount nSubsidy = {reward} * COIN;'))

if supply > 21_000_000:
    p = src / 'src/amount.h'
    s = p.read_text()
    old = 'MAX_MONEY = 21\'000\'000 * COIN;'
    assert old in s
    p.write_text(s.replace(old, f'MAX_MONEY = {supply} * COIN;'))
print(f'{c("NAME")}: done. Total supply about {supply:,} {c("TICKER")}.')
