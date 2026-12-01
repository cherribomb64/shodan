# Query Library


| Query | Target | Notes        | Source |
|-------|--------|--------------|--------|
| `http.favicon.hash:999357577` | Hikvision IP Cameras | consider adding ```has_screenshot:true``` or use [Shodan Images](https://images.shodan.io/) | [@cherribomb64](github.com/cherribomb64) (me!) |
| `"http.favicon.hash:999357577" OR "http.favicon.hash:1653394551"` | Dahua DVR, XVR, NVR | consider adding ```has_screenshot:true``` or use [Shodan Images](https://images.shodan.io/)  | [@cherribomb64](github.com/cherribomb64) (me!) |
| `http.favicon.hash:661332347 has_screenshot:true` | Mobotix Cameras |  Notoriously the most easily hackable cameras. 90% of the time there is zero auth.  | [@cherribomb64](github.com/cherribomb64) (me!)|
| `port:10001 "IN-TANK INVENTORY"` | TLS Gas Tanks | No auth, plaintext protocol. Beware of honeypots, because theres aLOT for this one. | [@jakejarvis](github.com/jakejarvis) |