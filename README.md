# CircleCraft

A responsive profile picture editor built with React and Vite. It creates a live circular PNG preview in the browser with a transparent canvas mask, crop positioning, zoom and rotation controls. The AWS integration is prepared but only runs after an API Gateway URL is configured.

## Run locally

1. Install Node.js (18 or newer).
2. Install dependencies with `npm install`.
3. Copy `.env.example` to `.env`.
4. Start the app with `npm run dev` and open the local URL Vite prints.

## Connect the backend

Set `VITE_API_URL` in `.env` to your API Gateway POST endpoint, then restart Vite. The client sends JSON with `image` (Base64 data, with the data URI prefix removed) and `filename`. The response must include `success: true` and an `imageUrl`; optional `key`, `contentType`, `width`, and `height` are used when provided.

Without an endpoint, generation reports that setup is needed and does not claim an upload or successful result. No AWS secrets belong in frontend configuration.

## Notes

- Accepted image formats: JPG, PNG and WebP; 3.5 MB maximum.
- Original uploads stay in browser memory. Recent generated image metadata and returned image URLs are stored in localStorage for this browser session/device.
- The preview canvas uses a circular clipping path and exports a PNG with transparent corners.
- The demo portrait in the hero uses an Unsplash image. Replace the GitHub placeholder URL in `src/App.jsx` with the project repository URL.
