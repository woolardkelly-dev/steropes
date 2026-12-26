# Builds the coin's node (bitcoind + bitcoin-cli) from Bitcoin Cash Node, changed by make_coin.py.
FROM ubuntu:24.04 AS base
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      build-essential cmake ninja-build git ca-certificates python3 \
      libboost-chrono-dev libboost-filesystem-dev libboost-test-dev libboost-thread-dev \
      libevent-dev libssl-dev libzmq3-dev libgmp-dev zlib1g-dev libdb-dev libdb++-dev \
 && rm -rf /var/lib/apt/lists/*

FROM base AS build
# bchn = Bitcoin Cash Node v29.2.0, cloned next to this file (see the checklist)
COPY bchn /src
COPY coin.conf make_coin.py /kit/
RUN python3 /kit/make_coin.py /src /kit/coin.conf \
 && cmake -S /src -B /build -GNinja -DBUILD_BITCOIN_QT=OFF -DENABLE_UPNP=OFF -DENABLE_NATPMP=OFF -DENABLE_MAN=OFF \
 && ninja -C /build bitcoind bitcoin-cli \
 && strip /build/src/bitcoind /build/src/bitcoin-cli

FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      libatomic1 libboost-filesystem1.83.0 libdb5.3++t64 libevent-2.1-7t64 libevent-core-2.1-7t64 \
      libevent-pthreads-2.1-7t64 libgmp10 libgmpxx4ldbl libssl3t64 libzmq5 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /build/src/bitcoind /build/src/bitcoin-cli /usr/local/bin/
USER 1000:1000
VOLUME /data
ENTRYPOINT ["bitcoind", "-datadir=/data", "-printtoconsole"]
