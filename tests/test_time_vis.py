"""Tests of the JavaScript that the time visualizations make, and of the module managers."""

import json

import numpy as np
import pytest

from oui_notebook.multi_time_vis import jsobj_of_audio, single_time_vis, time_vis
from oui_notebook.util import ModuleNotFoundIgnore, ModuleNotFoundManager


def _js_args(jsobj, func_name):
    """The arguments of the call, read back from the JavaScript"""
    start, end = f'{func_name}(element.get(0), ', ')'
    source = jsobj.data.strip()
    assert source.startswith(start) and source.endswith(end)
    return json.loads(f'[{source[len(start):-len(end)]}]')


def _channel(channel, **kwargs):
    return _js_args(single_time_vis(channel, **kwargs), 'renderTimeChannel')[0]


@pytest.mark.parametrize(
    'channel, expected',
    [
        ([1, 3, 2], 3),
        ([0.5], 0.5),
        ({'data': [{'time': 0, 'value': 2}, {'time': 9, 'value': 5}]}, 5),
        ({'data': [{'bt': 0, 'tt': 1, 'value': 2}]}, 2),
        ({'data': [0.1, 0.2], 'bargraphMax': 1}, 1),
    ],
)
def test_top_of_the_bargraph(channel, expected):
    assert _channel(channel)['bargraphMax'] == expected


def test_channels_without_values():
    winners = {'data': [{'time': 0, 'winner': 'one'}], 'categories': ['one']}
    assert 'bargraphMax' not in _channel(winners)
    assert sorted(_channel(['one', 'two', 'one'])['categories']) == ['one', 'two']
    assert _channel([])['data'] == []


def test_text_is_not_changed():
    title = 'None of the "True" values: it\'s \\ and é'
    channel, props = _js_args(
        single_time_vis([1, 2], title=title, subtitle='True'), 'renderTimeChannel'
    )
    assert (props['title'], props['subtitle']) == (title, 'True')
    assert (props['enable_playback'], props['params']) == (True, None)


def test_multiple_channels():
    def on_select(start, end): ...

    channels = [[1, 2], {'data': ['None', 'True']}]
    js = time_vis(channels, callback=on_select, props={'bt': None, 'on': False})
    rendered, props, callback = _js_args(js, 'renderMultiTimeVis')
    assert rendered[0]['data'] == [1, 2]
    assert sorted(rendered[1]['categories']) == ['None', 'True']
    assert (props, callback) == ({'bt': None, 'on': False}, 'on_select')


def test_numpy_values():
    channel = _channel(list(np.array([1, 5, 2], dtype='int16')))
    assert (channel['data'], channel['bargraphMax']) == ([1, 5, 2], 5)
    wf = np.array([0, 100, -100], dtype='int16')
    (channel, _) = _js_args(jsobj_of_audio((wf, 8000)), 'renderTimeChannel')
    assert (channel['wf'], channel['sr'], channel['type']) == ([0, 100, -100], 8000, 'audio')


def test_what_javascript_cannot_have_is_named():
    with pytest.raises(TypeError, match='set'):
        single_time_vis([1, 2], params={1, 2})
    with pytest.raises(TypeError, match='longdouble'):
        single_time_vis([1, 2], params=np.longdouble(1))


@pytest.mark.parametrize('manager', [ModuleNotFoundIgnore, ModuleNotFoundManager])
def test_only_module_not_found_errors_are_ignored(manager):
    with manager():
        import a_module_that_does_not_exist  # noqa: F401
    with manager():
        pass
    with manager():
        raise type('MissingRequirement', (ModuleNotFoundError,), {})
    for error in (ValueError, ImportError, KeyboardInterrupt):
        with pytest.raises(error):
            with manager():
                raise error


def test_the_message_is_logged_only_for_a_missing_module():
    logged = []
    with ModuleNotFoundManager('missing', logged.append):
        import a_module_that_does_not_exist  # noqa: F401
    with pytest.raises(ZeroDivisionError):
        with ModuleNotFoundManager('missing', logged.append):
            1 / 0
    assert logged == ['missing']
