### T6b – What the models rely on (Gini importance of the paper-RF, mean over seeds)

| Dataset | Features |
|---|---|
| KDD99 | same_srv_rate (14.5 %), flag (12.7 %), diff_srv_rate (9.6 %), count (8.9 %), srv_serror_rate (8.0 %), dst_host_same_srv_rate (8.0 %), dst_host_srv_serror_rate (6.4 %), service (5.9 %) |
| KDD99 – stump feature | same_srv_rate |
| KDD99 – boxplot-rule feature | same_srv_rate |
| KDD99 – reading B selected features (seed 0) | same_srv_rate, service, dst_host_same_srv_rate, dst_host_count, dst_host_srv_count, flag, protocol_type, logged_in, dst_host_same_src_port_rate, is_guest_login, srv_rerror_rate, rerror_rate, dst_host_diff_srv_rate, hot, srv_serror_rate, diff_srv_rate, srv_diff_host_rate, serror_rate |
| UNSW-NB15 | sttl (11.4 %), ct_state_ttl (6.7 %), dload (5.7 %), state (5.2 %), dttl (4.6 %), sbytes (4.3 %), sload (4.3 %), rate (4.3 %) |
| UNSW-NB15 – stump feature | sttl |
| UNSW-NB15 – boxplot-rule feature | rate |
| UNSW-NB15 – reading B selected features (seed 0) | dttl, sttl, service, proto, swin, dwin, ct_state_ttl, smean, state, ct_srv_src, ackdat, synack, dmean, ct_dst_src_ltm, tcprtt, stcpb, dtcpb, rate, ct_dst_ltm, ct_src_dport_ltm, ct_flw_http_mthd, dur |
