FROM local/efds-slide-renderer:1
RUN apt-get -qq update && DEBIAN_FRONTEND=noninteractive apt-get -y -qq --no-install-recommends install r-base-core=4.5.0-3 && rm -rf /var/lib/apt/lists/*
ENTRYPOINT ["Rscript", "--vanilla"]
