##############################################################
# Zeek local site policy for RADIUS packet capture
# Part of TracerRadiusBridge
##############################################################

# Load the RADIUS protocol analyzer (authentication on UDP/1812, accounting on UDP/1813)
@load base/protocols/radius

# Output all logs in JSON format (required by the bridge agent)
@load policy/tuning/json-logs

# Capture filter: only process RADIUS traffic to minimize resource usage
# This is critical since the sniffing interfaces receive TB of traffic
redef restrict_filters += { ["radius-only"] = "udp port 1812 or udp port 1813" };

# Rotate logs every minute
redef Log::default_rotation_interval = 1min;

# Disable all logs except RADIUS
event zeek_init()
    {
    Log::disable_stream(Conn::LOG);
    Log::disable_stream(PacketFilter::LOG);
    }
