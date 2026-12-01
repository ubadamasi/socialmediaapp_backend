# Server errors during the DAST API scans (22-23 November 2026)

Source of the counts in C-03 section 4.6. Aggregates only; request headers are not logged by either service.

## First API scan (API log, kept)

Responses by class: 2xx 2450, 3xx 1820, 4xx 13555, 5xx 6159. HTTP 5xx from the API: **6159**, by endpoint:

| Method | Path (identifiers shown as <id>) | HTTP 5xx |
|---|---|---|
| GET | `/api/v1/signals/` | 1115 |
| GET | `/api/v1/alerts/` | 897 |
| GET | `/api/v1/news/` | 893 |
| GET | `/api/v1/posts/` | 784 |
| GET | `/api/v1/dashboard/reports/` | 566 |
| GET | `/api/v1/posts/top_engaged/` | 256 |
| GET | `/api/v1/dashboard/trending/` | 256 |
| GET | `/api/v1/dashboard/analytics/keywords/` | 256 |
| GET | `/api/v1/dashboard/analytics/authors/` | 230 |
| GET | `/api/v1/dashboard/sentiment-trends/` | 130 |
| GET | `/api/v1/dashboard/reports/recent/` | 130 |
| GET | `/api/v1/dashboard/analytics/timeline/` | 130 |
| GET | `/api/v1/dashboard/analytics/platforms/` | 130 |
| GET | `/api/v1/dashboard/analytics/engagement/` | 130 |
| GET | `/api/v1/posts/by-session/session_id/` | 124 |
| GET | `/api/v1/posts/by-signal/signal_id/` | 124 |
| GET | `/api/v1/news/by-session/session_id/` | 3 |
| GET | `/api/v1/sessions/` | 2 |
| GET | `/api/v1/news/by-session/<id>/` | 1 |
| GET | `/api/v1/posts/by-session/<id>/` | 1 |
| GET | `/api/v1/posts/by-signal/<id>/` | 1 |

Exceptions logged (a chained exception counts once per line):

| Exception | Lines |
|---|---|
| `ValueError: badly formed hexadecimal UUID string` | 3613 |
| `ValidationError: […]` | 3512 |
| `ValueError: invalid literal for int() with base 10: …` | 976 |
| `ValidationError: ['… value has an invalid format. It must be in YYYY-MM-DD HH` | 788 |
| `ValueError: invalid literal for int() with base 10: 'https://4895381543902230137.o` | 26 |
| `ValueError: invalid literal for int() with base 10: "5;URL='https://48953815439022` | 26 |
| `ValueError: invalid literal for int() with base 10: '${@print(chr(122).chr(97).chr` | 26 |
| `ValueError: invalid literal for int() with base 10: '<xsl:value-of select="system-` | 22 |

The 16 HTTP 502 answers to writes in this run were read from the gateway log of that release; the gateway was replaced by the next release and that log was not kept.

## Second API scan (gateway log, kept)

HTTP 502 at the gateway: **28**, each within 2 s after one of the 23 gunicorn worker restarts logged during the run (worker recycling, fixed by CL-38).

| Time (UTC) | Method | Path | Gateway message |
|---|---|---|---|
| 00:02:46 | POST | `/api/v1/flows/initiate/` | read tcp 172.25.0.7:45688->172.25.0.6:80 |
| 00:02:46 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:60604->172.25.0.6:80 |
| 00:02:46 | POST | `/api/v1/flows/schedules/` | read tcp 172.25.0.7:60602->172.25.0.6:80 |
| 00:03:17 | PATCH | `/api/v1/users/10/` | EOF |
| 00:03:18 | POST | `/api/v1/flows/schedules/` | read tcp 172.25.0.7:60628->172.25.0.6:80 |
| 00:03:18 | POST | `/api/v1/users/` | read tcp 172.25.0.7:60622->172.25.0.6:80 |
| 00:03:30 | POST | `/api/v1/alerts/watchlists/` | read tcp 172.25.0.7:44978->172.25.0.6:80 |
| 00:03:35 | PATCH | `/api/v1/alerts/watchlists/id/` | read tcp 172.25.0.7:42570->172.25.0.6:80 |
| 00:03:37 | POST | `/api/v1/flows/initiate/` | read tcp 172.25.0.7:44960->172.25.0.6:80 |
| 00:03:38 | PATCH | `/api/v1/alerts/watchlists/id/` | read tcp 172.25.0.7:44930->172.25.0.6:80 |
| 00:03:42 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:42656->172.25.0.6:80 |
| 00:04:34 | POST | `/api/v1/users/change_password/` | EOF |
| 00:04:35 | POST | `/api/v1/dashboard/reports/generate/` | read tcp 172.25.0.7:52934->172.25.0.6:80 |
| 00:04:39 | PATCH | `/api/v1/alerts/watchlists/id/` | read tcp 172.25.0.7:52914->172.25.0.6:80 |
| 00:04:40 | PATCH | `/api/v1/alerts/watchlists/id/` | read tcp 172.25.0.7:52902->172.25.0.6:80 |
| 00:04:40 | POST | `/api/v1/users/` | read tcp 172.25.0.7:46398->172.25.0.6:80 |
| 00:04:40 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:46416->172.25.0.6:80 |
| 00:04:40 | POST | `/api/v1/flows/schedules/` | read tcp 172.25.0.7:46460->172.25.0.6:80 |
| 00:05:13 | PATCH | `/api/v1/users/10/` | read tcp 172.25.0.7:34930->172.25.0.6:80 |
| 00:05:13 | POST | `/api/v1/users/` | read tcp 172.25.0.7:34928->172.25.0.6:80 |
| 00:05:14 | POST | `/api/v1/alerts/watchlists/` | read tcp 172.25.0.7:37782->172.25.0.6:80 |
| 00:05:18 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:37766->172.25.0.6:80 |
| 00:05:18 | POST | `/api/v1/flows/initiate/` | read tcp 172.25.0.7:37908->172.25.0.6:80 |
| 00:05:18 | POST | `/api/v1/flows/schedules/` | read tcp 172.25.0.7:37822->172.25.0.6:80 |
| 00:05:18 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:37798->172.25.0.6:80 |
| 00:05:40 | PATCH | `/api/v1/flows/schedules/id/` | read tcp 172.25.0.7:37780->172.25.0.6:80 |
| 00:06:13 | POST | `/api/v1/signals/id/enrich/` | read tcp 172.25.0.7:57754->172.25.0.6:80 |
| 00:06:14 | POST | `/api/v1/signals/id/enrich/` | read tcp 172.25.0.7:57738->172.25.0.6:80 |

Worker restarts (UTC): 00:02:46.200, 00:03:03.925, 00:03:17.615, 00:03:25.033, 00:03:30.040, 00:03:35.064, 00:03:37.656, 00:03:42.152, 00:04:11.755, 00:04:32.122, 00:04:33.037, 00:04:34.157, 00:04:34.163, 00:04:39.264, 00:05:13.418, 00:05:14.327, 00:05:18.133, 00:05:39.936, 00:06:13.447, 00:06:14.355, 00:06:19.438, 00:06:33.782, 00:06:40.454

## Final API scan

HTTP 5xx in the API log: **0**; gunicorn worker restarts: **0**; HTTP 502 at the gateway after the last release: **0**.

