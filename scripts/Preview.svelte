<script>
  // Actual Firebird components with fictional, local-only playback/library data.
  import { onMount, tick } from 'svelte';
  import AppShell from '$src/ui/app_shell/AppShell.svelte';
  import DesktopTable from '$src/ui/components/DesktopTable.svelte';
  import PluginDetailModal from '$src/ui/settings/PluginDetailModal.svelte';
  import { router } from '$src/app/router.svelte';
  import { windowState } from '$src/app/window.svelte';
  import { libraryStore } from '$src/state/library.svelte';
  import { playerStore } from '$src/state/player.svelte';
  import { settingsStore } from '$src/state/settings.svelte';
  import { featuresStore } from '$src/state/features.svelte';
  import { pluginManager } from '$src/lib/plugins/pluginManager.svelte';
  import { loadSavedPluginRecords } from '$src/lib/plugins/storage';
  import { syncThemeDocument } from '$src/features/settings/themeController.svelte';

  const params = new URLSearchParams(location.search);
  const view = params.get('view') || 'library';
  let detail = $state(null);
  let lastKeyboardEvent = null;
  const names = ['Velvet Terminal', 'After the Rain', 'Lavender Fields', 'Midnight Transit', 'Paper Lanterns', 'Quiet Signals', 'Moonlit Walk', 'Soft Focus', 'A Place to Return', 'Slow Orbit', 'Warm Static', 'First Light'];
  const tracks = Array.from({ length: view === 'virtual' ? 100 : 24 }, (_, i) => ({
    id: `ctp-preview-${i}`, videoId: '', title: names[i % names.length] + (i >= 12 ? ' (Reprise)' : ''),
    artist: ['Mauve Ensemble', 'The Night Library', 'Soft Circuit', 'Aster & June'][i % 4],
    artists: [['Mauve Ensemble', 'The Night Library', 'Soft Circuit', 'Aster & June'][i % 4]],
    album: ['Terminal Sessions', 'Past the Last Station', 'Letters in Mono'][i % 3],
    albumId: '', durationSec: 183 + (i * 23) % 140, artworkUrl: '', accentColor: '#cba6f7',
    qualityTier: 'cdFlac', sampleRateHz: 44100, bitDepth: 16, codec: 'FLAC', bitrateKbps: 900,
  }));

  $effect(() => { syncThemeDocument(); });

  const frames = async () => {
    await tick();
    if (params.has('test')) {
      // WebKit may pause animation frames when the test window loses visibility.
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    document.body.getBoundingClientRect();
    await tick();
  };

  async function until(predicate, description) {
    for (let i = 0; i < 180; i++) {
      if (predicate()) return;
      await frames();
    }
    throw new Error('Timed out waiting for ' + description);
  }

  onMount(() => {
    (async () => {
      settingsStore.themeMode = 'light'; // The active theme must override built-in colors.
      settingsStore.uiScale = Number(params.get('zoom') || 1);
      windowState.railExpanded = !params.has('collapsed');
      libraryStore.tracks = tracks;
      libraryStore.likedIds = view === 'empty' ? [] : tracks.map(t => t.id);
      playerStore.queue = view === 'empty' ? [] : tracks;
      playerStore.currentIndex = 2;
      playerStore.positionSec = 91;
      playerStore.isPlaying = false;
      const [manifestText, css, readme] = await Promise.all([
        fetch('/__catppuccin/manifest.json').then(r => r.text()),
        fetch('/__catppuccin/theme.css').then(r => r.text()),
        fetch('/__catppuccin/README.md').then(r => r.text()),
      ]);
      const manifest = JSON.parse(manifestText);
      if (params.has('restore')) {
        await pluginManager.init();
      } else {
        await pluginManager.installFromLocalFiles([
          new File([manifestText], 'manifest.json', { type: 'application/json' }),
          new File([css], 'theme.css', { type: 'text/css' }),
        ]);
      }
      if (params.has('disabled')) pluginManager.activateTheme(null);
      for (const toast of [...featuresStore.toasts]) featuresStore.dismissToast(toast.id);
      syncThemeDocument();
      router.navigate(view === 'settings' ? '/settings/general' : view === 'now-playing' ? '/now-playing' : view === 'store' ? '/store' : '/liked');
      const record = pluginManager.plugins.find(p => p.manifest.id === manifest.id);
      pluginManager.detailsCache = {
        [`${manifest.id}@${manifest.version}`]: {
          manifest: record.manifest, loading: false,
          readme: params.has('long') ? readme + '\n\n' + Array.from({length: 30}, (_, i) => `## Test section ${i}\n\nScrollable README content.\n`).join('\n') : readme,
        },
      };
      await frames();
      await document.fonts.ready;
      await frames();
      if (params.has('dialog')) {
        detail = { kind: 'installed', record };
        await until(() => document.querySelector('dialog[open] .plugin-readme h1'), 'the plugin README dialog');
        await frames();
      }
      window.ctpPreview = {
        pluginManager, playerStore, libraryStore, router, settingsStore,
        async toggle(enabled) {
          pluginManager.activateTheme(enabled ? manifest.id : null);
          syncThemeDocument();
          await frames();
        },
        async openDetails() { detail = { kind: 'installed', record }; await frames(); },
        prepareKeyboard() {
          const table = document.querySelector('[data-lw="track-table"]');
          if (!table?.querySelector('[data-lw="track-row"]') || document.querySelector('dialog[open]')) return false;
          table.addEventListener('keydown', event => {
            lastKeyboardEvent = { key: event.key, trusted: event.isTrusted };
          }, { once: true, capture: true });
          table.focus();
          return true;
        },
        async measure({ simulateKeyboard = true } = {}) {
          await frames();
          const root = getComputedStyle(document.documentElement);
          const rows = [...document.querySelectorAll('[data-lw="track-row"]')];
          const d = document.querySelector('dialog[open]');
          const body = d?.querySelector('.lw-scroll');
          const header = d?.firstElementChild;
          const before = header?.getBoundingClientRect();
          if (body) body.scrollTop = body.scrollHeight;
          const after = header?.getBoundingClientRect();
          let keyboardFocusColor = null;
          let keyboardFocusVisible = null;
          let keyboardFocusState = null;
          const table = document.querySelector('[data-lw="track-table"]');
          if (table && rows.length && !d) {
            if (simulateKeyboard) {
              table.focus();
              table.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
            }
            await tick();
            const focused = table.querySelector('[data-focused="true"]');
            if (focused) {
              getComputedStyle(focused).outlineColor;
              // Measure the actual settled outline after the host's 140ms transition.
              await new Promise(resolve => setTimeout(resolve, 200));
            }
            keyboardFocusVisible = table.matches(':focus-visible');
            keyboardFocusState = { documentFocused: document.hasFocus(), tableFocused: document.activeElement === table, activeElement: document.activeElement?.getAttribute('data-lw') || document.activeElement?.tagName };
            keyboardFocusColor = focused ? getComputedStyle(focused).outlineColor : null;
            table.blur();
          }
          const result = {
            id: pluginManager.activeThemeId, view, caseId: params.get('case'),
            restored: params.has('restore'),
            themeStylePresent: !!document.getElementById('lw-active-theme'),
            viewport: { width: innerWidth, height: innerHeight },
            background: getComputedStyle(document.body).backgroundColor,
            accent: root.getPropertyValue('--lw-accent').trim(),
            focus: root.getPropertyValue('--lw-focus-ring').trim(),
            font: getComputedStyle(document.body).fontFamily,
            iconFont: document.querySelector('.lw-glyph') ? getComputedStyle(document.querySelector('.lw-glyph')).fontFamily : null,
            rowHeights: [...new Set(rows.map(r => Math.round(r.getBoundingClientRect().height / settingsStore.uiScale)))],
            rows: rows.length,
            keyboardFocusColor,
            keyboardFocusVisible,
            keyboardEvent: lastKeyboardEvent,
            keyboardFocusState,
            documentOverflow: document.documentElement.scrollWidth > innerWidth + 1,
            persisted: loadSavedPluginRecords().some(p => p.enabled && p.manifest.id === manifest.id),
            dialog: d ? {
              height: d.getBoundingClientRect().height, viewport: innerHeight,
              bodyHeight: body?.getBoundingClientRect().height,
              scrollTop: body?.scrollTop, scrollHeight: body?.scrollHeight, clientHeight: body?.clientHeight,
              headerHeight: after?.height, headerMoved: Math.abs((after?.top || 0) - (before?.top || 0)),
              readme: !!d.querySelector('.plugin-readme h1'), radius: getComputedStyle(d).borderRadius,
            } : null,
          };
          if (body) body.scrollTop = 0;
          return result;
        },
      };
      if (params.has('test') && params.has('native')) document.title = 'theme-ready:' + JSON.stringify({ caseId: params.get('case') });
      else if (params.has('test')) document.title = 'theme-result:' + JSON.stringify(await window.ctpPreview.measure());
      else document.title = 'Catppuccin TUI · Mocha — component preview';
      document.documentElement.dataset.previewReady = 'true';
    })().catch(error => { document.title = 'theme-error:' + JSON.stringify({caseId: params.get('case'), error: String(error)}); console.error(error); });
  });
</script>

{#if view === 'virtual'}
  <main class="p-6"><h1 class="mb-4 text-xl">Virtual library · 100 tracks</h1><DesktopTable {tracks} maxHeight="400px" /></main>
{:else}
  <AppShell />
{/if}
{#if detail}
  <PluginDetailModal selection={detail} onClose={() => (detail = null)} />
{/if}
