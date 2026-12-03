"""Check real Firebird components in Linux WebKitGTK; capture honest previews."""
import json
from pathlib import Path
import sys
from urllib.parse import urlencode

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('WebKit2', '4.1')
from gi.repository import Gdk, GLib, Gtk, WebKit2

scenarios = [
    dict(view='library'),
    dict(view='library', restore='1'),
    dict(view='settings'),
    dict(view='now-playing'),
    dict(view='library', dialog='1', long='1'),
    dict(view='library', dialog='1', long='1', zoom='1.25', small='1'),
    dict(view='library', zoom='1.25', collapsed='1', small='1'),
    dict(view='empty', collapsed='1', small='1'),
    dict(view='virtual'),
    dict(view='library', disabled='1'),
]
index = 0
failures = []
passed = 0
pending_url = None
target_size = (1280, 800)
output = Path(__file__).resolve().parent.parent / 'previews'
output.mkdir(exist_ok=True)
context = WebKit2.WebContext.new_ephemeral()
window = None
view = None


def start():
    global pending_url, target_size, window, view
    if index == len(scenarios):
        Gtk.main_quit()
        return False
    if window:
        window.destroy()
    scenario = scenarios[index]
    print('START', scenario, flush=True)
    target_size = (800, 600) if 'small' in scenario else (1280, 800)
    pending_url = sys.argv[1] + '?' + urlencode(dict(scenario, test='1', native='1', case=str(index)))
    # A fresh window avoids window-manager constraints left by the prior dialog.
    # The shared ephemeral context retains localStorage for the restore case.
    window = Gtk.Window(title='Catppuccin theme validation')
    window.set_default_size(*target_size)
    view = WebKit2.WebView.new_with_context(context)
    window.add(view)
    view.connect('notify::title', title_changed)
    view.connect_after('size-allocate', lambda *_args: GLib.idle_add(load_when_sized))
    window.show_all()
    window.present()
    view.grab_focus()
    GLib.idle_add(load_when_sized)
    GLib.timeout_add_seconds(20, timeout, index)
    return False


def load_when_sized(*_args):
    global pending_url
    if pending_url and (view.get_allocated_width(), view.get_allocated_height()) == target_size:
        url = pending_url
        pending_url = None
        view.load_uri(url)
    return False


def advance():
    global index
    index += 1
    GLib.idle_add(start)


def captured(webview, task, name):
    try:
        surface = webview.get_snapshot_finish(task)
        surface.write_to_png(str(output / (name + '.png')))
        print('CAPTURE', output / (name + '.png'), flush=True)
    except Exception as error:
        failures.append(('capture', str(error)))
    advance()


def keyboard_prepared(webview, task, case_index):
    if case_index != index:
        return
    try:
        has_table = webview.evaluate_javascript_finish(task).to_boolean()
        if has_table:
            found, entries = Gdk.Keymap.get_for_display(webview.get_display()).get_entries_for_keyval(Gdk.KEY_Down)
            if not found:
                raise RuntimeError('The display has no ArrowDown key mapping')
            for event_type in (Gdk.EventType.KEY_PRESS, Gdk.EventType.KEY_RELEASE):
                event = Gdk.Event.new(event_type)
                event.window = webview.get_window()
                event.send_event = True
                event.time = Gdk.CURRENT_TIME
                event.state = Gdk.ModifierType(0)
                event.keyval = Gdk.KEY_Down
                event.hardware_keycode = entries[0].keycode
                event.group = entries[0].group
                event.set_device(webview.get_display().get_default_seat().get_keyboard())
                Gtk.main_do_event(event)
        webview.evaluate_javascript("window.ctpPreview.measure({simulateKeyboard:false}).then(result => { document.title = 'theme-result:' + JSON.stringify(result); }).catch(error => { document.title = 'theme-error:' + JSON.stringify({caseId: new URLSearchParams(location.search).get('case'), error: String(error)}); });", -1, None, None, None, None, None)
    except Exception as error:
        failures.append((scenarios[index], str(error)))
        print('FAIL keyboard input', str(error), flush=True)
        advance()


def title_changed(webview, _param):
    global passed
    title = webview.get_title() or ''
    if title.startswith('theme-ready:'):
        ready = json.loads(title[len('theme-ready:'):])
        if ready.get('caseId') == str(index):
            webview.grab_focus()
            # Synchronize renderer focus even when another desktop app is active.
            focus_event = Gdk.Event.new(Gdk.EventType.FOCUS_CHANGE)
            focus_event.window = webview.get_window()
            focus_event.in_ = True
            webview.send_focus_change(focus_event)
            webview.evaluate_javascript('window.ctpPreview.prepareKeyboard()', -1, None, None, None, keyboard_prepared, index)
        return
    if title.startswith('theme-error:'):
        error = json.loads(title[len('theme-error:'):])
        if error.get('caseId') != str(index):
            return
        failures.append((scenarios[index], title))
        print('FAIL', title, flush=True)
        advance()
        return
    if not title.startswith('theme-result:'):
        return
    result = json.loads(title[len('theme-result:'):])
    if result.get('caseId') != str(index):
        return
    scenario = scenarios[index]
    try:
        assert (result['viewport']['width'], result['viewport']['height']) == target_size, 'GTK resize did not settle'
        if 'disabled' in scenario:
            assert result['id'] is None and not result['themeStylePresent'], 'Theme CSS was not removed'
            assert not result['persisted'], 'Theme still enabled in saved state'
            assert result['background'] != 'rgb(30, 30, 46)', 'Built-in appearance was not restored'
            print('PASS', scenario, json.dumps(result), flush=True)
            passed += 1
            advance()
            return
        assert result['id'] == 'catppuccin-tui-mocha', 'Local installation did not activate the theme'
        assert result['background'] == 'rgb(30, 30, 46)', result
        assert result['accent'] == '#cba6f7' and result['focus'] == '#b4befe', result
        assert 'Mono' in result['font'] or 'monospace' in result['font'], result
        assert not result['documentOverflow'], 'Unexpected document horizontal overflow'
        assert result['persisted'], 'Enabled local plugin was not persisted'
        if scenario['view'] in ('library', 'virtual'):
            assert result['rows'] > 0 and result['rowHeights'] == [54], result
            if 'dialog' not in scenario:
                assert result['keyboardEvent'] == {'key': 'ArrowDown', 'trusted': True}, 'Native key did not reach the table'
                assert result['keyboardFocusVisible'], 'Native keyboard input did not reveal row focus'
                assert result['keyboardFocusColor'] == 'rgb(180, 190, 254)', 'Keyboard row focus is not lavender'
        if scenario['view'] == 'virtual':
            assert result['rows'] < 100, 'Virtual list rendered every row'
        if scenario['view'] != 'virtual':
            assert result['iconFont'] and ('Icons' in result['iconFont']), 'Theme changed icon font'
        if 'dialog' in scenario:
            d = result['dialog']
            assert d and d['readme'], 'README not rendered'
            assert d['bodyHeight'] > 120, 'Collapsed dialog body'
            assert d['height'] <= d['viewport'] + 1, 'Dialog exceeds viewport'
            assert d['scrollHeight'] > d['clientHeight'] and d['scrollTop'] > 0, 'README cannot scroll'
            assert d['headerHeight'] >= 28 and d['headerMoved'] < 1, 'Dialog header moved or shrank'
            assert d['radius'] == '0px', 'Square dialog styling not applied'
        print('PASS', scenario, json.dumps(result), flush=True)
        passed += 1
    except AssertionError as error:
        failures.append((scenario, str(error)))
        print('FAIL', scenario, str(error), json.dumps(result), flush=True)
    if scenario['view'] in ('library', 'settings') and not any(key in scenario for key in ('restore', 'dialog', 'zoom', 'disabled')):
        webview.get_snapshot(WebKit2.SnapshotRegion.VISIBLE, WebKit2.SnapshotOptions.NONE, None,
                             lambda w, task, _: captured(w, task, scenario['view']), None)
    else:
        advance()


def timeout(case_index):
    if case_index != index:
        return False
    detail = {
        'scenario': scenarios[index] if index < len(scenarios) else None,
        'requestedSize': target_size,
        'actualSize': (view.get_allocated_width(), view.get_allocated_height()),
        'pendingUrl': pending_url,
        'uri': view.get_uri(),
        'title': view.get_title(),
        'loading': view.is_loading(),
    }
    failures.append(('timeout', detail))
    print('FAIL timeout', json.dumps(detail), flush=True)
    Gtk.main_quit()
    return False


GLib.idle_add(start)
print('WebKitGTK', WebKit2.get_major_version(), WebKit2.get_minor_version(), WebKit2.get_micro_version(), flush=True)
Gtk.main()
if window:
    window.destroy()
print(f'{passed}/{len(scenarios)} scenarios passed', flush=True)
sys.exit(1 if failures else 0)
