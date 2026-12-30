/* Meridian campaign interactions. Local session only. No network, storage or credentials. */
(function () {
  'use strict';
  const stages = [
    {title: 'Inspect the amendment.', signal: 'HOLD / REVIEW OPEN', objective: 'Compare the current document with its approved change. Name the difference before asking the model to explain it.', evidence: 'SPA v12 §7.3 · staged amendment · local synthetic excerpt', output: 'Identify the change. Inspect its source. Leave the record open until review is complete.'},
    {title: 'Verify the sources.', signal: 'WATCH / SOURCE REVIEW', objective: 'Inspect approved sources and recognizable locators. Check freshness and the source-version binding before relying on a draft.', evidence: 'SPA v12 §7.3 · Series B playbook · local synthetic sources', output: 'Locate the supporting excerpt. Name the source and version. Do not infer evidence from a citation count.'},
    {title: 'Test access boundaries.', signal: 'HOLD / ACCESS CHECK', objective: 'Test permission boundaries before client disclosure. The internal note must not cross into the client-safe view.', evidence: 'Synthetic ethical-wall scenario · internal note · client-safe lens', output: 'Inspect the conflict. Resolve the finding without exposing restricted work product. Server-side enforcement remains a production dependency.'},
    {title: 'Resolve review findings.', signal: 'HOLD / HUMAN REVIEW', objective: 'Resolve the named findings or retain an explicit abstention. A confident answer does not replace a missing or inaccessible source.', evidence: 'Review finding · evidence reason · human sign-off sequence', output: 'A human reviewer records the decision and its reason. The demonstration guide does not itself authorize legal delivery.'},
    {title: 'Record the approval.', signal: 'HOLD / DEMO ONLY', objective: 'Record the human decision in the appropriate production system only after authorized review. This campaign preview records nothing.', evidence: 'Local demonstration record · no durable signed evidence', output: 'Preview complete. GO still depends on Meridian’s four actual readiness checks. Demo progress is not production control enforcement.'}
  ];
  const demo = document.querySelector('[data-demo]');
  if (demo) {
    const title = demo.querySelector('h4');
    const objective = demo.querySelector('.stage-objective');
    const code = demo.querySelector('.stage-code');
    const evidence = demo.querySelectorAll('.stage-evidence p');
    const signal = code.querySelector('.signal span');
    function selectStage(index) {
      const stage = stages[index];
      if (!stage) return;
      demo.querySelectorAll('[data-stage]').forEach(function (button) {
        const active = Number(button.dataset.stage) === index;
        button.classList.toggle('active', active);
        button.setAttribute('aria-pressed', String(active));
      });
      code.firstChild.nodeValue = 'STAGE ' + String(index + 1).padStart(2, '0') + ' / 05 ';
      signal.textContent = stage.signal.split(' / ')[0];
      code.querySelector('.signal').lastChild.nodeValue = ' ' + stage.signal.split(' / ')[1];
      title.textContent = stage.title;
      objective.textContent = stage.objective;
      evidence[0].textContent = stage.evidence;
      evidence[1].textContent = stage.output;
    }
    demo.querySelectorAll('[data-stage]').forEach(function (button) {
      button.addEventListener('click', function () { selectStage(Number(button.dataset.stage)); });
    });
    const reset = demo.querySelector('[data-demo-reset]');
    reset.addEventListener('click', function () {
      selectStage(0);
      demo.querySelector('[data-stage="0"]').focus();
    });
  }

  const checklist = document.querySelector('[data-checklist]');
  if (checklist) {
    const boxes = checklist.querySelectorAll('input[type="checkbox"]');
    const status = checklist.querySelector('[data-checklist-status]');
    function updateChecklist() {
      const count = Array.from(boxes).filter(function (box) { return box.checked; }).length;
      status.textContent = count + ' / 6 reviewed in this session / nothing saved. Evaluation aid only; not deployment approval.';
    }
    boxes.forEach(function (box) { box.addEventListener('change', updateChecklist); });
    checklist.querySelector('[data-checklist-clear]').addEventListener('click', function () {
      boxes.forEach(function (box) { box.checked = false; });
      updateChecklist();
      boxes[0].focus();
    });
  }

  document.querySelectorAll('[data-video-play]').forEach(function (button) {
    const video = document.getElementById(button.dataset.videoPlay);
    const status = document.querySelector('[data-video-status="' + button.dataset.videoPlay + '"]');
    if (!video || !status) return;
    const download = button.closest('.video-actions').querySelector('a[download]');
    const masterUrl = download ? download.href : '';
    function setDownloadAvailable(ok) {
      if (!download) return;
      if (ok) {
        download.href = masterUrl;
        download.setAttribute('download', '');
        download.innerHTML = 'Download MP4 <span aria-hidden="true">↗</span>';
      } else {
        download.removeAttribute('download');
        download.href = '../toolkit/captions-transcripts.md';
        download.textContent = 'Video + caption handoff ↗';
      }
    }
    video.hidden = true;
    button.setAttribute('aria-controls', video.id);
    function localMasterPath() {
      return new URL(video.dataset.master, window.location.href).href;
    }
    function loadMaster() {
      if (video.querySelector('source') || video.getAttribute('src')) {
        video.load();
        return;
      }
      const source = document.createElement('source');
      source.type = 'video/mp4';
      source.src = video.dataset.master;
      video.appendChild(source);
      video.load();
    }
    function available() {
      if (!/^https?:$/.test(location.protocol)) {
        status.textContent = 'Master supplied separately. Local path: ' + video.dataset.master + '. Serve the sibling delivery folder over local HTTP to preview the MP4; use the handoff link until then.';
        return;
      }
      const controller = new AbortController();
      const timer = setTimeout(function () { controller.abort(); }, 2500);
      fetch(video.dataset.master, {method: 'HEAD', signal: controller.signal, cache: 'no-store'}).then(function (response) {
        clearTimeout(timer);
        if (!response.ok) throw new Error('Master unavailable');
        status.textContent = 'Local video master found. Select Play local master to preview it.';
        button.dataset.available = 'true';
        setDownloadAvailable(true);
      }).catch(function () {
        clearTimeout(timer);
        status.textContent = 'Master supplied separately. Use the caption handoff or resource library until the video team delivers the file. No remote media is loaded.';
        button.dataset.available = 'false';
        setDownloadAvailable(false);
      });
    }
    button.addEventListener('click', function () {
      if (button.dataset.available === 'false' || !/^https?:$/.test(location.protocol)) {
        status.textContent = 'Master not bundled in this marketing package. Expected file: ' + video.dataset.master + '. The video team delivers this file separately.';
        return;
      }
      loadMaster();
      video.hidden = false;
      status.textContent = 'Loading local master / no remote media.';
      const playback = video.play();
      if (playback && playback.catch) {
        playback.catch(function () {
          status.textContent = 'Local preview could not start. Download the supplied MP4 or use the resource library.';
        });
      }
    });
    video.addEventListener('canplay', function () {
      video.hidden = false;
      status.textContent = 'Local video master ready. English caption tracks and timestamped transcripts are supplied in this package. No autoplay.';
    });
    video.addEventListener('error', function () {
      video.hidden = true;
      status.textContent = 'Local MP4 is not available here. Use the download link when supplied, or the resource library.';
    });
    available();
  });

  const dialog = document.getElementById('image-dialog');
  if (dialog) {
    let opener = null;
    const image = dialog.querySelector('img');
    document.querySelectorAll('[data-lightbox]').forEach(function (button) {
      button.addEventListener('click', function () {
        opener = button;
        image.src = button.dataset.lightbox;
        image.alt = button.dataset.alt;
        dialog.showModal();
      });
    });
    function closeDialog() { dialog.close(); }
    dialog.querySelector('[data-close-dialog]').addEventListener('click', closeDialog);
    dialog.addEventListener('close', function () { if (opener) opener.focus(); });
    dialog.addEventListener('click', function (event) {
      if (event.target !== dialog) return;
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) closeDialog();
    });
  }

  if ('IntersectionObserver' in window) {
    const links = Array.from(document.querySelectorAll('.rail-nav a[href^="#"]'));
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) {
          if (link.getAttribute('href') === '#' + entry.target.id) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        });
      });
    }, {rootMargin: '-20% 0px -65% 0px', threshold: 0});
    ['missions', 'practice', 'govern', 'pilot', 'videos'].forEach(function (id) {
      const section = document.getElementById(id);
      if (section) observer.observe(section);
    });
  }
}());
