# Query Library


| Query | Target | Notes        | Source |
|-------|--------|--------------|--------|
| `http.favicon.hash:999357577` | Hikvision IP Cameras | consider adding ```has_screenshot:true``` or use [Shodan Images](https://images.shodan.io/) | [@cherribomb64](github.com/cherribomb64) (me!) |
| `"http.favicon.hash:999357577" OR "http.favicon.hash:1653394551"` | Dahua DVR, XVR, NVR | consider adding ```has_screenshot:true``` or use [Shodan Images](https://images.shodan.io/)  | [@cherribomb64](github.com/cherribomb64) (me!) |
| `http.favicon.hash:661332347 has_screenshot:true` | Mobotix Cameras |  Notoriously the most easily hackable cameras. 90% of the time there is zero auth.  | [@cherribomb64](github.com/cherribomb64) (me!)|
| `port:10001 "IN-TANK INVENTORY"` | TLS Gas Tanks | No auth, plaintext protocol. Beware of honeypots, because theres aLOT for this one. | [@jakejarvis](github.com/jakejarvis) |
| `http.title:"Nordex Control" "Windows 2000 5.0 x86" "Jetty/3.1 (JSP 1.1; Servlet 2.2; java 1.6.0_14)"` | Nordex Wind Farms | Auth very often, but you never know ;)| [Shodan](https://www.shodan.io/explore) |
