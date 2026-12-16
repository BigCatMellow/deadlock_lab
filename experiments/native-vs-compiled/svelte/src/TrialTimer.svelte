<script>
  // Owns trial state (start time, action count) and the Start/Reset/output UI.
  // Exposed: count() records one action if running; finish(mode, id) ends or reports a selection.
  let { onstart, onreset } = $props();
  let started = null;
  let actions = 0;
  let text = $state('No trial started.');

  export function count() {
    if (started !== null) actions++;
  }
  export function finish(mode, id) {
    if (started !== null) {
      actions++;
      text = mode + ' | ' + id + ' | ' + Math.round(performance.now() - started) + ' ms | ' + actions + ' actions';
      started = null;
    } else text = 'Selected ' + id + '. Start a trial to measure.';
  }
  function start() {
    actions = 0;
    started = performance.now();
    text = 'Trial running…';
    onstart();
  }
  function reset() {
    started = null;
    text = 'No trial started.';
    onreset();
  }
</script>

<div class="bar"><button id="start" onclick={start}>Start trial</button><button id="reset" onclick={reset}>Reset</button></div><output id="trial" aria-live="polite">{text}</output>
