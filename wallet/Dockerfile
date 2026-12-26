# Builds the Steropes wallet (the node with its own wallet window).
# Run from the stro-node folder (with Bitcoin Cash Node v29.2.0 in ./bchn):
#   Windows: docker build -f wallet/Dockerfile --target win -t stro-wallet-win .
#   Linux:   docker build -f wallet/Dockerfile --target linux -t stro-wallet-linux .
# The finished files are in /out inside the image.
FROM ubuntu:24.04 AS tools
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      autoconf automake bison bsdmainutils build-essential ca-certificates cmake curl \
      g++-mingw-w64-x86-64-posix git libtool ninja-build nsis pkg-config python3 xz-utils zip \
    && rm -rf /var/lib/apt/lists/*

# Libraries first (slow, about an hour), so changing the kit later doesn't rebuild them
FROM tools AS win
ARG JOBS=6
COPY bchn/depends /src/depends
RUN make -C /src/depends HOST=x86_64-w64-mingw32 -j"$JOBS" NO_UPNP=1 NO_NATPMP=1
RUN apt-get update && apt-get install -y --no-install-recommends libboost-all-dev libevent-dev libssl-dev libgmp-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*
COPY bchn /src
COPY coin.conf make_coin.py /kit/
COPY wallet /kit/wallet
RUN python3 /kit/make_coin.py /src /kit/coin.conf && python3 /kit/wallet/make_wallet.py /src /kit/wallet/art
RUN mkdir /src/build && cd /src/build \
    && cmake -GNinja .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=../cmake/platforms/Win64.cmake -DENABLE_MAN=OFF \
       -DBUILD_BITCOIN_SEEDER=OFF -DENABLE_TEST=OFF -DBUILD_BITCOIN_TX=OFF -DBUILD_LIBBITCOINCONSENSUS=OFF \
       -DENABLE_UPNP=OFF -DENABLE_NATPMP=OFF -DCLIENT_VERSION_IS_RELEASE=ON \
    && ninja -j"$JOBS" && ninja package \
    && mkdir /out && cp steropes-node-*.exe steropes-node-*.zip /out/ && ls -l /out

FROM tools AS linux
ARG JOBS=6
COPY bchn/depends /src/depends
RUN apt-get update && apt-get install -y --no-install-recommends gperf && rm -rf /var/lib/apt/lists/*
# xcb-proto's installer still imports Python's old 'imp' module, which Ubuntu 24.04's Python no longer has
RUN printf 'import sys\nfrom importlib.util import cache_from_source\nfrom importlib import reload\ndef get_tag():\n    return sys.implementation.cache_tag\n' > /usr/lib/python3/dist-packages/imp.py
RUN make -C /src/depends HOST=x86_64-linux-gnu -j"$JOBS" NO_UPNP=1 NO_NATPMP=1
RUN apt-get update && apt-get install -y --no-install-recommends libboost-all-dev libevent-dev libssl-dev libgmp-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*
COPY bchn /src
COPY coin.conf make_coin.py /kit/
COPY wallet /kit/wallet
RUN python3 /kit/make_coin.py /src /kit/coin.conf && python3 /kit/wallet/make_wallet.py /src /kit/wallet/art
RUN mkdir /src/build && cd /src/build \
    && cmake -GNinja .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=../cmake/platforms/Linux64.cmake -DENABLE_MAN=OFF \
       -DBUILD_BITCOIN_SEEDER=OFF -DENABLE_TEST=OFF -DBUILD_BITCOIN_TX=OFF -DBUILD_LIBBITCOINCONSENSUS=OFF \
       -DENABLE_UPNP=OFF -DENABLE_NATPMP=OFF -DENABLE_DBUS_NOTIFICATIONS=OFF -DCLIENT_VERSION_IS_RELEASE=ON \
    && ninja -j"$JOBS" && ninja package \
    && mkdir /out && cp steropes-node-*.tar.gz /out/ && ls -l /out
