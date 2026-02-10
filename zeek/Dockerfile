FROM zeek/zeek:8.0.6

# Copy Zeek configuration files
COPY local.zeek /usr/local/zeek/share/zeek/site/local.zeek
COPY node.cfg /usr/local/zeek/etc/node.cfg
COPY networks.cfg /usr/local/zeek/etc/networks.cfg
COPY zeekctl.cfg /usr/local/zeek/etc/zeekctl.cfg

# Copy and make entrypoint executable
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Create log directory
RUN mkdir -p /nsm/zeek/logs

ENTRYPOINT ["/entrypoint.sh"]
