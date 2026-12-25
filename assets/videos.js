// Vídeos de la asignatura. Cada tema tiene reservado su sitio con <p class="video" data-video="ra1-1" hidden></p>,
// que no se ve hasta que el vídeo tiene aquí su línea. Para publicarlo: 'ra1-1': ['Título', 'https://youtu.be/…'],
const VIDEOS = {
  'ra1-1': ['Hacking desde cero: cómo hackear una empresa sin acabar condenado', 'https://youtu.be/n915xr0mpPA'],
};

for (const hueco of document.querySelectorAll('[data-video]')) {
  const [titulo, url] = VIDEOS[hueco.dataset.video] ?? [];
  if (!url) continue;
  const enlace = document.createElement('a');
  enlace.href = url;
  enlace.textContent = `▶ Vídeo: ${titulo}`;
  hueco.append(enlace);
  hueco.hidden = false;
}
