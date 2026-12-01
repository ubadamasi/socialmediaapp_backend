"""gunicorn settings for the Sentinel API container. Every value can be overridden from the environment."""
import os

bind = os.environ.get("SENTINEL_BIND", "0.0.0.0:8000")
# Threads, so one slow request (a report is generated inside the request) or slow client holds a thread, not a process.
worker_class = "gthread"
workers = int(os.environ.get("SENTINEL_WEB_CONCURRENCY", "2"))
threads = int(os.environ.get("SENTINEL_WEB_THREADS", "4"))
timeout = int(os.environ.get("SENTINEL_REQUEST_TIMEOUT", "180"))
graceful_timeout = 30
# Idle keep-alive connections from the gateway stay open 75 s, longer than the gateway keeps them (60 s, Caddyfile), so
# the gateway always closes an idle connection first: with gunicorn's default (2 s), a request the gateway sent on a
# connection gunicorn was just closing would fail, and a write cannot be retried (502).
keepalive = int(os.environ.get("SENTINEL_KEEPALIVE", "75"))
# Workers are not recycled after a number of requests: a gthread worker that restarts drops the requests waiting on
# its connections, and a write the gateway had just sent failed with 502 (all 28 such failures of a DAST scan came
# within 2 s of a recycle). Memory is bounded by the container's cap and checked monthly (D-12); a positive
# SENTINEL_MAX_REQUESTS turns recycling back on.
max_requests = int(os.environ.get("SENTINEL_MAX_REQUESTS", "0"))
max_requests_jitter = max_requests // 10
accesslog, errorlog = "-", "-"
# The client address the edge saw, then the request line (with any query string), never headers or bodies: tokens
# travel in the Authorization header, so they never reach the log.
access_log_format = '%({x-forwarded-for}i)s "%(r)s" %(s)s %(b)s %(M)sms'
# Only the gateway container reaches this port (it is not published), so the X-Forwarded-* headers it sets are trusted.
# Of those, gunicorn acts on X-Forwarded-Proto only: SCRIPT_NAME / PATH_INFO headers a client might send are ignored.
forwarded_allow_ips = os.environ.get("SENTINEL_FORWARDED_ALLOW_IPS", "*")
forwarder_headers = ""
