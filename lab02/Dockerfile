FROM debian:12-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv python3-apt ca-certificates curl sudo supervisor && python3 -m venv /opt/ansible && /opt/ansible/bin/pip install --no-cache-dir ansible-core==2.18.6 && rm -rf /var/lib/apt/lists/*
ENV PATH="/opt/ansible/bin:${PATH}" ANSIBLE_CONFIG=/work/ansible.cfg
RUN groupadd --system caddy && useradd --system --gid caddy --home-dir /var/lib/caddy --create-home --shell /usr/sbin/nologin caddy
COPY supervisor.conf /etc/supervisor/conf.d/lab02.conf
WORKDIR /work
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
