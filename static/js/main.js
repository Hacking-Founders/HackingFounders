/* Hacking Founders - small helpers, no libraries needed */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Fade-in on scroll */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-visible'); io.unobserve(e.target); }
      });
    }, { threshold: 0.15 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  /* Back-to-top button */
  var toTop = document.querySelector('.to-top');
  if (toTop) {
    var onScroll = function () { toTop.classList.toggle('show', window.scrollY > 500); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    toTop.addEventListener('click', function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    });
  }

  /* Latest Episodes carousel (fade, arrows, dots, autoplay) */
  document.querySelectorAll('.carousel').forEach(function (root) {
    var slides = root.querySelectorAll('.carousel-slide');
    var dots = root.querySelectorAll('.carousel-dots .dot');
    if (slides.length < 2) return;
    var i = 0, timer = null;
    var delay = parseInt(root.getAttribute('data-autoplay'), 10) || 0;
    function show(n) {
      slides[i].classList.remove('is-active'); dots[i] && dots[i].classList.remove('is-active');
      i = (n + slides.length) % slides.length;
      slides[i].classList.add('is-active'); dots[i] && dots[i].classList.add('is-active');
      var img = slides[(i + 1) % slides.length].querySelector('img');
      if (img) img.loading = 'eager';
    }
    function start() { if (delay && !reduce) { stop(); timer = setInterval(function () { show(i + 1); }, delay); } }
    function stop() { if (timer) clearInterval(timer); timer = null; }
    root.querySelector('.prev').addEventListener('click', function () { show(i - 1); start(); });
    root.querySelector('.next').addEventListener('click', function () { show(i + 1); start(); });
    dots.forEach(function (d, n) { d.addEventListener('click', function () { show(n); start(); }); });
    root.addEventListener('mouseenter', stop);
    root.addEventListener('mouseleave', start);
    var x0 = null;
    root.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    root.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) { show(dx < 0 ? i + 1 : i - 1); start(); }
      x0 = null;
    });
    start();
  });

  /* Supporter cards: tap to flip on touch screens */
  document.querySelectorAll('.flip-card').forEach(function (card) {
    card.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      card.classList.toggle('is-flipped');
    });
  });

  /* Contact form: sends through Web3Forms, or opens the email app if no key is set */
  var form = document.getElementById('contact-form');
  if (form) {
    var status = form.querySelector('.form-status');
    var btn = form.querySelector('.btn-send');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var key = form.getAttribute('data-access-key');
      var data = new FormData(form);
      if (!key) {
        var body = 'Name: ' + data.get('name') + '\nEmail: ' + data.get('email') +
          '\nReason: ' + (data.get('reason') || '-') + '\n\n' + (data.get('message') || '');
        window.location.href = 'mailto:' + form.getAttribute('data-email') +
          '?subject=' + encodeURIComponent('Contact form Hacking Founders') +
          '&body=' + encodeURIComponent(body);
        return;
      }
      data.append('access_key', key);
      btn.disabled = true;
      status.className = 'form-status';
      status.textContent = 'Sending...';
      fetch(form.action, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (res) {
          if (res.success) {
            status.classList.add('ok');
            status.textContent = 'Thanks! Your message has been sent successfully. We will be in touch shortly.';
            form.reset();
          } else { throw new Error(res.message || 'failed'); }
        })
        .catch(function () {
          status.classList.add('error');
          status.textContent = 'Failed to send your message. Please try later or email ' + form.getAttribute('data-email') + '.';
        })
        .then(function () { btn.disabled = false; });
    });
  }
})();
