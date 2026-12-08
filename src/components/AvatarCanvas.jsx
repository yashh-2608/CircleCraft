import { useEffect, useRef } from 'react';

/** Canvas renders the actual circular alpha mask, not a CSS-only crop. */
export default function AvatarCanvas({ image, zoom, rotation, x, y, size = 300, onReady }) {
  const ref = useRef(null);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || !image) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    canvas.width = size * dpr; canvas.height = size * dpr;
    canvas.style.width = `${size}px`; canvas.style.height = `${size}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, size, size);
    ctx.save(); ctx.beginPath(); ctx.arc(size / 2, size / 2, size / 2, 0, Math.PI * 2); ctx.clip();
    const ratio = Math.max(size / image.width, size / image.height) * zoom;
    const width = image.width * ratio; const height = image.height * ratio;
    ctx.translate(size / 2 + x * size * .35, size / 2 + y * size * .35);
    ctx.rotate(rotation * Math.PI / 180);
    ctx.drawImage(image, -width / 2, -height / 2, width, height);
    ctx.restore();
    onReady?.(canvas);
  }, [image, zoom, rotation, x, y, size, onReady]);
  return <canvas ref={ref} aria-label="Circular avatar preview" />;
}
