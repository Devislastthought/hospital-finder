Here's the finalized README — copy this whole block and paste it directly into your `README.md` on GitHub (via the web editor, or run the commands in your sandbox/server):

```markdown
# Hospital Finder

A simple web app that helps people find nearby hospitals in Rwanda. You pick a Province (and optionally a District and Sector), and the app shows a list of hospitals sorted by distance, with their address and phone number.

## Live app

https://www.deviscapital.tech

## Why this app

Finding the nearest hospital quickly can matter a lot in an emergency. This app makes that simple: pick your area, and get a clear list of hospitals near you, closest first.

## How it works

1. The user selects a Province from a dropdown (District and Sector are optional, for a more precise search).
2. The Flask backend turns that location into coordinates using the Geoapify Geocoding API.
3. The backend then asks the Geoapify Places API for hospitals near those coordinates.
4. Results are sorted by distance and shown as cards with name, address, distance, and phone number.
5. The user can also search the results by name using the search box.
6. If the location can't be found, or the API call fails, the app shows a clear error message instead of crashing.

## APIs used

- [Geoapify Geocoding API](https://apidocs.geoapify.com/docs/geocoding/) - turns a place name into coordinates
- [Geoapify Places API](https://apidocs.geoapify.com/docs/places/) - finds hospitals near a location

Credit to Geoapify for providing a free tier that made this project possible.

## Running it locally

1. Clone the repo:
   ```
   git clone https://github.com/Devislastthought/hospital-finder.git
   cd hospital-finder
   ```
2. Install the requirements:
   ```
   pip install -r requirements.txt
   ```
3. Get a free API key from [geoapify.com](https://www.geoapify.com/) and set it as an environment variable (do not put the real key in any file that gets committed):
   ```
   export GEOAPIFY_API_KEY=your_key_here
   ```
4. Run the app:
   ```
   python3 app.py
   ```
5. Open `http://localhost:5000` in your browser.

## Deployment to the web servers

I deployed the app on two Ubuntu servers, `web-01` and `web-02`, behind an HAProxy load balancer, and served it over HTTPS at `https://www.deviscapital.tech`.

Steps I followed on each server (`web-01` and `web-02`):

1. Cloned the repo from GitHub onto the server.
2. Installed Flask and requests with `pip install flask requests`.
3. Set the `GEOAPIFY_API_KEY` environment variable directly on the server (never committed to git, kept in a local `.env` file that is excluded with `.gitignore`).
4. Ran the app in the background on port 5000:
   ```
   nohup python3 app.py > flask.log 2>&1 &
   ```
5. Configured nginx on the server to reverse-proxy port 80 to Flask on port 5000, so the app is reachable on the standard web port instead of exposing port 5000 directly:
   ```
   server {
       listen 80;
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Load balancer configuration

`lb-01` runs HAProxy, configured to:
- Listen on port 80 and port 443 (with SSL termination using a Let's Encrypt certificate for `www.deviscapital.tech`)
- Redirect all HTTP traffic to HTTPS with a 301
- Balance traffic between `web-01` and `web-02` using round robin

```
backend http_back
    balance roundrobin
    server web-01 3.82.243.210:80 check
    server web-02 18.212.191.191:80 check
```

Since both servers run the exact same app and code, HAProxy can send a request to either one and the user gets the same result.

### Testing the load balancer

To confirm the app works correctly behind the load balancer, I:
- Confirmed `web-01` and `web-02` each serve the app correctly on their own, before adding them to the load balancer
- Sent repeated requests to the load balancer's address and confirmed every request returned `200 OK` with the same page content, whichever server actually handled it
- Tested the app end-to-end through `https://www.deviscapital.tech`, confirming the province/district search, distance sorting, and name search all work correctly when going through the load balancer

## Challenges

- My sandbox environment had a very old Python version that could not install Flask, so I did development and testing directly on `web-01`.
- The browser's Geolocation API only works over HTTPS or on localhost, so I switched from "find my exact location" to a Province/District/Sector picker instead. This also made the app usable for anyone searching an area they are not currently in.
- Keeping the API key out of the codebase by using an environment variable, loaded from a local `.env` file that is excluded from git.
- Flask does not serve files from the `templates` folder as static files by default, so I added a small route in `app.py` to serve the background image from `templates/images`.
- Had to reconfigure nginx to reverse-proxy to Flask, since port 5000 wasn't reachable directly from outside the servers.

## Demo video

[Link to demo video here]

## Tech stack

- Python (Flask) for the backend
- HTML, CSS, JavaScript for the frontend
- Nginx as a reverse proxy on each web server
- HAProxy as the load balancer, with SSL termination
- Let's Encrypt (certbot) for the SSL certificate
```

Once you paste this in, let me know and we'll move on to recording the demo video — that's the last piece left.
