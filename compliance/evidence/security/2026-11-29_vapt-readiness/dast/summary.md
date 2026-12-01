# Security scan summary (dast)

## OWASP ZAP baseline (2.17.0): 10 alert type(s) (high 0, medium 2, low 2, informational 6)

- Medium (High): CSP: script-src unsafe-inline (4 instance(s); https://sentinel.localhost)
- Medium (High): CSP: style-src unsafe-inline (4 instance(s); https://sentinel.localhost)
- Low (Medium): Cross-Origin-Embedder-Policy Header Missing or Invalid (3 instance(s); https://sentinel.localhost)
- Low (Low): Timestamp Disclosure - Unix (1 instance(s); https://sentinel.localhost)
- Informational (High): Information Disclosure - Information in Browser localStorage (1 instance(s); https://sentinel.localhost)
- Informational (Medium): Modern Web Application (5 instance(s); https://sentinel.localhost)
- Informational (Medium): Non-Storable Content (2 instance(s); https://sentinel.localhost)
- Informational (Low): Re-examine Cache-control Directives (4 instance(s); https://sentinel.localhost)
- Informational (Medium): Storable and Cacheable Content (5 instance(s); https://sentinel.localhost)
- Informational (Medium): Storable but Non-Cacheable Content (1 instance(s); https://sentinel.localhost)

## OWASP ZAP API scan (2.17.0): 9 alert type(s) (high 1, medium 2, low 1, informational 5)

- High (Medium): SQL Injection (9 instance(s); https://sentinel.localhost)
- Medium (High): CSP: script-src unsafe-inline (2 instance(s); https://sentinel.localhost)
- Medium (High): CSP: style-src unsafe-inline (2 instance(s); https://sentinel.localhost)
- Low (High): Unexpected Content-Type was returned (227 instance(s); https://sentinel.localhost)
- Informational (High): A Client Error response code was returned by the server (303 instance(s); https://sentinel.localhost)
- Informational (Low): Authentication Request Identified (2 instance(s); https://sentinel.localhost)
- Informational (Medium): Information Disclosure - Sensitive Information in URL (5 instance(s); https://sentinel.localhost)
- Informational (Medium): Non-Storable Content (5 instance(s); https://sentinel.localhost)
- Informational (Low): Re-examine Cache-control Directives (5 instance(s); https://sentinel.localhost)

