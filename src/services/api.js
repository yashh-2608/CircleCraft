/** Calls the configured API Gateway endpoint; no endpoint means no fake processing. */
export async function generateAvatar(imageDataUrl, filename) {
  const endpoint = import.meta.env.VITE_API_URL?.trim();
  if (!endpoint) throw new Error('Add your API Gateway URL to VITE_API_URL to generate an avatar. Your image is still available to preview locally.');
  const image = imageDataUrl.slice(imageDataUrl.indexOf(',') + 1);
  const response = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image, filename }),
  });
  let data;
  try { data = await response.json(); } catch { throw new Error(`The server returned an unreadable response (${response.status}).`); }
  if (!response.ok || data?.success !== true || !data?.imageUrl) {
    throw new Error(data?.message || `Avatar generation failed (${response.status}).`);
  }
  return data;
}
