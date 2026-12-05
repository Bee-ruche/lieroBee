# lieroBee's sandbox image: compile and check a candidate with no network and no secret.
# Built on the volunteer's machine by the hive's local launcher (network for this build alone); then, from the root of
# a clone, e.g.: docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
#   --mount type=bind,source="$PWD",target=/work -w /work <image> sh bee/check.sh
# Base: ubuntu:24.04 pinned by its digest, the same system as the hive's common judge image (read through
# mirror.gcr.io, Docker Hub's mirror); the local launcher refuses a FROM that is not pinned.
FROM mirror.gcr.io/library/ubuntu@sha256:24737cef17f4e22b1977df7d9a05e77c4e28b7da5b8911f8d8ccda136bf3573c

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential git ca-certificates python3 xz-utils \
 && rm -rf /var/lib/apt/lists/*

RUN userdel -r ubuntu 2>/dev/null || true \
 && useradd --create-home --uid 1000 --shell /bin/bash bee
USER bee
RUN git config --global --add safe.directory /work
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /work
CMD ["bash"]
