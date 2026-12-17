// Composite the existing e-ink artwork over the same paper as the Atlas gallery.
async function onPaper(image) {
  const tile = new Image();
  tile.src = '/atlas/paper.png';
  try {
    await tile.decode();
  } catch {
    return image;
  }
  const screen = document.createElement('canvas');
  screen.width = image.naturalWidth;
  screen.height = image.naturalHeight;
  const ctx = screen.getContext('2d');
  ctx.drawImage(image, 0, 0);
  const art = ctx.getImageData(0, 0, screen.width, screen.height);
  const pixels = art.data;
  // Sample the original background at the corner and feather around the ink.
  const [red, green, blue] = pixels;
  for (let i = 0; i < pixels.length; i += 4) {
    const distance = Math.max(Math.abs(pixels[i] - red), Math.abs(pixels[i+1] - green), Math.abs(pixels[i+2] - blue));
    pixels[i+3] = (distance - 3) * 10;
  }
  ctx.putImageData(art, 0, 0);
  ctx.globalCompositeOperation = 'destination-over';
  ctx.fillStyle = ctx.createPattern(tile, 'repeat');
  ctx.fillRect(0, 0, screen.width, screen.height);
  return screen;
}
