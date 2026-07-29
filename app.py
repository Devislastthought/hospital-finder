#!/usr/bin/env python3
"""
Simple Flask app for Hospital Finder.
The user picks a province and district in Rwanda, this file
turns that into coordinates (geocoding) and then asks Geoapify
for nearby hospitals. This way my API key stays on the server
and is never visible in the browser.
"""
import os
import requests
from flask import Flask, jsonify, render_template, request, send_from_directory

app = Flask(__name__)

@app.route('/images/<path:filename>')
def images(filename):
    """Serve images used by the page background."""
    return send_from_directory('templates/images', filename)

# API key is read from an environment variable, not written in the code
API_KEY = os.environ.get('GEOAPIFY_API_KEY')


@app.route('/')
def home():
    """Show the main page."""
    return render_template('index.html')


def get_coordinates(district):
    """Turn a district name into lat/lon using Geoapify geocoding."""
    url = 'https://api.geoapify.com/v1/geocode/search'
    params = {
        'text': district + ', Rwanda',
        'apiKey': API_KEY,
        'limit': 1,
    }
    response = requests.get(url, params=params)
    if response.status_code != 200:
        return None, None

    data = response.json()
    features = data.get('features')
    if not features:
        return None, None

    coords = features[0]['geometry']['coordinates']
    lon, lat = coords[0], coords[1]
    return lat, lon


@app.route('/hospitals')
def hospitals():
    """Get nearby hospitals for a chosen district."""
    district = request.args.get('district')

    if not district:
        return jsonify({'error': 'District is missing'}), 400

    lat, lon = get_coordinates(district)
    if lat is None:
        return jsonify({'error': 'Could not find that district'}), 404

    url = 'https://api.geoapify.com/v2/places'
    params = {
        'categories': 'healthcare.hospital',
        'filter': 'circle:' + str(lon) + ',' + str(lat) + ',15000',
        'bias': 'proximity:' + str(lon) + ',' + str(lat),
        'limit': 20,
        'apiKey': API_KEY,
    }

    response = requests.get(url, params=params)
    if response.status_code != 200:
        return jsonify({'error': 'Could not get hospitals right now'}), 502

    data = response.json()
    hospital_list = []

    for place in data['features']:
        info = place['properties']
        hospital_list.append({
            'name': info.get('name', 'Unnamed hospital'),
            'address': info.get('formatted', 'No address'),
            'distance': info.get('distance', 0),
            'phone': info.get('contact', {}).get('phone', 'Not available'),
        })

    hospital_list.sort(key=lambda h: h['distance'])

    return jsonify(hospital_list)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
