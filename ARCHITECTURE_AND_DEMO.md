# SupplyBridge AI — Architecture and Demo Guide

## Architecture
Browser (Streamlit UI)
    |
    +-- Multilingual presentation layer (English / Tamil / Hindi)
    +-- Voice layer (browser speech-to-text component + speech synthesis)
    +-- Listing and community workflows
    +-- Explainable matching engine
    |
SQLite database
    +-- listings
    +-- match_requests

## Matching logic
A supply listing and demand listing are candidates when product names and units match.
A transparent score is then calculated from:
- same location
- entered supplier distance estimate
- urgency
- category
- best-before date

The system suggests the minimum of available supply and requested demand. This is not a confirmed delivery.

## Innovation roadmap beyond this prototype
1. Verified farmer, retailer, NGO and community kitchen accounts.
2. Map-based distance using OpenStreetMap / OSRM.
3. Image-assisted product identification and quality checklist.
4. Demand forecasting after collecting enough consented historical data.
5. Notifications and delivery coordination.
6. More languages and accessibility testing with real users.
7. Verified impact reporting based only on completed and confirmed redistribution.

## Judge demonstration flow
- Add an excess produce listing.
- Add a demand listing for the same product.
- Show the explainable match and match score.
- Submit an interest request.
- Switch the UI to Tamil.
- Play spoken guidance.
- Show the SQLite-backed data still exists after restarting the app.
