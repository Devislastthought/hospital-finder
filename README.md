# Hospital Finder

A simple web app that helps people find nearby hospitals in Rwanda. You pick a Province (and optionally a District and Sector), and the app shows a list of hospitals sorted by distance, with their address and phone number.

## Why this app

Finding the nearest hospital quickly can matter a lot in an emergency. This app makes that simple: pick your area, and get a clear list of hospitals near you, closest first.

## How it works

1. The user selects a Province from a dropdown (District and Sector are optional, for a more precise search).
2. The Flask backend turns that location into coordinates using the Geoapify Geocoding API.
3. The backend then asks the Geoapify Places API for hospitals near those coordinates.
4. Results are sorted by distance and shown as cards with name, address, distance, and phone number.
5. The user can also search the results by name using the search box.

## APIs used

- [Geoapify Geocoding API](https://www.geoapify.com/geocoding-api/) - turns a place name into coordinates
- [Geoapify Places API](https://www.geoapify.com/places-api/) - finds hospitals near a location

Credit to Geoapify for providing a free tier that made this project possible.

## Running it locally

1. Install the requirements:
2. Get a free API key from [geoapify.com](https://www.geoapify.com/) and set it as an environment variable:
3. Run the app:
4. Open `http://localhost:5000` in your browser.

## Deployment

The app is deployed on two web servers (`web-01` and `web-02`) behind an HAProxy load balancer, and served over HTTPS at `https://www.deviscapital.tech`.

Steps taken:
1. Copied the app files to both `web-01` and `web-02`.
2. Installed Flask and requests on each server.
3. Set the `GEOAPIFY_API_KEY` environment variable on each server (not committed to git).
4. Ran the Flask app on port 5000 on each server, in the background.
5. Configured nginx on each server to reverse-proxy from port 80 to Flask on port 5000.
6. HAProxy (already set up from an earlier project) distributes incoming traffic to both servers with round-robin, and handles SSL termination.

Since both servers run the exact same app, requests are handled correctly no matter which server the load balancer picks.

## Challenges

- My sandbox environment had a very old Python version that could not install Flask, so I did development and testing directly on `web-01`.
- The browser's Geolocation API only works over HTTPS or on localhost, so I switched from "find my exact location" to a Province/District/Sector picker instead. This also made the app usable for anyone searching an area they are not currently in.
- Keeping the API key out of the codebase and using an environment variable instead, loaded from a `.env` file that is excluded from git.

## Demo video

[Link to demo video here]

## Live app

https://www.deviscapital.tech
