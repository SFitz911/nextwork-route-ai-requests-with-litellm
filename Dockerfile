# Image with my config baked in, for running the gateway somewhere without a bind mount.
# Locally, up.sh mounts config.yaml into the stock image instead.
FROM ghcr.io/berriai/litellm:main-stable
COPY config.yaml /etc/litellm/config.yaml
ENV PORT=4000
EXPOSE 4000
CMD ["--config", "/etc/litellm/config.yaml", "--port", "4000"]
