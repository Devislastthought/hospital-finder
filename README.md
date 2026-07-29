# Hospital Finder

This is a web app I built to help people find hospitals near them in Rwanda. You just pick your Province (and District/Sector if you want to be more specific), click a button, and it shows you a list of hospitals close to you, with distance and phone number if it has one.

## Live app

https://www.deviscapital.tech

## Why I made this

I wanted to build something that could actually help someone, not just another random API demo. Finding a hospital fast during an emergency is a real problem, so I built something for that.

## How it works

1. You pick a Province. District and Sector are optional, but they make the search more accurate.
2. When you click "Find Hospitals", the app sends your location to my backend.
3. The backend (Flask) uses Geoapify's Geocoding API to turn that place name into coordinates.
4. Then it asks Geoapify's Places API for hospitals near those coordinates.
5. The results come back sorted by distance, closest first.
6. There's also a search box so you can filter the results by name.
7. If something goes wrong (bad location, API error), it shows an error message instead of just breaking.

## APIs I used

- Geoapify Geocoding API - https://apidocs.geoapify.com/docs/geocoding/
- Geoapify Places API - https://apidocs.geoapify.com/docs/places/

Big thanks to Geoapify for having a free tier, that's the only reason I could build and test this without paying for anything.

## How to run it locally

1. Clone it:

git clone https://github.com/Devislastthought/hospital-finder.git
cd hospital-finder

2. Install what it needs:

pip install -r requirements.txt

3. Go get a free API key from geoapify.com, then set it as an environment variable (don't hardcode it anywhere):

export GEOAPIFY_API_KEY=your_key_here

4. Run it:

python3 app.py

5. Open `http://localhost:5000` in your browser.

## How I deployed it

I put the app on two servers, web-01 and web-02, and put them behind an HAProxy load balancer. It's served over HTTPS at deviscapital.tech.

What I did on each server:

1. Cloned the repo from GitHub.
2. Installed flask and requests with pip.
3. Set the GEOAPIFY_API_KEY as an environment variable on the server itself, not in the code. I keep it in a local .env file that's in .gitignore so it never gets pushed to GitHub.
4. Ran the app in the background so it keeps running after I disconnect:

nohup python3 app.py > flask.log 2>&1 &

5. Set up nginx to forward requests from port 80 to Flask on port 5000, because port 5000 wasn't open to the public and I didn't want to open it just for this.

nginx config I used:

server {
listen 80;
location / {
proxy_pass http://127.0.0.1:5000;
proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
}
}


### Load balancer setup

lb-01 runs HAProxy. It's set up to:
- Listen on port 80 and 443, with SSL using a Let's Encrypt cert for www.deviscapital.tech
- Redirect any HTTP request to HTTPS (301 redirect)
- Split traffic between web-01 and web-02 using round robin

backend http_back
balance roundrobin
server web-01 3.82.243.210:80 check
server web-02 18.212.191.191:80 check


Since both servers run the exact same code, it doesn't matter which one actually answers a request, the user gets the same thing either way.

### How I tested the load balancer

Before adding them to the load balancer, I checked that web-01 and web-02 each worked fine on their own. After that, I sent multiple requests to the load balancer's address and checked that every single one came back with a 200 OK and the same page. I also went through the whole flow (picking province, district, searching, viewing results) using the live domain to make sure it works properly when going through the load balancer, not just when hitting one server directly.

## Problems I ran into

- My sandbox had a really old version of Python that couldn't even install Flask, so I had to do most of my testing directly on web-01 instead.
- I originally wanted to use the browser's built-in location feature (Geolocation API), but that only works over HTTPS or localhost, so it kept failing on the plain IP address. I switched to a Province/District/Sector picker instead, which actually works better anyway because people can search areas they're not currently in.
- Flask doesn't automatically serve files sitting in the templates folder, so my background image kept 404ing until I added a small route to serve it manually.
- Had to figure out how to keep my API key out of GitHub completely while still being able to use it on the servers.

## Demo video

[link here]

## What I used

- Python (Flask) for the backend
- HTML, CSS, JavaScript for the frontend
- Nginx as a reverse proxy on each web server
- HAProxy as the load balancer, with SSL termination
- Let's Encrypt (certbot) for the SSL certificate
