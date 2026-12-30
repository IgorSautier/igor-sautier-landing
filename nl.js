// Newsletter signup box on guides and articles (.nl-box).
// Submits in the background, then replaces the form with a confirmation.
// Without JavaScript the form still posts to Netlify and lands on /bienvenue.
(function () {
  [].forEach.call(document.querySelectorAll('.nl-box form'), function (form) {
    var btn = form.querySelector('button');
    var msg = form.parentNode.querySelector('.nl-msg');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      btn.disabled = true;
      msg.textContent = '';
      fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(form)).toString()
      }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        if (window.umami) umami.track('Inscription newsletter', { source: location.pathname });
        form.hidden = true;
        msg.textContent = 'Bienvenue ! Ton premier email arrive très bientôt.';
      }).catch(function () {
        btn.disabled = false;
        msg.textContent = "Oups, ça n'a pas marché. Réessaie dans un instant.";
      });
    });
  });
})();
