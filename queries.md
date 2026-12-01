# Query Library

Click the 🔎 for shodan search, and 📷 for shodan images.

| Query | Target | Notes | Source |
|-------|--------|-------|--------|
| `http.favicon.hash:999357577` [🔎](https://www.shodan.io/search?query=http.favicon.hash%3A999357577) [📷](https://images.shodan.io/?query=http.favicon.hash%3A999357577) | Hikvision IP Cameras | TONS of results, but most have auth. | [@cherribomb64](https://github.com/cherribomb64) (me!) |
| `"http.favicon.hash:999357577" OR "http.favicon.hash:1653394551"` [🔎](https://www.shodan.io/search?query=%22http.favicon.hash%3A999357577%22%20OR%20%22http.favicon.hash%3A1653394551%22) [📷](https://images.shodan.io/?query=%22http.favicon.hash%3A999357577%22+OR+%22http.favicon.hash%3A1653394551%22) | Dahua DVR, XVR, NVR || [@cherribomb64](https://github.com/cherribomb64) (me!) |
| `http.favicon.hash:661332347 has_screenshot:true` [🔎](https://www.shodan.io/search?query=http.favicon.hash%3A661332347%20has_screenshot%3Atrue) [📷](https://images.shodan.io/?query=http.favicon.hash%3A661332347+has_screenshot%3Atrue) | Mobotix Cameras | Notoriously hackable cameras. | [@cherribomb64](https://github.com/cherribomb64) (me!) |
| `Server: VB -"307"` [🔎](https://www.shodan.io/search?query=Server%3A+VB+-%22307%22) [📷](https://images.shodan.io/?query=Server%3A+VB+-%22307%22) | Canon VB Network Cameras | Very often controllable. Filtered for less auth-protected hosts. | [@cherribomb64](https://github.com/cherribomb64) (me!) |
| `port:10001 "IN-TANK INVENTORY"` [🔎](https://www.shodan.io/search?query=port%3A10001%20%22IN-TANK%20INVENTORY%22) | TLS Gas Tanks | No auth, plaintext protocol. Beware of honeypots, because there's a LOT for this one. | [@jakejarvis](https://github.com/jakejarvis) |
| `http.title:"Nordex Control" "Windows 2000 5.0 x86" "Jetty/3.1 (JSP 1.1; Servlet 2.2; java 1.6.0_14)"` [🔎](https://www.shodan.io/search?query=http.title%3A%22Nordex%20Control%22%20%22Windows%202000%205.0%20x86%22%20%22Jetty%2F3.1%20%28JSP%201.1%3B%20Servlet%202.2%3B%20java%201.6.0_14%29) | Nordex Wind Farms | Auth is common, but you never know ;) | [Shodan](https://www.shodan.io/explore) |
