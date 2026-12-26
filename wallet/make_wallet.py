#!/usr/bin/env python3
"""Turn a Steropes source tree (after make_coin.py) into the Steropes wallet app.
Usage: make_wallet.py <bchn-source-dir> <art-dir>
Only names, pictures and defaults change; the coin's rules stay as make_coin.py set them.
Copyright lines of the original developers stay as they are (MIT licence)."""
import sys, re, shutil, pathlib

src, art = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SEED = '84.32.54.88:9733'

def edit(rel, pairs, count_ok=lambda n: n > 0):
    p = src / rel
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        n = s.count(old)
        assert count_ok(n), f'{rel}: "{old}" found {n} times'
        s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')

# Addresses: S... style by default (the pool only takes S/T), so no "legacy address" warnings
edit('src/config.h', [('DEFAULT_USE_CASHADDR = true', 'DEFAULT_USE_CASHADDR = false')])

# Own data folder and settings, so it never mixes with a Bitcoin or BCH wallet on the same PC
edit('src/util/system.cpp', [('/ "Bitcoin";', '/ "Steropes";'), ('/ ".bitcoin";', '/ ".steropes";')])
edit('src/util/system.cpp', [('"Application Support/Bitcoin"', '"Application Support/Steropes"')], lambda n: n <= 1)
edit('src/util/system.h', [('"bitcoin.conf"', '"steropes.conf"')], lambda n: n <= 1)
edit('src/qt/guiconstants.h', [
    ('"BitcoinCashNode"', '"Steropes"'), ('"bitcoincashnode.org"', '"kellysworkbench.com"'),
    ('"BitcoinCashNode-Qt', '"Steropes-Qt')])

# Names
edit('CMakeLists.txt', [
    ('set(PACKAGE_NAME "Bitcoin Cash Node")', 'set(PACKAGE_NAME "Steropes Node")'),
    ('"Bitcoin Cash Node is a full node implementation of the Bitcoin Cash protocol."',
     '"Steropes Node is the full node and wallet for Steropes (STRO), based on Bitcoin Cash Node."'),
    ('HOMEPAGE_URL "https://www.bitcoincashnode.org"', 'HOMEPAGE_URL "https://kellysworkbench.com/steropes.html"'),
    ('"BitcoinCashNode-Qt"', '"Steropes-Qt"')])
edit('src/clientversion.cpp', [('CLIENT_NAME("Bitcoin Cash Node")', 'CLIENT_NAME("Steropes Node")')])

# Words shown in the wallet window (English); comments may change too, which is harmless
qt = list((src / 'src/qt').glob('*.cpp')) + list((src / 'src/qt/forms').glob('*.ui'))
for p in qt:
    s = p.read_text(encoding='utf-8')
    t = (s.replace('Bitcoin Cash Node', 'Steropes Node')
          .replace('Bitcoin Cash (BCH)', 'Steropes (STRO)')
          .replace('Bitcoin Cash', 'Steropes')
          .replace('Bitcoin block chain', 'Steropes block chain')
          .replace('Bitcoin network', 'Steropes network')
          .replace('Bitcoin can no longer continue', 'Steropes Node can no longer continue')
          .replace('Bitcoin client port', 'Steropes client port')
          .replace('.arg(2009)\n                                     .arg(tr("Bitcoin"))',
                   '.arg(2027)\n                                     .arg(tr("Steropes"))')
          .replace('strTitle = tr("Bitcoin");', 'strTitle = tr("Steropes");'))
    if t != s:
        p.write_text(t, encoding='utf-8')

# The wallet window writes addresses in the long "stro:q..." style no matter the setting.
# Show the S.../T... style everywhere instead, since that is what the pool takes.
edit('src/qt/guiutil.cpp', [('EncodeCashAddr(dst, params, tokenAddr)', 'EncodeLegacyAddr(dst, params)')], lambda n: n == 1)
for p in (src / 'src/qt').glob('*.cpp'):
    s = p.read_text(encoding='utf-8')
    if 'EncodeCashAddr(' in s:
        assert '#include <key_io.h>' in s, f'{p.name}: needs key_io.h'
        p.write_text(s.replace('EncodeCashAddr(', 'EncodeLegacyAddr('), encoding='utf-8')

# Units
edit('src/qt/bitcoinunits.cpp', [
    ('return QString("BCH");', 'return QString("STRO");'),
    ('return QString("mBCH");', 'return QString("mSTRO");'),
    ('QString::fromUtf8("μBCH")', 'QString::fromUtf8("μSTRO")'),
    ('QObject::tr("bitcoins")', 'QObject::tr("STRO")'),
    ('QObject::tr("millibitcoins")', 'QObject::tr("milli-STRO")'),
    ('QObject::tr("microbitcoins/bits")', 'QObject::tr("micro-STRO")')])

# First node to ask when the wallet starts with no peers (used after 60 s)
edit('src/chainparams.cpp', [('        vFixedSeeds.clear();\n        base58Prefixes[PUBKEY_ADDRESS] = std::vector<uint8_t>(1, 63);',
      '        vFixedSeeds.assign(std::begin(pnSeed6_main), std::end(pnSeed6_main));\n        base58Prefixes[PUBKEY_ADDRESS] = std::vector<uint8_t>(1, 63);')],
     lambda n: n == 1)
p = src / 'src/chainparamsseeds.h'
s = p.read_text()
s, n = re.subn(r'static const SeedSpec6 pnSeed6_main\[\] = \{.*?\n\};', 
               'static const SeedSpec6 pnSeed6_main[] = {\n    { "%s" },\n};' % SEED, s, flags=re.S)
assert n == 1, 'pnSeed6_main not found'
p.write_text(s)

# Installer: own name, folder and Start menu entry; no testnet shortcut (testnet is BCH's)
edit('PackageOptions.cmake', [
    ('"Bitcoin Cash Node is a Bitcoin Cash full node implementation."', '"Steropes Node: full node and wallet for Steropes (STRO)."'),
    ('set(CPACK_PACKAGE_CONTACT "info@bitcoincashnode.org")', 'set(CPACK_PACKAGE_NAME "steropes-node")\nset(CPACK_PACKAGE_CONTACT "https://kellysworkbench.com/steropes.html")'),
    ('set(CPACK_PACKAGE_INSTALL_DIRECTORY "Bitcoin-Cash-Node")', 'set(CPACK_PACKAGE_INSTALL_DIRECTORY "Steropes")'),
    ('_nsis_bitcoin_qt}" "Bitcoin Cash Node")', '_nsis_bitcoin_qt}" "Steropes Node")'),
    ('add_start_menu_link("${PACKAGE_NAME} (testnet)"', 'if(FALSE)\nadd_start_menu_link("${PACKAGE_NAME} (testnet)"')])
p = src / 'PackageOptions.cmake'
s = p.read_text()
s = s.replace('\t"${_nsis_bitcoin_qt}"\n\t1\n)\n', '\t"${_nsis_bitcoin_qt}"\n\t1\n)\nendif()\n', 1)
assert 'endif()\n\nget_property' in s, 'testnet shortcut block not closed'
p.write_text(s)

# Pictures
for f in ['bitcoin.png', 'bitcoin_splash.png', 'bitcoin_noletters.png', 'bitcoin_noletters_testnet.png',
          'bitcoin.ico', 'bitcoin_testnet.ico', 'bitcoin.icns']:
    shutil.copy(art / f, src / 'src/qt/res/icons' / f)
for f in ['bitcoin.ico', 'nsis-header.bmp', 'nsis-wizard.bmp'] + \
         [f'bitcoin{n}.{e}' for n in (16, 32, 64, 128, 256) for e in ('png', 'xpm')]:
    shutil.copy(art / f, src / 'share/pixmaps' / f)
print('Steropes wallet: names, pictures, S addresses and the VPS seed are in.')
