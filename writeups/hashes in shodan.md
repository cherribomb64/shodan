# Hashes In Shodan
Hashes are **the** best tool for fingerprinting in shodan.

## Favicon
Favicon are HTTP icons used for that little **logo** used in the tab of websites. but how are they useful for fingerprinting and creating your own queries?

Every favicon can be fingerprinted using a hash derived from its underlying image data. Identical favicon data produces identical hashes. for example, ```http.favicon.hash:661332347``` is the [Mobotix](www.shodan.io/search?query=http.favicon.hash%3A661332347) icon. (16.5k results at the time of writing)

![](<Screenshot 2026-12-01 at 02-11-31 Shodan Images.png>)
---


 ✔ Favicon hashes are useful for:
 - Branded web UI, ie. a **consistent** company branding that always uses the same logo.

 ✘ What they **aren't**:
- Generic branded hardware, often no favicon **at all**, which means no hash.



## HTML
HTML pages have their own original, one of a kind **hash**, similar to **favicon**. However, they have a different use case.

While favicon hashes can be used many times across multiple varying pages, HTML hashes are **identical** from host to host.

---

✔ HTML hashes are useful for: 
- Identical login pages with the **exact same** HTML frontend.
- Other IP addresses that host the same thing.

## Headers

HTTP response headers also have a hash. This is useful when the body varies but the server software stays consistent.

**✔ Headers hashes are useful for:**
- Server software fingerprinting when the HTML body changes
- Identifying reverse proxies, load balancers, or WAFs
- Catching devices that serve different content but use the same underlying HTTP stack

**Example:**
```
http.headers_hash:123456789
```


**Note:** Headers are more volatile than HTML or favicons. A single added `X-Frame-Options` header from a reverse proxy changes the hash. Use headers as a secondary confirmation, not a primary fingerprint.





## Stacked Queries

The real power comes from **combining hashes**. A single hash can have false positives. Two or three hashes together reduce false positives greatly.

**Favicon + HTML hash (tightest results):**
```
http.favicon.hash:661332347 http.html_hash:-1243344900
```

**HTML hash + port (scope to specific services):**
```
http.html_hash:123456789 port:80,443,8080
```


**HTML hash minus false positives:**
```
http.html_hash:-1243344900 -http.title:"404 Not Found"
```

---

## Workflow

From one device to a query that finds hundreds:

1. Identify the target's fingerprint:

- Open the target's shodan host page.
- check out the HTTP headers, HTML metadata, favicon information, and exposed service banners.
- Identify distinctive values that can be searched through Shodan.

2. Build a Shodan query:
- Use http.favicon.hash for favicon fingerprints.
- Use http.html_hash for HTML fingerprints.
- Use http.title for distinctive page titles.


Example:
```http.favicon.hash:HASH```

Or combine fingerprints:
```http.favicon.hash:HASH port:443```

3. Refine the results:
- Add HTTP title or server filters to reduce unrelated matches.
- Exclude known outliers.
- Stack multiple fingerprint and port filters.
- Compare returned banners for consistency.


---

## Limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| No favicon served | No favicon hash | Use HTML hash instead |
| Custom branding | Favicon hash breaks | Use HTML hash or certificate fingerprint |
| CDN-hosted assets | Same favicon across unrelated sites | Stack with HTML hash or port filter |
| Firmware updates change HTML | HTML hash breaks | Track both old and new hashes |

---

## Quick Reference

| Hash type | Field | What it hashes | Best for | Stability |
|---|---|---|---|---|
| Favicon | `http.favicon.hash` | Favicon binary | Branded web UIs | Medium |
| HTML | `http.html_hash` | Full response body | Embedded devices, login pages | High |
| Headers | `http.headers_hash` | HTTP headers only | Server software, proxies | Low |


