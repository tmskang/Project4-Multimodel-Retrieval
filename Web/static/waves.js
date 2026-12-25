// Fine contour lines frame the query without obscuring the controls.
const canvas = document.querySelector("#waves");
const context = canvas.getContext("2d");

function drawWaves() {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const scale = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = width * scale;
  canvas.height = height * scale;
  context.scale(scale, scale);

  for (const side of [0, 1]) {
    const length = Math.min(width * 0.43, 770);
    const gradient = context.createLinearGradient(0, 0, length, 0);
    const color = side ? "113,97,255" : "55,130,255";
    const strength = width < 750 ? 0.14 : 0.31;
    gradient.addColorStop(0, "rgba(" + color + "," + strength + ")");
    gradient.addColorStop(0.37, "rgba(" + color + "," + strength * 0.65 + ")");
    gradient.addColorStop(0.92, "rgba(" + color + ",0)");
    context.save();
    if (side) {
      context.translate(width, 0);
      context.scale(-1, 1);
    }
    context.strokeStyle = gradient;
    context.fillStyle = gradient;
    context.lineWidth = 0.85;

    for (let n = 0; n < 38; n++) {
      const t = n / 37;
      const y = side ? 0.21 + t * 0.62 : 0.15 + t * 0.58;
      context.beginPath();
      context.moveTo(-2, height * y);
      context.bezierCurveTo(
        length * 0.2, height * (side ? 0.94 - t * 0.6 : 0.85 - t * 0.37),
        length * 0.3, height * (side ? 0.12 + t * 0.29 : 0.08 + t * 0.25),
        length * 0.53, height * (0.52 + t * 0.22),
      );
      context.quadraticCurveTo(length * 0.8, height * (1.02 - t * 0.4), length, height * 0.63);
      context.stroke();
    }
    for (let n = 0; n < 80; n++) {
      const x = (n * 67 % 97) / 97;
      const y = 0.15 + 0.67 * ((n * 47 % 89) / 89);
      context.beginPath();
      context.arc(length * x, height * y, n % 9 === 0 ? 2.5 : 1.2, 0, Math.PI * 2);
      context.fill();
    }
    context.restore();
  }
}

new ResizeObserver(drawWaves).observe(canvas);
