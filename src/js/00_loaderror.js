// If the 3D library or the graphics context can't start, say so instead of spinning forever.
window.LOAD_T0 = performance.now();
window.addEventListener('error', function (e) {
  var l = document.getElementById('load'); if (!l || l.dataset.done) return;
  var lib = e && e.target && e.target.tagName === 'SCRIPT'; if (!lib && !(e && e.message)) return;
  l.className = 'err'; l.textContent = '';
  var b = document.createElement('b'); b.textContent = "Couldn't start the 3D view"; l.appendChild(b);
  var d = document.createElement('small');
  d.textContent = lib ? "The 3D library didn't load. Check your connection and reload the page." : 'This browser may have WebGL or hardware acceleration turned off. (' + ((e && e.message) || 'unknown error') + ')';
  l.appendChild(d);
}, true);
